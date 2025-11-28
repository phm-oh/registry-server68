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
        print("🔍 ตรวจสอบและแก้ไข PHP Scripts")
        print("=" * 60)
        
        # 1. ตรวจสอบ set.php
        print("\n1️⃣  ตรวจสอบ set.php:")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/set.php | grep -A 5 'updateDockerDaemon' | head -10")
        if "function updateDockerDaemon" in output:
            print("   ✅ มีฟังก์ชัน updateDockerDaemon")
        else:
            print("   ❌ ไม่มีฟังก์ชัน updateDockerDaemon")
        
        # 2. ตรวจสอบ nat.php
        print("\n2️⃣  ตรวจสอบ nat.php:")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.php | head -50")
        print(output[:500])
        
        # 3. ตรวจสอบ sudoers
        print("\n3️⃣  ตรวจสอบ sudoers:")
        exit_status, output = run_command(client, "sudo cat /etc/sudoers.d/dev_netplan 2>&1")
        print(output)
        
        # 4. ทดสอบ nat.php
        print("\n4️⃣  ทดสอบ nat.php:")
        exit_status, output = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":1}'")
        print(f"   ผลลัพธ์: {output}")
        
        # 5. ตรวจสอบ iptables
        print("\n5️⃣  ตรวจสอบ iptables NAT rules:")
        exit_status, output = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep MASQUERADE")
        print(output)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

