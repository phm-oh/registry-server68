#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import base64

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=15):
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
        
        # Encode to base64 to avoid shell escaping issues
        print("\n📦 Encode เป็น base64...")
        ui_b64 = base64.b64encode(ui_content.encode('utf-8')).decode('ascii')
        
        # Write using base64 decode
        print("\n📤 เขียนไฟล์ผ่าน shell...")
        command = f"""cat > /tmp/ipconfig_ui_new.html << 'EOFMARKER'
{ui_content}
EOFMARKER"""
        
        # Split into chunks if too large
        if len(command) > 100000:
            # Use base64 method instead
            print("ใช้วิธี base64...")
            sftp = client.open_sftp()
            with sftp.file("/tmp/ipconfig_ui_new.html.b64", "w") as f:
                f.write(ui_b64)
            sftp.close()
            
            # Decode on server
            exit_status, output, error = run_command(client, "base64 -d /tmp/ipconfig_ui_new.html.b64 > /tmp/ipconfig_ui_new.html && rm /tmp/ipconfig_ui_new.html.b64")
        else:
            # Use heredoc
            exit_status, output, error = run_command(client, command, timeout=30)
        
        if exit_status != 0:
            print(f"⚠️  Error: {error}")
            # Try direct upload to /tmp first
            print("ลองอัปโหลดไปยัง /tmp...")
            sftp = client.open_sftp()
            with sftp.file("/tmp/ipconfig_ui_new.html", "w") as f:
                f.write(ui_content)
            sftp.close()
        
        # Verify file was written
        print("\n🔍 ตรวจสอบไฟล์ที่ /tmp...")
        exit_status, output, error = run_command(client, "wc -c /tmp/ipconfig_ui_new.html && head -5 /tmp/ipconfig_ui_new.html")
        print(output)
        
        # Check for footer in temp file
        exit_status, output, error = run_command(client, "grep -c 'footer' /tmp/ipconfig_ui_new.html")
        print(f"\nจำนวน 'footer' ในไฟล์: {output.strip()}")
        
        # Move file with sudo
        print("\n🔄 ย้ายไฟล์ด้วย sudo...")
        exit_status, output, error = run_command(client, "sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html", timeout=10)
        if exit_status == 0:
            print("✅ ย้ายไฟล์สำเร็จ")
        else:
            print(f"⚠️  Error: {error}")
            print("ลองใช้ echo แทน...")
            # Alternative: use Python on server
            python_script = f"""
import sys
content = '''{ui_content.replace("'", "\\'")}'''
with open('/opt/devops-server/public/ipconfig/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
"""
            # Write Python script
            sftp = client.open_sftp()
            with sftp.file("/tmp/update_ui.py", "w") as f:
                f.write(python_script)
            sftp.close()
            
            run_command(client, "sudo python3 /tmp/update_ui.py && rm /tmp/update_ui.py")
        
        # Set permissions
        print("\n🔐 ตั้งค่าสิทธิ์...")
        run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        
        # Verify final file
        print("\n✅ ตรวจสอบไฟล์สุดท้าย...")
        exit_status, output, error = run_command(client, "head -30 /opt/devops-server/public/ipconfig/index.html | tail -10")
        print("10 บรรทัดสุดท้ายของ 30 บรรทัดแรก:")
        print(output)
        
        # Check for footer
        exit_status, output, error = run_command(client, "tail -20 /opt/devops-server/public/ipconfig/index.html | grep -A 5 'footer'")
        print("\nFooter section:")
        print(output if output else "ไม่พบ footer")
        
        # Check for "ผู้เข้าแข่งขัน"
        exit_status, output, error = run_command(client, "grep 'ผู้เข้าแข่งขัน' /opt/devops-server/public/ipconfig/index.html | head -2")
        print("\n'ผู้เข้าแข่งขัน' ในไฟล์:")
        print(output if output else "ไม่พบ")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print("💡 ลอง hard refresh (Ctrl+F5) หรือ clear browser cache")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

