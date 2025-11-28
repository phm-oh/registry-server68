#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.32"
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
        print("📖 อ่านและแก้ไข PHP Scripts")
        print("=" * 60)
        
        # 1. อ่าน set.php ทั้งหมด
        print("\n1️⃣  อ่าน set.php:")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            set_php = f.read().decode('utf-8')
        sftp.close()
        
        # ตรวจสอบว่ามี updateDockerDaemon และเรียกใช้หรือไม่
        if "updateDockerDaemon" in set_php and "updateDockerDaemon(" in set_php:
            print("   ✅ มีฟังก์ชัน updateDockerDaemon และถูกเรียกใช้")
        else:
            print("   ❌ ไม่มีหรือไม่ถูกเรียกใช้")
        
        # 2. อ่าน nat.php ทั้งหมด
        print("\n2️⃣  อ่าน nat.php:")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
            nat_php = f.read().decode('utf-8')
        sftp.close()
        print(f"   ความยาว: {len(nat_php)} ตัวอักษร")
        
        # 3. ตรวจสอบ sudoers
        print("\n3️⃣  ตรวจสอบ sudoers:")
        exit_status, output = run_command(client, "sudo -l 2>&1 | grep -E '(cp|systemctl|tee|iptables)' | head -10")
        print(output if output.strip() else "   ไม่พบ sudo permissions")
        
        # 4. ทดสอบ set.php
        print("\n4️⃣  ทดสอบ set.php (ใช้ IP เดิม):")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        
        test_data = f'{{"ip1":"{current_ip1}","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"{current_ip2}","reboot":false}}'
        curl_cmd = f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_data}'"
        exit_status, output = run_command(client, curl_cmd)
        print(f"   ผลลัพธ์: {output}")
        
        # ตรวจสอบ daemon.json หลังทดสอบ
        time.sleep(2)
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(f"   daemon.json: {output[:200]}")
        
        # 5. ทดสอบ nat.php
        print("\n5️⃣  ทดสอบ nat.php (เปิด NAT):")
        exit_status, output = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":1}'")
        print(f"   ผลลัพธ์: {output}")
        
        # ตรวจสอบ iptables
        exit_status, output = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep 'ens18' | head -2")
        print(f"   iptables: {output}")
        
        # 6. ทดสอบ nat.php (ปิด NAT)
        print("\n6️⃣  ทดสอบ nat.php (ปิด NAT):")
        exit_status, output = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":0}'")
        print(f"   ผลลัพธ์: {output}")
        
        # ตรวจสอบ iptables
        exit_status, output = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep 'ens18' | head -2")
        print(f"   iptables: {output}")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import time
    main()

