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
        
        print("=" * 60)
        print("🔧 แก้ไข Registry UI และ set.php")
        print("=" * 60)
        
        # 1. แก้ไข docker-compose.yml สำหรับ Registry UI
        print("\n1️⃣  แก้ไข docker-compose.yml (Registry UI):")
        print("   เพิ่ม CATALOG_ELEMENTS_LIMIT เพื่อจำกัดจำนวน images")
        
        # อ่าน docker-compose.yml
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/docker-compose.yml", "r") as f:
            compose_content = f.read().decode('utf-8')
        sftp.close()
        
        # แก้ไข registry-ui section
        if "CATALOG_ELEMENTS_LIMIT" not in compose_content:
            # หา registry-ui section และเพิ่ม environment variable
            if "registry-ui:" in compose_content:
                # แทนที่ environment section
                new_env = """    environment:
      - REGISTRY_URL=http://registry:5000
      - DELETE_IMAGES=true
      - CATALOG_ELEMENTS_LIMIT=1000"""
                
                # แทนที่ environment เดิม
                import re
                pattern = r'(\s+registry-ui:.*?environment:\s+)(- REGISTRY_URL=.*?\n)(\s+- DELETE_IMAGES=.*?\n)'
                replacement = r'\1' + new_env.split('\n')[1] + '\n' + new_env.split('\n')[2] + '\n' + new_env.split('\n')[3] + '\n'
                compose_content = re.sub(pattern, replacement, compose_content, flags=re.DOTALL)
                
                # เขียนกลับ
                sftp = client.open_sftp()
                with sftp.file("/tmp/docker-compose.yml.new", "w") as f:
                    f.write(compose_content)
                sftp.close()
                
                print("   ✅ สร้าง docker-compose.yml ใหม่ที่ /tmp/docker-compose.yml.new")
                print("   📋 รันคำสั่งนี้บน server:")
                print("      sudo cp /tmp/docker-compose.yml.new /opt/devops-server/docker-compose.yml")
                print("      cd /opt/devops-server && docker compose up -d registry-ui")
        else:
            print("   ✅ มี CATALOG_ELEMENTS_LIMIT อยู่แล้ว")
        
        # 2. อัปเดต set.php
        print("\n2️⃣  อัปเดต set.php:")
        print("   ตรวจสอบว่ามีฟังก์ชัน updateDockerDaemon หรือไม่")
        
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            set_php = f.read().decode('utf-8')
        sftp.close()
        
        if "function updateDockerDaemon" not in set_php:
            print("   ❌ ไม่มีฟังก์ชัน updateDockerDaemon")
            print("   📋 ต้องอัปเดต set.php:")
            print("      sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        else:
            print("   ✅ มีฟังก์ชัน updateDockerDaemon")
            # ตรวจสอบว่าถูกเรียกใช้หรือไม่
            if "updateDockerDaemon(" in set_php:
                print("   ✅ ถูกเรียกใช้")
            else:
                print("   ❌ ไม่ถูกเรียกใช้")
        
        # 3. สร้างสคริปต์แก้ไขทั้งหมด
        print("\n3️⃣  สร้างสคริปต์แก้ไขทั้งหมด:")
        fix_script = """#!/bin/bash
# แก้ไข Registry UI pagination issue
cd /opt/devops-server

# Backup
cp docker-compose.yml docker-compose.yml.backup.$(date +%Y%m%d_%H%M%S)

# แก้ไข docker-compose.yml
sed -i '/registry-ui:/,/depends_on:/ {
  /environment:/a\\
      - CATALOG_ELEMENTS_LIMIT=1000
  /- DELETE_IMAGES=true/a\\
      - CATALOG_ELEMENTS_LIMIT=1000
}' docker-compose.yml

# หรือใช้วิธีอื่น - แทนที่ environment section ทั้งหมด
cat > /tmp/registry-ui-env.txt << 'EOF'
    environment:
      - REGISTRY_URL=http://registry:5000
      - DELETE_IMAGES=true
      - CATALOG_ELEMENTS_LIMIT=1000
EOF

# Restart registry-ui
docker compose up -d registry-ui

echo "✅ แก้ไข Registry UI สำเร็จ!"
echo "💡 รอสักครู่แล้วลอง refresh หน้า http://172.16.48.29:8080/"
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/fix_registry_ui.sh", "w") as f:
            f.write(fix_script)
        sftp.close()
        
        run_command(client, "chmod +x /tmp/fix_registry_ui.sh")
        
        print("   ✅ สร้างสคริปต์ที่ /tmp/fix_registry_ui.sh")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n📋 ขั้นตอนแก้ไข:")
        print("   1. แก้ไข Registry UI (รันบน server):")
        print("      bash /tmp/fix_registry_ui.sh")
        print("      หรือแก้ไข docker-compose.yml ด้วยตนเอง:")
        print("      เพิ่ม - CATALOG_ELEMENTS_LIMIT=1000 ใน environment ของ registry-ui")
        print("   2. อัปเดต set.php (ถ้ายังไม่มี updateDockerDaemon):")
        print("      sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        print("   3. Restart registry-ui:")
        print("      cd /opt/devops-server && docker compose up -d registry-ui")
        print("   4. ทดสอบ:")
        print("      - เปิด http://172.16.48.29:8080/ ควรแสดง images แล้ว")
        print("      - เปลี่ยน IP จาก UI ควรอัปเดต daemon.json อัตโนมัติ")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

