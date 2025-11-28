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

def run_quick(client, command):
    stdin, stdout, stderr = client.exec_command(command, timeout=5)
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
        
        print("🔍 ตรวจสอบ netplan apply...")
        exit_status, output = run_quick(client, "sudo netplan apply 2>&1 | head -3")
        if "password" in output.lower():
            print("❌ ต้องการ sudo password")
            print("💡 ตั้งค่า passwordless sudo:")
            print("   sudo cp /tmp/sudoers_dev_final /etc/sudoers.d/dev_netplan")
            print("   sudo chmod 440 /etc/sudoers.d/dev_netplan")
        else:
            print(f"Result: {output[:100]}")
        
        print("\n🔍 ตรวจสอบ IP...")
        exit_status, output = run_quick(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output.strip()}")
        
        print("\n🔍 ตรวจสอบ netplan config...")
        exit_status, output = run_quick(client, "sudo cat /etc/netplan/50-cloud-init.yaml 2>&1 | head -10")
        if "Permission denied" not in output:
            print(output)
        else:
            print("⚠️  Permission denied")
        
        print("\n💡 วิธีแก้:")
        print("   1. ตั้งค่า passwordless sudo (ดูด้านบน)")
        print("   2. ตรวจสอบว่า set.php ใช้ sudo netplan apply")
        print("   3. ตรวจสอบ netplan config syntax")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

