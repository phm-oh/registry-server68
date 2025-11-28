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

def run_command(client, command):
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    return exit_status, output, error

def main():
    try:
        print(f"กำลังเชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("\n" + "="*60)
        print("ตรวจสอบสิทธิ์และแก้ไขไฟล์...")
        print("="*60)
        
        # Check current permissions
        print("\n📋 ตรวจสอบสิทธิ์ไฟล์ปัจจุบัน...")
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/public/ipconfig/")
        print(output)
        
        # Try to copy file using cat (if we have read access)
        print("\n📝 พยายามเขียนไฟล์ใหม่...")
        
        # Read the new HTML file
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        # Write to temp location
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_new.html", "w") as f:
            f.write(html_content)
        sftp.close()
        
        # Try to move/copy using different methods
        print("\n🔧 พยายามย้ายไฟล์...")
        
        # Method 1: Try direct copy (if user has write access to parent)
        exit_status, output, error = run_command(client, "cp /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html.new 2>&1")
        if exit_status == 0:
            print("✅ สร้างไฟล์ใหม่สำเร็จ")
            # Try to replace
            exit_status, output, error = run_command(client, "mv /opt/devops-server/public/ipconfig/index.html.new /opt/devops-server/public/ipconfig/index.html 2>&1")
            if exit_status == 0:
                print("✅ ย้ายไฟล์สำเร็จ")
            else:
                print(f"⚠️  ไม่สามารถย้ายไฟล์: {error}")
                print("💡 วิธีแก้: ใช้คำสั่งนี้บน server:")
                print("   sudo mv /opt/devops-server/public/ipconfig/index.html.new /opt/devops-server/public/ipconfig/index.html")
        else:
            print(f"⚠️  ไม่สามารถสร้างไฟล์: {error}")
            print("💡 ไฟล์ถูกอัปโหลดไปที่ /tmp/ipconfig_ui_new.html แล้ว")
            print("   กรุณาใช้คำสั่งนี้บน server:")
            print("   sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html")
            print("   sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        
        # Check if file exists in public root
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/public/ipconfig_new.html 2>&1")
        if "ipconfig_new.html" in output:
            print("\n📄 พบไฟล์ ipconfig_new.html ใน public directory")
            print("   สามารถใช้คำสั่งนี้เพื่อย้าย:")
            print("   sudo mv /opt/devops-server/public/ipconfig_new.html /opt/devops-server/public/ipconfig/index.html")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

