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

def run_command(client, command):
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    return exit_status, output, error

def main():
    try:
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("\n" + "="*60)
        print("ตรวจสอบ PHP และ Web Server Setup")
        print("="*60)
        
        # Check PHP
        print("\n📋 PHP:")
        exit_status, output, error = run_command(client, "which php")
        print(f"PHP path: {output.strip() if exit_status == 0 else 'ไม่พบ'}")
        
        exit_status, output, error = run_command(client, "php -v")
        print(f"PHP version:\n{output[:200]}")
        
        # Check PHP-FPM
        print("\n📋 PHP-FPM:")
        exit_status, output, error = run_command(client, "which php-fpm")
        print(f"PHP-FPM path: {output.strip() if exit_status == 0 else 'ไม่พบ'}")
        
        exit_status, output, error = run_command(client, "systemctl status php*-fpm 2>&1 | head -5")
        print(f"PHP-FPM status:\n{output}")
        
        # Check Apache
        print("\n📋 Apache:")
        exit_status, output, error = run_command(client, "systemctl status apache2 2>&1 | head -5")
        if "active" in output.lower():
            print("Apache กำลังทำงาน")
        else:
            print("Apache ไม่ทำงาน")
        
        # Check nginx container network
        print("\n📋 Nginx Container Network:")
        exit_status, output, error = run_command(client, "docker inspect nginx --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'")
        print(f"Nginx container IP: {output.strip()}")
        
        exit_status, output, error = run_command(client, "docker network inspect devops-server_default 2>&1 | grep -A 5 Gateway")
        print(f"Network info:\n{output[:300]}")
        
        # Check if PHP files are accessible
        print("\n📋 Testing PHP file:")
        exit_status, output, error = run_command(client, "php /opt/devops-server/public/ipconfig/set.php 2>&1 | head -3")
        print(f"PHP execution test:\n{output}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

