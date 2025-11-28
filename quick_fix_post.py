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

def run_command_quick(client, command):
    stdin, stdout, stderr = client.exec_command(command, timeout=5)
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
        
        print("🔍 ตรวจสอบ PHP server...")
        exit_status, output = run_command_quick(client, "ss -tlnp | grep :8081 || echo 'not running'")
        if ":8081" not in output:
            print("🚀 เริ่ม PHP server...")
            run_command_quick(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            import time
            time.sleep(2)
        
        print("🧪 ทดสอบ POST...")
        exit_status, output = run_command_quick(client, "curl -s -X POST http://localhost:8081/ipconfig/nat.php -d 'nat=1' | head -3")
        print(f"Direct PHP: {output[:50]}")
        
        exit_status, output = run_command_quick(client, "curl -s -X POST http://localhost/ipconfig/nat.php -d 'nat=1' | head -3")
        print(f"Via Nginx: {output[:50]}")
        
        print("\n✅ เสร็จ!")
        print("🌐 ทดสอบที่: http://172.16.48.29/ipconfig/")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

