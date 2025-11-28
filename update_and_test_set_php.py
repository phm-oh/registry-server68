#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

set_php_content = '''<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
    exit;
}

// Support both JSON and FormData
$contentType = $_SERVER['CONTENT_TYPE'] ?? '';
if (strpos($contentType, 'application/json') !== false) {
    $data = json_decode(file_get_contents('php://input'), true);
    $ip1 = $data['ip1'] ?? '';
    $gw = $data['gw'] ?? '172.16.48.1';
    $dns = $data['dns'] ?? '8.8.8.8';
    $ip2 = $data['ip2'] ?? '';
    $reboot = $data['reboot'] ?? false;
} else {
    $ip1 = $_POST['ip1'] ?? '';
    $gw = $_POST['gw'] ?? '172.16.48.1';
    $dns = $_POST['dns'] ?? '8.8.8.8';
    $ip2 = $_POST['ip2'] ?? '';
    $reboot = isset($_POST['reboot']) && $_POST['reboot'] === 'true';
}

if (empty($ip1) || empty($ip2)) {
    echo json_encode(['success' => false, 'error' => 'Missing required fields']);
    exit;
}

// Extract IP address without subnet
$ip1Addr = explode('/', $ip1)[0];
$ip2Addr = explode('/', $ip2)[0];

try {
    // Create Netplan config
    $netplanConfig = "network:
  version: 2
  renderer: networkd
  ethernets:
    ens18:
      dhcp4: false
      addresses:
        - $ip1
      routes:
        - to: default
          via: $gw
      nameservers:
        addresses:
          - $dns
    ens19:
      dhcp4: false
      addresses:
        - $ip2
";

    // Write to temp file
    $tempFile = '/tmp/50-cloud-init.yaml';
    file_put_contents($tempFile, $netplanConfig);
    
    // Copy to /etc/netplan with sudo
    $copyCmd = "sudo cp $tempFile /etc/netplan/50-cloud-init.yaml";
    exec($copyCmd, $output, $returnCode);
    
    if ($returnCode !== 0) {
        throw new Exception('Failed to copy netplan config');
    }
    
    // Update ip.txt
    $ipTxtContent = "$ip1\\n$ip2\\n";
    $ipTxtCmd = "echo -e '$ipTxtContent' | sudo tee /opt/devops-server/public/ip.txt > /dev/null";
    exec($ipTxtCmd, $output, $returnCode);
    
    // Update Docker daemon.json
    updateDockerDaemon($ip1Addr, $ip2Addr);
    
    // Apply netplan
    exec('sudo netplan apply', $output, $returnCode);
    
    if ($returnCode !== 0) {
        throw new Exception('Failed to apply netplan');
    }
    
    $response = ['success' => true, 'message' => 'IP configuration updated successfully'];
    
    if ($reboot) {
        $response['message'] = 'IP configuration updated. Rebooting...';
        // Reboot after 2 seconds
        exec('sudo reboot', $output, $returnCode);
    }
    
    echo json_encode($response);
    
} catch (Exception $e) {
    echo json_encode(['success' => false, 'error' => $e->getMessage()]);
}

function updateDockerDaemon($ip1, $ip2) {
    $daemonJsonPath = '/etc/docker/daemon.json';
    $tempPath = '/tmp/daemon.json';
    
    // Read current config or create new
    if (file_exists($daemonJsonPath)) {
        $currentContent = file_get_contents($daemonJsonPath);
        $config = json_decode($currentContent, true);
    } else {
        $config = [];
    }
    
    if (!is_array($config)) {
        $config = [];
    }
    
    // Update insecure-registries
    $registries = $config['insecure-registries'] ?? [];
    
    // Remove old IPs (keep localhost)
    $registries = array_filter($registries, function($r) {
        return $r === 'localhost:5000' || strpos($r, 'localhost') === 0;
    });
    
    // Add new IPs
    $newRegistries = [
        'localhost:5000',
        "$ip1:5000",
        "$ip2:5000"
    ];
    
    $config['insecure-registries'] = array_values(array_unique(array_merge($registries, $newRegistries)));
    
    // Write to temp file
    $newContent = json_encode($config, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
    file_put_contents($tempPath, $newContent);
    
    // Copy with sudo
    exec("sudo cp $tempPath $daemonJsonPath", $output, $returnCode);
    
    if ($returnCode === 0) {
        // Restart docker
        exec('sudo systemctl restart docker', $output, $returnCode);
    }
}
?>
'''

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("=" * 60)
        print("🔧 อัปเดต set.php และทดสอบการเปลี่ยน IP")
        print("=" * 60)
        
        # 1. อัปโหลด set.php ใหม่
        print("\n1️⃣  อัปโหลด set.php ใหม่...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/set.php.new", "w") as f:
            f.write(set_php_content)
        sftp.close()
        print("   ✅ อัปโหลดไปที่ /tmp/set.php.new แล้ว")
        
        # 2. Copy set.php (ต้องใช้ sudo)
        print("\n2️⃣  อัปเดต set.php...")
        print("   📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/set.php")
        
        # 3. ตรวจสอบ IP ปัจจุบัน
        print("\n3️⃣  IP ปัจจุบัน:")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        print(f"   ens18: {current_ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        print(f"   ens19: {current_ip2}")
        
        # 4. ทดสอบเปลี่ยน IP (ใช้ IP เดิมก่อน)
        print("\n4️⃣  ทดสอบการเปลี่ยน IP (ใช้ IP เดิม):")
        test_data = {
            "ip1": current_ip1,
            "gw": "172.16.48.1",
            "dns": "8.8.8.8",
            "ip2": current_ip2,
            "reboot": False
        }
        
        curl_cmd = f"""curl -s -X POST http://localhost/ipconfig/set.php \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(test_data)}'"""
        
        print(f"   รันคำสั่ง: {curl_cmd[:80]}...")
        exit_status, output = run_command(client, curl_cmd)
        print(f"   ผลลัพธ์: {output}")
        
        # 5. ตรวจสอบ daemon.json
        print("\n5️⃣  ตรวจสอบ daemon.json:")
        time.sleep(2)
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(output)
        
        ip1_addr = current_ip1.split('/')[0]
        ip2_addr = current_ip2.split('/')[0]
        
        if ip1_addr in output and ip2_addr in output:
            print(f"   ✅ daemon.json มี IP {ip1_addr} และ {ip2_addr} แล้ว!")
        else:
            print(f"   ⚠️  daemon.json ยังไม่มี IP {ip1_addr} หรือ {ip2_addr}")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n📋 ขั้นตอนต่อไป:")
        print("   1. รันคำสั่งบน server:")
        print("      sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        print("      sudo chmod 644 /opt/devops-server/public/ipconfig/set.php")
        print("   2. ทดสอบเปลี่ยน IP จาก UI: http://172.16.48.29/ipconfig/")
        print("   3. ตรวจสอบ daemon.json ว่าถูกอัปเดตหรือไม่")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

