#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.30"  # IP ใหม่
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=8):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def main():
    try:
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        print("✅ เชื่อมต่อสำเร็จ!")
        
        print("\n🔍 ตรวจสอบ IP...")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output.strip()}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep inet")
        print(f"ens19: {output.strip()}")
        
        print("\n💡 ถ้าต้องการเปลี่ยน IP กลับ:")
        print("   ใช้ UI ที่: http://172.16.48.30/ipconfig/")
        print("   หรือแก้ไข netplan โดยตรง")
        
        client.close()
    except Exception as e:
        print(f"❌ ไม่สามารถเชื่อมต่อได้: {e}")
        print("\n💡 ลอง:")
        print("   1. ssh dev@172.16.48.30")
        print("   2. หรือรอสักครู่แล้วลองใหม่")
        print("   3. หรือเข้าผ่าน console/VM interface")

if __name__ == "__main__":
    main()

