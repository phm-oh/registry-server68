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

def run_command(client, command, timeout=8):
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
        
        print("🔍 ตรวจสอบ nginx config ทั้งหมด...")
        exit_status, output = run_command(client, "docker exec nginx ls -la /etc/nginx/conf.d/")
        print("Files in conf.d:")
        print(output)
        
        print("\n📋 ดู default.conf...")
        exit_status, output = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf")
        print(output[:500])
        
        print("\n📋 ดู allow-all.conf (ถ้ามี)...")
        exit_status, output = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/allow-all.conf 2>&1")
        if "No such file" not in output:
            print(output)
        
        print("\n🔍 ดู nginx error log...")
        exit_status, output = run_command(client, "docker exec nginx tail -10 /var/log/nginx/error.log 2>&1")
        print(output)
        
        print("\n🧪 ทดสอบ POST พร้อม verbose...")
        exit_status, output = run_command(client, "curl -v -X POST http://localhost/ipconfig/nat.php -d 'nat=1' 2>&1 | grep -E 'HTTP|405|POST|GET' | head -10")
        print(output)
        
        # Check if there's a limit_except directive
        print("\n🔍 ตรวจสอบ limit_except...")
        exit_status, output = run_command(client, "docker exec nginx grep -r 'limit_except' /etc/nginx/conf.d/ 2>&1")
        if output.strip():
            print(f"Found limit_except: {output}")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

