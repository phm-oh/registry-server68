#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import socket

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def test_connection(ip):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((ip, 22))
        sock.close()
        return result == 0
    except:
        return False

def main():
    print("🔍 ตรวจสอบ SSH access...")
    
    # Try original IP
    if test_connection("172.16.48.29"):
        print("✅ 172.16.48.29: SSH เปิดอยู่")
        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect("172.16.48.29", username=USERNAME, password=PASSWORD, 
                          look_for_keys=False, allow_agent=False, timeout=5)
            
            stdin, stdout, stderr = client.exec_command("ip -4 addr show ens18 | grep inet", timeout=5)
            output = stdout.read().decode('utf-8', errors='replace')
            print(f"Current IP: {output.strip()}")
            
            client.close()
        except:
            print("⚠️  ไม่สามารถเชื่อมต่อ SSH")
    else:
        print("❌ 172.16.48.29: SSH ไม่เปิด")
    
    # Try new IP
    if test_connection("172.16.48.30"):
        print("✅ 172.16.48.30: SSH เปิดอยู่")
        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect("172.16.48.30", username=USERNAME, password=PASSWORD, 
                          look_for_keys=False, allow_agent=False, timeout=5)
            
            stdin, stdout, stderr = client.exec_command("ip -4 addr show ens18 | grep inet", timeout=5)
            output = stdout.read().decode('utf-8', errors='replace')
            print(f"Current IP: {output.strip()}")
            
            client.close()
        except:
            print("⚠️  ไม่สามารถเชื่อมต่อ SSH")
    else:
        print("❌ 172.16.48.30: SSH ไม่เปิด")
    
    print("\n💡 ถ้า SSH เข้าไม่ได้:")
    print("   1. ใช้ IP ใหม่: ssh dev@172.16.48.30")
    print("   2. หรือเปลี่ยน IP กลับเป็น 172.16.48.29")
    print("   3. หรือเข้าผ่าน console/VM interface")

if __name__ == "__main__":
    main()

