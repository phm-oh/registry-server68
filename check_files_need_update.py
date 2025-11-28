#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.28"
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
        print("🔍 ตรวจสอบไฟล์ที่ต้องอัปเดต IP")
        print("=" * 60)
        
        # 1. Docker daemon.json
        print("\n1️⃣  /etc/docker/daemon.json:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        if "No such file" not in output:
            print(output)
            if "172.16.48.29" in output or "172.16.48.28" in output:
                print("   ⚠️  มี IP hardcode อยู่")
        else:
            print("   ⚠️  ยังไม่มีไฟล์นี้")
        
        # 2. คู่มือต่างๆ
        print("\n2️⃣  ไฟล์คู่มือที่มี IP:")
        exit_status, output = run_command(client, "grep -r '172.16.48' /opt/devops-server/*.md 2>/dev/null | head -5")
        if output.strip():
            print("   พบไฟล์ที่มี IP:")
            for line in output.strip().split('\n')[:5]:
                print(f"   {line}")
        
        # 3. ตรวจสอบ set.php
        print("\n3️⃣  ตรวจสอบ set.php:")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/set.php 2>&1 | head -50")
        print(output[:500])
        
        # 4. ตรวจสอบว่ามีไฟล์ config อื่นๆ ไหม
        print("\n4️⃣  ตรวจสอบไฟล์ config อื่นๆ:")
        exit_status, output = run_command(client, "find /opt/devops-server -name '*.conf' -o -name '*.yaml' -o -name '*.yml' 2>/dev/null | head -10")
        print(output)
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

