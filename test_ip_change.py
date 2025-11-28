#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"  # IP ปัจจุบัน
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
        print("🧪 ทดสอบการเปลี่ยน IP")
        print("=" * 60)
        
        # 1. ตรวจสอบ IP ปัจจุบัน
        print("\n1️⃣  IP ปัจจุบัน:")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        print(f"   ens18: {current_ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        print(f"   ens19: {current_ip2}")
        
        # 2. ตรวจสอบ daemon.json ปัจจุบัน
        print("\n2️⃣  Docker daemon.json ปัจจุบัน:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(output)
        
        # 3. ตรวจสอบ set.php
        print("\n3️⃣  ตรวจสอบ set.php:")
        exit_status, output = run_command(client, "head -20 /opt/devops-server/public/ipconfig/set.php")
        if "updateDockerDaemon" in output:
            print("   ✅ set.php มีฟังก์ชัน updateDockerDaemon")
        else:
            print("   ⚠️  set.php ยังไม่มีฟังก์ชัน updateDockerDaemon")
            print("   💡 ต้องอัปเดต set.php ก่อน")
        
        # 4. ทดสอบเปลี่ยน IP (ใช้ IP เดิมก่อน)
        print("\n4️⃣  ทดสอบการเปลี่ยน IP (ใช้ IP เดิม):")
        test_ip1 = current_ip1  # ใช้ IP เดิม
        test_ip2 = current_ip2  # ใช้ IP เดิม
        
        test_data = {
            "ip1": test_ip1,
            "gw": "172.16.48.1",
            "dns": "8.8.8.8",
            "ip2": test_ip2,
            "reboot": False
        }
        
        print(f"   ข้อมูลที่จะส่ง: {json.dumps(test_data, indent=2)}")
        
        # ส่ง request ไปยัง set.php
        curl_cmd = f"""curl -s -X POST http://localhost/ipconfig/set.php \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(test_data)}'"""
        
        print(f"\n   รันคำสั่ง: {curl_cmd}")
        exit_status, output = run_command(client, curl_cmd)
        print(f"   ผลลัพธ์: {output}")
        
        # 5. ตรวจสอบ daemon.json หลังเปลี่ยน
        print("\n5️⃣  ตรวจสอบ daemon.json หลังเปลี่ยน IP:")
        time.sleep(2)  # รอสักครู่
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(output)
        
        # ตรวจสอบว่า IP ถูกอัปเดตหรือไม่
        if test_ip1.split('/')[0] in output and test_ip2.split('/')[0] in output:
            print("   ✅ daemon.json ถูกอัปเดตแล้ว!")
        else:
            print("   ⚠️  daemon.json อาจจะยังไม่ถูกอัปเดต")
        
        # 6. ตรวจสอบ Docker service
        print("\n6️⃣  ตรวจสอบ Docker service:")
        exit_status, output = run_command(client, "sudo systemctl is-active docker")
        print(f"   Docker status: {output.strip()}")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n💡 ถ้าต้องการทดสอบเปลี่ยน IP จริง:")
        print("   1. เปิด UI: http://172.16.48.29/ipconfig/")
        print("   2. เปลี่ยน IP (เช่น 172.16.48.28 → 172.16.48.30)")
        print("   3. ตรวจสอบ daemon.json ว่าถูกอัปเดตหรือไม่")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

