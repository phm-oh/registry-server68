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
        
        print("🔍 ตรวจสอบ firewall...")
        exit_status, output = run_command(client, "sudo ufw status 2>&1 | head -5")
        print(f"UFW: {output}")
        
        exit_status, output = run_command(client, "sudo iptables -L -n | grep -E '80|ACCEPT|REJECT' | head -10")
        print(f"IPTables: {output[:200]}")
        
        print("\n🔍 ตรวจสอบ nginx listen address...")
        exit_status, output = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf | grep 'listen'")
        print(f"Listen: {output}")
        
        print("\n🧪 ทดสอบจาก IP ภายนอก...")
        exit_status, output = run_command(client, f"curl -I http://{HOSTNAME}/ipconfig/ 2>&1 | head -5")
        print(f"From {HOSTNAME}: {output}")
        
        exit_status, output = run_command(client, "curl -I http://172.16.48.29/ipconfig/ 2>&1 | head -5")
        print(f"From 172.16.48.29: {output}")
        
        # Check if nginx is listening on all interfaces
        print("\n🔍 ตรวจสอบว่า nginx listen บน 0.0.0.0...")
        exit_status, output = run_command(client, "ss -tlnp | grep :80")
        if "0.0.0.0:80" in output:
            print("✅ Listen บน 0.0.0.0:80 (รับ connection จากทุกที่)")
        elif "127.0.0.1:80" in output:
            print("⚠️  Listen บน 127.0.0.1:80 เท่านั้น (รับได้แค่ localhost)")
            print("💡 ต้องแก้ nginx config ให้ listen 0.0.0.0:80")
        else:
            print(f"⚠️  Listen: {output}")
        
        # Test from external IP
        print("\n🧪 ทดสอบด้วย curl จาก host...")
        exit_status, output = run_command(client, f"curl -v http://{HOSTNAME}/ipconfig/ 2>&1 | grep -E 'Connected|HTTP|Host' | head -5")
        print(output)
        
        print("\n💡 ถ้าเข้าไม่ได้จากภายนอก:")
        print("   1. ตรวจสอบ firewall: sudo ufw allow 80/tcp")
        print("   2. ตรวจสอบว่า nginx listen บน 0.0.0.0:80")
        print("   3. ตรวจสอบ network routing")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

