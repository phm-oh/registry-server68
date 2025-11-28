#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.27"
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
        print("📝 สร้างสคริปต์อัปเดต IP และ daemon.json")
        print("=" * 60)
        
        # 1. ตรวจสอบ IP ปัจจุบัน
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        
        print(f"\nIP ปัจจุบัน: ens18={current_ip1}, ens19={current_ip2}")
        
        ip1_addr = current_ip1.split('/')[0]
        ip2_addr = current_ip2.split('/')[0]
        
        # 2. สร้างสคริปต์อัปเดต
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
        
        # 3. อัปโหลดสคริปต์
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ip_and_daemon.sh", "w") as f:
            f.write(update_script)
        sftp.close()
        
        # 4. ตั้งค่า permissions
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
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
