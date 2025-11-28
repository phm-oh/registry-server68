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

def run_command_quick(client, command, timeout=5):
    """Run command with timeout"""
    try:
        stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
        exit_status = stdout.channel.recv_exit_status(timeout=timeout)
        output = stdout.read(timeout=timeout).decode('utf-8', errors='replace')
        return exit_status, output, ""
    except Exception as e:
        return -1, "", str(e)

def main():
    try:
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("✅ เชื่อมต่อสำเร็จ\n")
        
        # Quick checks
        print("🔍 ตรวจสอบ PHP server (port 8081)...")
        exit_status, output, error = run_command_quick(client, "ss -tlnp | grep :8081 || echo 'not found'", timeout=3)
        if ":8081" in output:
            print("✅ PHP server กำลังทำงาน")
        else:
            print("❌ PHP server ไม่ทำงาน")
            print("🚀 กำลังเริ่ม PHP server...")
            run_command_quick(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &", timeout=2)
            time.sleep(1)
        
        print("\n🔍 ตรวจสอบ Nginx...")
        exit_status, output, error = run_command_quick(client, "docker exec nginx nginx -t 2>&1 | tail -1", timeout=3)
        print(output)
        
        print("\n✅ ตรวจสอบเสร็จสิ้น!")
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")

if __name__ == "__main__":
    import time
    main()

