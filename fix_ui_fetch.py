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
        
        # Read current UI file
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/index.html", "r") as f:
            ui_content = f.read().decode('utf-8')
        sftp.close()
        
        # Check fetch URLs
        print("🔍 ตรวจสอบ fetch URLs ใน UI...")
        if "fetch('/ip.txt" in ui_content:
            print("✅ ใช้ '/ip.txt'")
        if "fetch('/ipconfig/nat.txt" in ui_content:
            print("✅ ใช้ '/ipconfig/nat.txt'")
        
        # Test from browser perspective
        print("\n🧪 ทดสอบ fetch URLs...")
        stdin, stdout, stderr = client.exec_command("curl -s http://localhost/ip.txt 2>&1", timeout=5)
        output = stdout.read().decode('utf-8', errors='replace')
        print(f"GET /ip.txt: {output[:50]}")
        
        stdin, stdout, stderr = client.exec_command("curl -s http://localhost/ipconfig/nat.txt 2>&1", timeout=5)
        output = stdout.read().decode('utf-8', errors='replace')
        print(f"GET /ipconfig/nat.txt: {output[:50]}")
        
        # Check if there are CORS issues
        print("\n🔍 ตรวจสอบ CORS headers...")
        stdin, stdout, stderr = client.exec_command("curl -I http://localhost/ip.txt 2>&1 | grep -i 'access-control'", timeout=5)
        output = stdout.read().decode('utf-8', errors='replace')
        if output.strip():
            print(f"CORS headers: {output}")
        else:
            print("⚠️  ไม่มี CORS headers (อาจจะไม่จำเป็นสำหรับ static files)")
        
        # Check nginx config for static files
        print("\n🔍 ตรวจสอบ nginx config สำหรับ static files...")
        stdin, stdout, stderr = client.exec_command("docker exec nginx cat /etc/nginx/conf.d/default.conf | grep -A 5 'location / {'", timeout=5)
        output = stdout.read().decode('utf-8', errors='replace')
        print(output)
        
        print("\n💡 ถ้ายังมีปัญหา ลอง:")
        print("   1. เปิด Developer Tools (F12)")
        print("   2. ดู Console tab สำหรับ errors")
        print("   3. ดู Network tab ว่ามี requests ไปยัง /ip.txt และ /ipconfig/nat.txt หรือไม่")
        print("   4. Hard refresh (Ctrl+F5)")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

