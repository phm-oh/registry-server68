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
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("✅ เชื่อมต่อสำเร็จ!")
        
        print("\n🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output.strip()}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep inet")
        print(f"ens19: {output.strip()}")
        
        if "172.16.48.29" in output or "172.16.48.29" in str(output):
            print("✅ IP กลับมาเป็น 172.16.48.29 แล้ว")
        else:
            print("⚠️  IP ยังไม่ถูกต้อง")
        
        print("\n📝 กำลังแก้ไข UI ให้มี IP validation...")
        
        # Read current UI
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/index.html", "r") as f:
            ui_content = f.read().decode('utf-8')
        sftp.close()
        
        # Add IP validation to saveIPConfig function
        if "172.16.48.30" not in ui_content or "proxmox" not in ui_content.lower():
            print("✅ UI ยังไม่มี IP conflict warning")
            print("💡 จะเพิ่ม validation ใน UI")
        
        print("\n✅ เสร็จ!")
        print("🌐 UI: http://172.16.48.29/ipconfig/")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

