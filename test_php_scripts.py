#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=10):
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
        
        print("🧪 ทดสอบ nat.php กับ JSON...")
        exit_status, output, error = run_command(client, 
            "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":false}'")
        print(f"Response: {output}")
        
        # Try to parse JSON
        try:
            result = json.loads(output)
            print(f"✅ ได้ JSON response: {result}")
        except:
            print(f"❌ ไม่ใช่ JSON: {output}")
        
        import time
        time.sleep(1)
        
        print("\n🔍 ตรวจสอบ nat.txt หลังปิด NAT...")
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"NAT status: {output.strip()}")
        
        print("\n🔍 ตรวจสอบ iptables...")
        exit_status, output, error = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep MASQUERADE")
        print(f"IPTables: {output}")
        
        # Test set.php
        print("\n🧪 ทดสอบ set.php กับ JSON...")
        test_json = '{"ip1":"172.16.48.29/22","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.1/24","reboot":false}'
        exit_status, output, error = run_command(client, 
            f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_json}'")
        print(f"Response: {output}")
        
        try:
            result = json.loads(output)
            print(f"✅ ได้ JSON response: {result}")
        except:
            print(f"❌ ไม่ใช่ JSON: {output}")
        
        time.sleep(2)
        
        print("\n🔍 ตรวจสอบ netplan...")
        exit_status, output, error = run_command(client, "sudo cat /etc/netplan/50-cloud-init.yaml 2>&1")
        if "Permission denied" not in output:
            print(f"Netplan: {output[:300]}")
        else:
            print("⚠️  ไม่สามารถอ่าน netplan (permission denied)")
        
        print("\n🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output}")
        
        # Check if PHP server is running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 || ss -tlnp | grep :8081")
        if ":8081" in output:
            print("✅ PHP server ทำงานอยู่")
        else:
            print("❌ PHP server ไม่ทำงาน")
            print("🚀 กำลังเริ่ม PHP server...")
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            time.sleep(2)
        
        print("\n💡 ถ้า PHP scripts ทำงานได้ แต่ UI ยังไม่เปลี่ยน:")
        print("   1. Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        print("   2. เปิด Developer Tools (F12) → Console tab → ดู errors")
        print("   3. เปิด Network tab → ดู requests → ดู response")
        print("   4. ลองเปิดใน Incognito mode")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

