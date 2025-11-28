#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.32"  # IP ใหม่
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
        print("🔧 อัปเดต IP และ Docker daemon.json")
        print("=" * 60)
        
        # 1. ตรวจสอบ IP ปัจจุบัน
        print("\n1️⃣  ตรวจสอบ IP ปัจจุบัน:")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        print(f"   ens18: {current_ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        print(f"   ens19: {current_ip2}")
        
        # 2. ตรวจสอบ daemon.json ปัจจุบัน
        print("\n2️⃣  ตรวจสอบ daemon.json ปัจจุบัน:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(output)
        
        # 3. สร้างสคริปต์อัปเดต
        ip1_addr = current_ip1.split('/')[0]
        ip2_addr = current_ip2.split('/')[0]
        
        update_script = f"""#!/bin/bash
# อัปเดต ip.txt
echo -e "{current_ip1}\\n{current_ip2}" | sudo tee /opt/devops-server/public/ip.txt > /dev/null

# อัปเดต daemon.json
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{{
  "insecure-registries": [
    "localhost:5000",
    "{ip1_addr}:5000",
    "{ip2_addr}:5000"
  ]
}}
EOF

# Restart Docker
sudo systemctl restart docker

echo "✅ อัปเดตสำเร็จ!"
echo "IP: ens18={current_ip1}, ens19={current_ip2}"
echo "daemon.json: {ip1_addr}:5000, {ip2_addr}:5000"
"""
        
        # 4. อัปโหลดสคริปต์
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ip_and_daemon.sh", "w") as f:
            f.write(update_script)
        sftp.close()
        
        run_command(client, "chmod +x /tmp/update_ip_and_daemon.sh")
        
        print("\n✅ สร้างสคริปต์ที่ /tmp/update_ip_and_daemon.sh แล้ว")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   bash /tmp/update_ip_and_daemon.sh")
        
        print("\n" + "=" * 60)
        print("📋 หรือรันคำสั่งนี้ทีละคำสั่ง:")
        print("=" * 60)
        print(f"echo -e '{current_ip1}\\n{current_ip2}' | sudo tee /opt/devops-server/public/ip.txt")
        print("")
        print(f"sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'")
        print(json.dumps({
            "insecure-registries": [
                "localhost:5000",
                f"{ip1_addr}:5000",
                f"{ip2_addr}:5000"
            ]
        }, indent=2))
        print("EOF")
        print("")
        print("sudo systemctl restart docker")
        
        # 5. ตรวจสอบ set.php
        print("\n5️⃣  ตรวจสอบ set.php:")
        exit_status, output = run_command(client, "grep -c 'updateDockerDaemon' /opt/devops-server/public/ipconfig/set.php 2>&1")
        if "1" in output or "0" not in output:
            print("   ✅ set.php มีฟังก์ชัน updateDockerDaemon")
        else:
            print("   ⚠️  set.php ยังไม่มีฟังก์ชัน updateDockerDaemon")
            print("   💡 ต้องอัปเดต set.php:")
            print("      sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n💡 หลังจากรันสคริปต์:")
        print("   1. Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        print(f"   2. ตรวจสอบ UI: http://{ip1_addr}/ipconfig/")
        print(f"   3. ทดสอบ Docker pull: docker pull {ip1_addr}:5000/alpine:latest")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        print(f"\n💡 ลองใช้ IP อื่น: ssh dev@172.16.48.32")

if __name__ == "__main__":
    main()

