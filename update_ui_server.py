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
        
        # Create Python script to write file
        python_script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
content = """{ui_content.replace('"""', '\\"\\"\\"')}"""

with open('/opt/devops-server/public/ipconfig/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("File written successfully")
print(f"File size: {{len(content)}} bytes")
print(f"Has footer: {{'footer' in content}}")
print(f"Has 'ผู้เข้าแข่งขัน': {{'ผู้เข้าแข่งขัน' in content}}")
'''
        
        # Upload Python script
        print("\n📤 อัปโหลด Python script...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ui.py", "w") as f:
            f.write(python_script)
        sftp.close()
        
        # Make executable and run with sudo
        print("\n🚀 รัน Python script ด้วย sudo...")
        stdin, stdout, stderr = client.exec_command("chmod +x /tmp/update_ui.py && sudo python3 /tmp/update_ui.py", timeout=30)
        import time
        time.sleep(2)
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        
        print("Output:")
        print(output)
        if error:
            print("Error:")
            print(error)
        
        # Set permissions
        print("\n🔐 ตั้งค่าสิทธิ์...")
        stdin, stdout, stderr = client.exec_command("sudo chmod 644 /opt/devops-server/public/ipconfig/index.html", timeout=5)
        time.sleep(1)
        
        # Verify file
        print("\n✅ ตรวจสอบไฟล์...")
        stdin, stdout, stderr = client.exec_command("tail -30 /opt/devops-server/public/ipconfig/index.html | head -20", timeout=5)
        time.sleep(1)
        output = stdout.read().decode('utf-8', errors='replace')
        print("ส่วนท้ายของไฟล์:")
        print(output)
        
        # Check for footer
        stdin, stdout, stderr = client.exec_command("grep -A 3 'footer' /opt/devops-server/public/ipconfig/index.html | tail -5", timeout=5)
        time.sleep(1)
        output = stdout.read().decode('utf-8', errors='replace')
        print("\nFooter section:")
        print(output if output.strip() else "ไม่พบ footer")
        
        # Cleanup
        stdin, stdout, stderr = client.exec_command("rm -f /tmp/update_ui.py", timeout=3)
        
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

