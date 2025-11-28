#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ลองหลาย IP
HOSTS = ["172.16.48.32", "172.16.48.29", "172.16.48.27"]
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def main():
    client = None
    hostname = None
    
    # ลองเชื่อมต่อกับ IP ต่างๆ
    for host in HOSTS:
        try:
            print(f"🔌 ลองเชื่อมต่อกับ {host}...")
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect(host, username=USERNAME, password=PASSWORD, 
                          look_for_keys=False, allow_agent=False, timeout=5)
            hostname = host
            print(f"✅ เชื่อมต่อสำเร็จ: {host}")
            break
        except:
            print(f"❌ ไม่สามารถเชื่อมต่อกับ {host}")
            if client:
                client.close()
            continue
    
    if not client:
        print("❌ ไม่สามารถเชื่อมต่อกับ server ได้")
        return
    
    try:
        print("=" * 60)
        print("🔧 แก้ไข Registry UI และ daemon.json update")
        print("=" * 60)
        
        # 1. ตรวจสอบ Registry UI error (PAGINATION_NUMBER_INVALID)
        print("\n1️⃣  ตรวจสอบ Registry UI error:")
        exit_status, output = run_command(client, "docker logs registry-ui --tail 30 2>&1 | grep -i 'pagination\|error\|100000'")
        print(output if output.strip() else "   ไม่พบ error ใน logs")
        
        # 2. ตรวจสอบ Registry config
        print("\n2️⃣  ตรวจสอบ Registry config:")
        exit_status, output = run_command(client, "cat /opt/devops-server/registry-config/config.yml 2>&1")
        if "No such file" in output:
            print("   ⚠️  ไม่มี registry-config/config.yml")
        else:
            print(output[:500])
        
        # 3. ตรวจสอบ docker-compose.yml
        print("\n3️⃣  ตรวจสอบ docker-compose.yml (registry-ui):")
        exit_status, output = run_command(client, "grep -A 15 'registry-ui:' /opt/devops-server/docker-compose.yml")
        print(output)
        
        # 4. ทดสอบ Registry API
        print("\n4️⃣  ทดสอบ Registry API:")
        exit_status, output = run_command(client, "curl -s 'http://localhost:5000/v2/_catalog?n=100' | head -5")
        print(output[:300])
        
        # 5. แก้ไข Registry UI config (แก้ปัญหา pagination)
        print("\n5️⃣  แก้ไข Registry UI config:")
        print("   ปัญหา: Registry UI พยายามดึง 100000 images แต่ registry ไม่รองรับ")
        print("   วิธีแก้: ต้องแก้ไข registry-ui environment หรือใช้ registry-ui เวอร์ชันใหม่")
        
        # 6. ตรวจสอบ set.php
        print("\n6️⃣  ตรวจสอบ set.php:")
        exit_status, output = run_command(client, "grep -c 'updateDockerDaemon' /opt/devops-server/public/ipconfig/set.php")
        if "1" in output:
            print("   ✅ มีฟังก์ชัน updateDockerDaemon")
        else:
            print("   ❌ ไม่มีฟังก์ชัน updateDockerDaemon")
        
        # ตรวจสอบว่าถูกเรียกใช้หรือไม่
        exit_status, output = run_command(client, "grep -A 5 'updateDockerDaemon(' /opt/devops-server/public/ipconfig/set.php")
        if "updateDockerDaemon(" in output:
            print("   ✅ ถูกเรียกใช้")
        else:
            print("   ❌ ไม่ถูกเรียกใช้")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        if client:
            client.close()

if __name__ == "__main__":
    main()

