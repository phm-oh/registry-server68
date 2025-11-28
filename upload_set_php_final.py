#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.28"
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

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("📝 สร้าง set.php ที่อัปเดต daemon.json อัตโนมัติ")
        print("=" * 60)
        
        # Upload set.php to /tmp
        sftp = client.open_sftp()
        with sftp.file("/tmp/set.php.new", "w") as f:
            f.write(set_php_content)
        sftp.close()
        
        print("✅ อัปโหลดไฟล์ไปที่ /tmp/set.php.new แล้ว")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        print("sudo chmod 644 /opt/devops-server/public/ipconfig/set.php")
        
        # Also create a script to update
        update_script = '''#!/bin/bash
sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php
sudo chmod 644 /opt/devops-server/public/ipconfig/set.php
echo "✅ อัปเดต set.php สำเร็จ"
'''
        
        with sftp.file("/tmp/update_set_php.sh", "w") as f:
            f.write(update_script)
        sftp.close()
        
        stdin, stdout, stderr = client.exec_command("chmod +x /tmp/update_set_php.sh", timeout=5)
        stdout.channel.recv_exit_status()
        
        print("\n📋 หรือรันสคริปต์:")
        print("bash /tmp/update_set_php.sh")
        
        print("\n" + "=" * 60)
        print("📋 ฟีเจอร์ใหม่ใน set.php:")
        print("=" * 60)
        print("✅ อัปเดต /etc/docker/daemon.json อัตโนมัติเมื่อเปลี่ยน IP")
        print("✅ รีสตาร์ท Docker service อัตโนมัติ")
        print("✅ อัปเดต ip.txt อัตโนมัติ")
        print("✅ รองรับทั้ง IP หลัก (ens18) และ IP วงผู้เข้าแข่งขัน (ens19)")
        print("\n💡 ตอนนี้เมื่อเปลี่ยน IP จาก UI จะอัปเดตทุกอย่างอัตโนมัติ!")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

