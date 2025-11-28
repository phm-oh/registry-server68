#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Check current nat.php
        print("🔍 ตรวจสอบ nat.php ปัจจุบัน...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
            current_nat = f.read().decode('utf-8')
        sftp.close()
        
        if "json_encode" not in current_nat:
            print("⚠️  nat.php ยังเป็นเวอร์ชันเก่า (return 'OK')")
            print("📝 กำลังอัปเดต...")
            
            # Create fixed nat.php
            nat_php = """<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

// Support both JSON and FormData
$nat = false;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $contentType = $_SERVER['CONTENT_TYPE'] ?? '';
    if (strpos($contentType, 'application/json') !== false) {
        $data = json_decode(file_get_contents('php://input'), true);
        $nat = $data['nat'] ?? false;
    } else {
        $nat = isset($_POST['nat']) ? ($_POST['nat'] === '1' || $_POST['nat'] === true || $_POST['nat'] === 'true') : false;
    }
    
    $on = $nat ? true : false;
    
    // Remove existing rule first
    shell_exec("sudo iptables -t nat -D POSTROUTING -o ens18 -j MASQUERADE 2>/dev/null || true");
    
    if ($on) {
        // Add NAT rule
        shell_exec("sudo iptables -t nat -A POSTROUTING -o ens18 -j MASQUERADE");
    }
    
    // Update status file (correct path)
    $status_file = '/opt/devops-server/public/ipconfig/nat.txt';
    file_put_contents($status_file, $on ? '1' : '0');
    
    echo json_encode(['success' => true, 'message' => 'OK', 'nat' => $on]);
} else {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
}
?>"""
            
            sftp = client.open_sftp()
            with sftp.file("/tmp/nat.php.new", "w") as f:
                f.write(nat_php)
            sftp.close()
            
            print("✅ สร้าง nat.php ใหม่แล้ว")
        else:
            print("✅ nat.php เป็นเวอร์ชันใหม่แล้ว")
        
        # Check current set.php
        print("\n🔍 ตรวจสอบ set.php ปัจจุบัน...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            current_set = f.read().decode('utf-8')
        sftp.close()
        
        if "json_encode" not in current_set:
            print("⚠️  set.php ยังเป็นเวอร์ชันเก่า (return 'OK')")
            print("📝 กำลังอัปเดต...")
            
            # Create fixed set.php
            set_php = """<?php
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
    $reboot = isset($_POST['reboot']) && $_POST['reboot'] !== 'false';
}

if (empty($ip1) || empty($ip2)) {
    echo json_encode(['success' => false, 'error' => 'IP addresses are required']);
    exit;
}

// Create netplan config
$netplan_config = "network:
  version: 2
  ethernets:
    ens18:
      dhcp4: no
      addresses: [{$ip1}]
      routes:
        - to: default
          via: {$gw}
      nameservers:
        addresses: [{$dns}]
    ens19:
      dhcp4: no
      addresses: [{$ip2}]
";

// Write netplan config (need sudo)
$result = shell_exec('sudo tee /etc/netplan/50-cloud-init.yaml > /dev/null << EOF
network:
  version: 2
  ethernets:
    ens18:
      dhcp4: no
      addresses: [{$ip1}]
      routes:
        - to: default
          via: {$gw}
      nameservers:
        addresses: [{$dns}]
    ens19:
      dhcp4: no
      addresses: [{$ip2}]
EOF
');

// Apply netplan
$apply_result = shell_exec('sudo netplan apply 2>&1');

// Update ip.txt
$ip_file = '/opt/devops-server/public/ip.txt';
file_put_contents($ip_file, "{$ip1}\\n{$ip2}\\n");

if ($reboot) {
    shell_exec('sudo reboot');
    echo json_encode(['success' => true, 'message' => 'OK - Rebooting']);
} else {
    echo json_encode(['success' => true, 'message' => 'OK', 'apply_result' => $apply_result]);
}
?>"""
            
            sftp = client.open_sftp()
            with sftp.file("/tmp/set.php.new", "w") as f:
                f.write(set_php)
            sftp.close()
            
            print("✅ สร้าง set.php ใหม่แล้ว")
        else:
            print("✅ set.php เป็นเวอร์ชันใหม่แล้ว")
        
        print("\n" + "="*60)
        print("📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/nat.php.new /opt/devops-server/public/ipconfig/nat.php")
        print("   sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/*.php")
        print("")
        print("   หรือรันคำสั่งนี้ทั้งหมด:")
        print("   sudo cp /tmp/nat.php.new /opt/devops-server/public/ipconfig/nat.php && \\")
        print("   sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php && \\")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/*.php")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

