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
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Check current file
        print("\n🔍 ตรวจสอบไฟล์ปัจจุบัน...")
        exit_status, output, error = run_command(client, "grep -n 'เด็ก' /opt/devops-server/public/ipconfig/index.html | head -5")
        print("พบคำว่า 'เด็ก' ในไฟล์:")
        print(output if output else "ไม่พบ")
        
        exit_status, output, error = run_command(client, "grep -n 'footer' /opt/devops-server/public/ipconfig/index.html | head -3")
        print("\nพบ 'footer' ในไฟล์:")
        print(output if output else "ไม่พบ")
        
        # Read new UI file
        print("\n📖 อ่านไฟล์ UI ใหม่...")
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        # Verify new file has correct content
        if "ผู้เข้าแข่งขัน" not in ui_content:
            print("❌ ไฟล์ ipconfig_ui.html ไม่มี 'ผู้เข้าแข่งขัน'!")
            return
        
        if "footer" not in ui_content:
            print("❌ ไฟล์ ipconfig_ui.html ไม่มี 'footer'!")
            return
        
        print("✅ ไฟล์ใหม่มี 'ผู้เข้าแข่งขัน' และ 'footer'")
        
        # Upload to /tmp
        print("\n📤 อัปโหลดไฟล์ไปยัง /tmp...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_fixed.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        print("✅ อัปโหลดสำเร็จ")
        
        # Verify uploaded file
        exit_status, output, error = run_command(client, "grep -c 'ผู้เข้าแข่งขัน' /tmp/ipconfig_ui_fixed.html")
        print(f"\nจำนวน 'ผู้เข้าแข่งขัน' ในไฟล์ที่อัปโหลด: {output.strip()}")
        
        exit_status, output, error = run_command(client, "grep -c 'footer' /tmp/ipconfig_ui_fixed.html")
        print(f"จำนวน 'footer' ในไฟล์ที่อัปโหลด: {output.strip()}")
        
        # Create a simple update command
        print("\n📝 สร้างคำสั่งอัปเดต...")
        update_cmd = """#!/bin/bash
echo "🔄 Updating UI file..."
sudo cp /opt/devops-server/public/ipconfig/index.html /opt/devops-server/public/ipconfig/index.html.backup.$(date +%Y%m%d_%H%M%S)
sudo cp /tmp/ipconfig_ui_fixed.html /opt/devops-server/public/ipconfig/index.html
sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
sudo chown root:root /opt/devops-server/public/ipconfig/index.html
echo "✅ Done!"
echo ""
echo "ตรวจสอบ:"
grep -c "ผู้เข้าแข่งขัน" /opt/devops-server/public/ipconfig/index.html && echo "✅ พบ 'ผู้เข้าแข่งขัน'" || echo "❌ ไม่พบ"
grep -c "footer" /opt/devops-server/public/ipconfig/index.html && echo "✅ พบ 'footer'" || echo "❌ ไม่พบ"
tail -10 /opt/devops-server/public/ipconfig/index.html | grep -i footer
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ui_now.sh", "w") as f:
            f.write(update_cmd)
        sftp.close()
        
        run_command(client, "chmod +x /tmp/update_ui_now.sh")
        
        print("\n" + "="*60)
        print("✅ ไฟล์พร้อมอัปเดต!")
        print("="*60)
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   sudo bash /tmp/update_ui_now.sh")
        print("")
        print("   หรือรันคำสั่งนี้:")
        print("   sudo cp /tmp/ipconfig_ui_fixed.html /opt/devops-server/public/ipconfig/index.html")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        print("")
        print("🌐 หลังจากนั้น hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

