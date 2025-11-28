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

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status(timeout=timeout)
        output = stdout.read(timeout=timeout).decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def read_file(client, filepath):
    sftp = client.open_sftp()
    try:
        with sftp.file(filepath, 'r') as f:
            return f.read().decode('utf-8')
    except:
        return None
    finally:
        sftp.close()

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Check nat.php
        print("🔍 ตรวจสอบ nat.php...")
        content = read_file(client, "/opt/devops-server/public/ipconfig/nat.php")
        if content:
            print("Current nat.php:")
            print(content)
            
            # Update to support both JSON and FormData
            new_content = """<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

// Support both JSON and FormData
$nat = false;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $contentType = $_SERVER['CONTENT_TYPE'] ?? '';
    if (strpos($contentType, 'application/json') !== false) {
        $data = json_decode(file_get_contents('php://input'), true);
        $nat = $data['nat'] ?? false;
    } else {
        $nat = isset($_POST['nat']) ? ($_POST['nat'] === '1' || $_POST['nat'] === true) : false;
    }
    
    $on = $nat ? true : false;
    $cmd = $on ? "sudo iptables -t nat -A POSTROUTING -o ens18 -j MASQUERADE" : "sudo iptables -t nat -D POSTROUTING -o ens18 -j MASQUERADE 2>/dev/null || true";
    shell_exec($cmd);
    shell_exec("echo ".($on?'1':'0')." > /usr/share/nginx/html/ipconfig/nat.txt");
    echo json_encode(['success' => true, 'message' => 'OK']);
} else {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
}
?>"""
            
            sftp = client.open_sftp()
            with sftp.file("/tmp/nat.php.new", "w") as f:
                f.write(new_content)
            sftp.close()
            
            run_command(client, "sudo mv /tmp/nat.php.new /opt/devops-server/public/ipconfig/nat.php")
            run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/nat.php")
            print("✅ อัปเดต nat.php แล้ว")
        
        # Check registry
        print("\n🔍 ตรวจสอบ Registry...")
        exit_status, output = run_command(client, "docker exec registry ls -la /var/lib/registry/docker/registry/v2/repositories/ 2>&1")
        print(f"Registry repositories: {output[:300]}")
        
        # Check registry UI
        print("\n🔍 ตรวจสอบ Registry UI...")
        exit_status, output = run_command(client, "curl -s http://localhost:8080/ 2>&1 | head -10")
        print(f"Registry UI response: {output[:200]}")
        
        # Check apt-cacher-ng
        print("\n🔍 ตรวจสอบ Apt-Cacher-NG...")
        exit_status, output = run_command(client, "docker exec apt-cacher-ng ls -la /var/cache/apt-cacher-ng/ 2>&1 | head -5")
        print(f"Apt-Cacher-NG cache: {output[:200]}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()

