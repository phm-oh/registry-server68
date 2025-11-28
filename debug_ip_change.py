#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=15):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        return exit_status, output, error
    except:
        return -1, "", ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        current_ip1 = output.strip()
        print(f"ens18: {current_ip1}")
        
        exit_status, output, error = run_command(client, "ip -4 addr show ens19 | grep inet")
        current_ip2 = output.strip()
        print(f"ens19: {current_ip2}")
        
        # Check netplan config
        print("\n🔍 ตรวจสอบ netplan config...")
        exit_status, output, error = run_command(client, "sudo cat /etc/netplan/50-cloud-init.yaml 2>&1")
        if "Permission denied" not in output:
            print(f"Netplan config:\n{output[:400]}")
        else:
            print("⚠️  ไม่สามารถอ่าน netplan (permission denied)")
        
        # Test set.php with different IP
        print("\n🧪 ทดสอบเปลี่ยน IP...")
        # Get current IP and change last octet
        import re
        match = re.search(r'(\d+\.\d+\.\d+\.\d+)', current_ip1)
        if match:
            current_ip = match.group(1)
            parts = current_ip.split('.')
            new_ip = f"{parts[0]}.{parts[1]}.{parts[2]}.{int(parts[3])+1}"
            new_ip1 = f"{new_ip}/22"
        else:
            new_ip1 = "172.16.48.30/22"
        
        test_json = f'{{"ip1":"{new_ip1}","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.2/24","reboot":false}}'
        
        print(f"เปลี่ยน IP เป็น: {new_ip1}")
        exit_status, output, error = run_command(client, 
            f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_json}'")
        print(f"Response: {output}")
        
        time.sleep(3)
        
        # Check netplan after change
        print("\n🔍 ตรวจสอบ netplan หลังเปลี่ยน IP...")
        exit_status, output, error = run_command(client, "sudo cat /etc/netplan/50-cloud-init.yaml 2>&1")
        if "Permission denied" not in output:
            print(f"Netplan config:\n{output[:400]}")
            if new_ip1.split('/')[0] in output:
                print("✅ Netplan config มี IP ใหม่")
            else:
                print("❌ Netplan config ยังไม่มี IP ใหม่")
        else:
            print("⚠️  ไม่สามารถอ่าน netplan")
        
        # Check if netplan apply was successful
        print("\n🔍 ตรวจสอบ netplan apply...")
        exit_status, output, error = run_command(client, "sudo netplan apply 2>&1")
        print(f"Netplan apply result: {output}")
        
        time.sleep(2)
        
        # Check IP after apply
        print("\n🔍 ตรวจสอบ IP หลัง netplan apply...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output}")
        
        if new_ip1.split('/')[0] in output:
            print("✅ IP เปลี่ยนแล้ว!")
        else:
            print("❌ IP ยังไม่เปลี่ยน")
            print("\n💡 ปัญหาอาจจะเป็น:")
            print("   1. netplan apply ไม่สำเร็จ (ต้องการ sudo password)")
            print("   2. netplan config ไม่ถูกต้อง")
            print("   3. network interface ต้อง restart")
        
        # Check sudoers
        print("\n🔍 ตรวจสอบ sudoers...")
        exit_status, output, error = run_command(client, "sudo cat /etc/sudoers.d/dev_netplan 2>&1 | head -10")
        if "Permission denied" not in output:
            print(f"Sudoers: {output}")
        else:
            print("⚠️  Sudoers file ไม่มีหรือไม่มีสิทธิ์อ่าน")
            print("💡 ต้องตั้งค่า passwordless sudo สำหรับ netplan")
        
        # Check set.php content
        print("\n🔍 ตรวจสอบ set.php...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            set_content = f.read().decode('utf-8')
        sftp.close()
        
        if "netplan apply" in set_content:
            print("✅ set.php มี netplan apply")
        else:
            print("❌ set.php ไม่มี netplan apply")
        
        if "sudo" in set_content and "netplan" in set_content:
            print("✅ set.php ใช้ sudo netplan")
        else:
            print("⚠️  set.php อาจจะไม่ใช้ sudo")
        
        print("\n" + "="*60)
        print("💡 วิธีแก้:")
        print("   1. ตั้งค่า passwordless sudo สำหรับ netplan")
        print("   2. ตรวจสอบว่า set.php ใช้ sudo netplan apply")
        print("   3. ตรวจสอบ netplan config syntax")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

