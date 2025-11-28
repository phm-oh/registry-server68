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
        
        # Create better set.php that uses file_put_contents with sudo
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

// Create netplan config content
$netplan_content = "network:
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

// Write to temp file first
$temp_file = '/tmp/netplan_config_' . time() . '.yaml';
file_put_contents($temp_file, $netplan_content);

// Copy to netplan directory using sudo
$copy_result = shell_exec("sudo cp {$temp_file} /etc/netplan/50-cloud-init.yaml 2>&1");
$chmod_result = shell_exec("sudo chmod 644 /etc/netplan/50-cloud-init.yaml 2>&1");

// Apply netplan
$apply_result = shell_exec('sudo netplan apply 2>&1');

// Update ip.txt
$ip_file = '/opt/devops-server/public/ip.txt';
file_put_contents($ip_file, "{$ip1}\\n{$ip2}\\n");

// Cleanup temp file
unlink($temp_file);

if ($reboot) {
    shell_exec('sudo reboot');
    echo json_encode(['success' => true, 'message' => 'OK - Rebooting']);
} else {
    if (empty($apply_result) || strpos($apply_result, 'error') === false) {
        echo json_encode(['success' => true, 'message' => 'OK', 'apply_result' => trim($apply_result)]);
    } else {
        echo json_encode(['success' => false, 'error' => 'Netplan apply failed: ' . $apply_result]);
    }
}
?>"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/set.php.final", "w") as f:
            f.write(set_php)
        sftp.close()
        
        print("✅ สร้าง set.php ที่แก้ไขแล้ว")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/nat.php.new /opt/devops-server/public/ipconfig/nat.php")
        print("   sudo cp /tmp/set.php.final /opt/devops-server/public/ipconfig/set.php")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/*.php")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

