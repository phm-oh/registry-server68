#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status(timeout=timeout)
        output = stdout.read(timeout=timeout).decode('utf-8', errors='replace')
        error = stderr.read(timeout=timeout).decode('utf-8', errors='replace')
        return exit_status, output, error
    except:
        return -1, "", "timeout"

def main():
    try:
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Read the new UI file
        print("\n📖 อ่านไฟล์ UI ใหม่...")
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        print(f"ขนาดไฟล์: {len(ui_content)} bytes")
        print(f"มี footer: {'footer' in ui_content}")
        print(f"มี 'ผู้เข้าแข่งขัน': {'ผู้เข้าแข่งขัน' in ui_content}")
        
        # Upload to temp location first
        print("\n📤 อัปโหลดไฟล์ไปยัง /tmp...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_new.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        print("✅ อัปโหลดไปยัง /tmp สำเร็จ")
        
        # Check current file
        print("\n🔍 ตรวจสอบไฟล์ปัจจุบัน...")
        exit_status, output, error = run_command(client, "head -20 /opt/devops-server/public/ipconfig/index.html")
        print("20 บรรทัดแรกของไฟล์ปัจจุบัน:")
        print(output)
        
        # Backup old file
        print("\n💾 Backup ไฟล์เก่า...")
        run_command(client, "sudo cp /opt/devops-server/public/ipconfig/index.html /opt/devops-server/public/ipconfig/index.html.backup.$(date +%Y%m%d_%H%M%S)")
        
        # Replace file using sudo
        print("\n🔄 Replace ไฟล์...")
        exit_status, output, error = run_command(client, "sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html")
        if exit_status == 0:
            print("✅ Replace สำเร็จ")
        else:
            print(f"⚠️  Error: {error}")
            # Try alternative method
            print("ลองวิธีอื่น...")
            sftp = client.open_sftp()
            with sftp.file("/opt/devops-server/public/ipconfig/index.html.new", "w") as f:
                f.write(ui_content)
            sftp.close()
            run_command(client, "sudo mv /opt/devops-server/public/ipconfig/index.html.new /opt/devops-server/public/ipconfig/index.html")
        
        # Set permissions
        print("\n🔐 ตั้งค่าสิทธิ์...")
        run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        run_command(client, "sudo chown root:root /opt/devops-server/public/ipconfig/index.html")
        
        # Verify new file
        print("\n✅ ตรวจสอบไฟล์ใหม่...")
        exit_status, output, error = run_command(client, "head -20 /opt/devops-server/public/ipconfig/index.html")
        print("20 บรรทัดแรกของไฟล์ใหม่:")
        print(output)
        
        # Check for footer
        exit_status, output, error = run_command(client, "grep -i 'footer' /opt/devops-server/public/ipconfig/index.html | head -3")
        print("\nตรวจสอบ footer:")
        print(output if output else "ไม่พบ footer")
        
        # Check for "ผู้เข้าแข่งขัน"
        exit_status, output, error = run_command(client, "grep -i 'ผู้เข้าแข่งขัน' /opt/devops-server/public/ipconfig/index.html | head -2")
        print("\nตรวจสอบ 'ผู้เข้าแข่งขัน':")
        print(output if output else "ไม่พบ")
        
        # Restart PHP server to clear cache
        print("\n🔄 Restart PHP server...")
        run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true")
        time.sleep(1)
        run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
        time.sleep(2)
        
        # Reload nginx
        print("\n🔄 Reload nginx...")
        run_command(client, "docker exec nginx nginx -s reload 2>&1")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print("💡 ลอง hard refresh (Ctrl+F5) หรือ clear cache")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

