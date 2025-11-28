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
        
        # Create fixed nat.php that uses sudo to write file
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
    
    // Update status file using sudo (because file is owned by root)
    $status_file = '/opt/devops-server/public/ipconfig/nat.txt';
    $status_value = $on ? '1' : '0';
    shell_exec("echo '{$status_value}' | sudo tee {$status_file} > /dev/null");
    
    echo json_encode(['success' => true, 'message' => 'OK', 'nat' => $on]);
} else {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
}
?>"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/nat.php.fixed", "w") as f:
            f.write(nat_php)
        sftp.close()
        
        # Also create sudoers for file writing
        sudoers_content = """# Allow dev user to write to nat.txt and ip.txt
dev ALL=(ALL) NOPASSWD: /usr/bin/tee /opt/devops-server/public/ipconfig/nat.txt
dev ALL=(ALL) NOPASSWD: /usr/sbin/netplan
dev ALL=(ALL) NOPASSWD: /usr/sbin/iptables
dev ALL=(ALL) NOPASSWD: /bin/reboot
dev ALL=(ALL) NOPASSWD: /bin/cp /tmp/* /etc/netplan/*
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/sudoers_dev_final", "w") as f:
            f.write(sudoers_content)
        sftp.close()
        
        print("✅ สร้างไฟล์ที่แก้ไขแล้ว")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   # 1. อัปเดต nat.php")
        print("   sudo cp /tmp/nat.php.fixed /opt/devops-server/public/ipconfig/nat.php")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/nat.php")
        print("")
        print("   # 2. ตั้งค่า passwordless sudo")
        print("   sudo cp /tmp/sudoers_dev_final /etc/sudoers.d/dev_netplan")
        print("   sudo chmod 440 /etc/sudoers.d/dev_netplan")
        print("   sudo visudo -c  # ตรวจสอบ syntax")
        print("")
        print("   # 3. ทดสอบ")
        print("   curl -X POST http://localhost/ipconfig/nat.php \\")
        print("     -H 'Content-Type: application/json' \\")
        print("     -d '{\"nat\":false}'")
        print("   cat /opt/devops-server/public/ipconfig/nat.txt")
        print("   # ควรได้: 0")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

