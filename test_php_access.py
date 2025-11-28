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

def run_command(client, command, timeout=5):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status(timeout=timeout)
        output = stdout.read(timeout=timeout).decode('utf-8', errors='replace')
        error = stderr.read(timeout=timeout).decode('utf-8', errors='replace')
        return exit_status, output, error
    except:
        return -1, "", "timeout"

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081")
        if ":8081" not in output:
            print("🚀 เริ่ม PHP server...")
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &", timeout=2)
            import time
            time.sleep(2)
        
        print("\n🧪 ทดสอบ PHP file...")
        exit_status, output, error = run_command(client, "curl -s http://localhost:8081/ipconfig/nat.php -X POST -d 'nat=1' 2>&1 | head -5")
        print(f"Result: {output}")
        
        # Check nginx config
        print("\n📋 ตรวจสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf | grep -A 5 'location.*php'")
        print(output)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

