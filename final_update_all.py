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
        
        # Read UI file
        print("\n📖 อ่านไฟล์ UI...")
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        # Upload to /tmp
        print("\n📤 อัปโหลดไฟล์ UI...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_latest.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        print("✅ อัปโหลดสำเร็จ")
        
        # Create update script that uses Python
        print("\n📝 สร้าง update script...")
        update_script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import shutil
import os

# Read new file
with open('/tmp/ipconfig_ui_latest.html', 'r', encoding='utf-8') as f:
    new_content = f.read()

# Backup old file
if os.path.exists('/opt/devops-server/public/ipconfig/index.html'):
    shutil.copy('/opt/devops-server/public/ipconfig/index.html', 
                '/opt/devops-server/public/ipconfig/index.html.backup.$(date +%Y%m%d_%H%M%S)')

# Write new file
with open('/opt/devops-server/public/ipconfig/index.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

# Set permissions
os.chmod('/opt/devops-server/public/ipconfig/index.html', 0o644)

# Verify
print(f"✅ File updated")
print(f"Size: {{len(new_content)}} bytes")
print(f"Has 'ผู้เข้าแข่งขัน': {{'ผู้เข้าแข่งขัน' in new_content}}")
print(f"Has 'footer': {{'footer' in new_content}}")
print(f"Has 'เด็ก': {{'เด็ก' in new_content}}")
'''
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ui_final.py", "w") as f:
            f.write(update_script)
        sftp.close()
        
        run_command(client, "chmod +x /tmp/update_ui_final.py")
        
        print("\n" + "="*60)
        print("✅ ไฟล์พร้อมอัปเดต!")
        print("="*60)
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   sudo python3 /tmp/update_ui_final.py")
        print("")
        print("   หรือรันคำสั่งนี้:")
        print("   sudo cp /tmp/ipconfig_ui_latest.html /opt/devops-server/public/ipconfig/index.html")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        print("")
        print("🌐 หลังจากนั้น hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        
        # Check current status
        print("\n🔍 ตรวจสอบสถานะปัจจุบัน...")
        exit_status, output, error = run_command(client, "grep -c 'ผู้เข้าแข่งขัน' /opt/devops-server/public/ipconfig/index.html 2>/dev/null || echo '0'")
        print(f"จำนวน 'ผู้เข้าแข่งขัน' ในไฟล์ปัจจุบัน: {output.strip()}")
        
        exit_status, output, error = run_command(client, "grep -c 'เด็ก' /opt/devops-server/public/ipconfig/index.html 2>/dev/null || echo '0'")
        print(f"จำนวน 'เด็ก' ในไฟล์ปัจจุบัน: {output.strip()}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

