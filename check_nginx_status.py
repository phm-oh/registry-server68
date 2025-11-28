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
        
        print("🔍 ตรวจสอบ nginx container...")
        exit_status, output = run_command(client, "docker ps | grep nginx")
        print(f"Nginx container: {output}")
        
        if "nginx" not in output:
            print("❌ Nginx container ไม่ทำงาน!")
            print("🚀 กำลังเริ่ม nginx...")
            run_command(client, "cd /opt/devops-server && docker compose up -d nginx")
            import time
            time.sleep(2)
        
        print("\n🔍 ตรวจสอบ nginx status...")
        exit_status, output = run_command(client, "docker ps | grep nginx")
        print(output)
        
        print("\n🔍 ตรวจสอบ port 80...")
        exit_status, output = run_command(client, "ss -tlnp | grep :80 || netstat -tlnp | grep :80")
        print(f"Port 80: {output}")
        
        print("\n🔍 ตรวจสอบไฟล์ index.html...")
        exit_status, output = run_command(client, "ls -la /opt/devops-server/public/ipconfig/index.html")
        print(output)
        
        print("\n🧪 ทดสอบ nginx จาก host...")
        exit_status, output = run_command(client, "curl -I http://localhost/ipconfig/ 2>&1 | head -5")
        print(output)
        
        print("\n🧪 ทดสอบ nginx จาก container...")
        exit_status, output = run_command(client, "docker exec nginx curl -I http://localhost/ipconfig/ 2>&1 | head -5")
        print(output)
        
        print("\n🔍 ตรวจสอบ nginx logs...")
        exit_status, output = run_command(client, "docker logs nginx --tail 10 2>&1")
        print(output)
        
        print("\n🔍 ตรวจสอบ nginx config...")
        exit_status, output = run_command(client, "docker exec nginx nginx -t 2>&1")
        print(output)
        
        # Check network mode
        print("\n🔍 ตรวจสอบ network mode...")
        exit_status, output = run_command(client, "docker inspect nginx --format '{{.HostConfig.NetworkMode}}'")
        print(f"Network mode: {output.strip()}")
        
        # If using host network, check if port 80 is available
        if "host" in output.lower():
            print("\n💡 ใช้ host network mode")
            exit_status, output = run_command(client, "ss -tlnp | grep :80")
            if ":80" in output:
                print("✅ Port 80 กำลัง listen")
            else:
                print("❌ Port 80 ไม่ได้ listen")
        else:
            print("\n💡 ใช้ bridge network mode")
            exit_status, output = run_command(client, "docker port nginx")
            print(f"Port mapping: {output}")
        
        print("\n" + "="*60)
        print("💡 วิธีแก้:")
        print("   1. ถ้า nginx ไม่ทำงาน: docker compose up -d nginx")
        print("   2. ถ้า port 80 ไม่ได้ listen: ตรวจสอบ nginx config")
        print("   3. ถ้าใช้ host network: ตรวจสอบว่าไม่มี service อื่นใช้ port 80")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

