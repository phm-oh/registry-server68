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
        
        # Check current file
        print("\n🔍 ตรวจสอบไฟล์ปัจจุบันบน server...")
        exit_status, output, error = run_command(client, "grep -c 'ผู้เข้าแข่งขัน' /opt/devops-server/public/ipconfig/index.html")
        count_new = output.strip()
        
        exit_status, output, error = run_command(client, "grep -c 'เด็ก' /opt/devops-server/public/ipconfig/index.html")
        count_old = output.strip()
        
        print(f"จำนวน 'ผู้เข้าแข่งขัน' ในไฟล์ปัจจุบัน: {count_new}")
        print(f"จำนวน 'เด็ก' ในไฟล์ปัจจุบัน: {count_old}")
        
        if count_new == "0" or count_old != "0":
            print("\n⚠️  ไฟล์ยังไม่ถูกอัปเดต! กำลังอัปเดต...")
            
            # Read new file
            with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
                ui_content = f.read()
            
            # Upload to /tmp
            sftp = client.open_sftp()
            with sftp.file("/tmp/ipconfig_ui_final.html", "w") as f:
                f.write(ui_content)
            sftp.close()
            
            # Try to update using Python on server
            print("\n📝 สร้าง Python script เพื่ออัปเดต...")
            python_script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import shutil

# Copy from /tmp
shutil.copy('/tmp/ipconfig_ui_final.html', '/opt/devops-server/public/ipconfig/index.html')

# Verify
with open('/opt/devops-server/public/ipconfig/index.html', 'r', encoding='utf-8') as f:
    content = f.read()
    print(f"File size: {{len(content)}} bytes")
    print(f"Has 'ผู้เข้าแข่งขัน': {{'ผู้เข้าแข่งขัน' in content}}")
    print(f"Has 'footer': {{'footer' in content}}")
    print(f"Has 'เด็ก': {{'เด็ก' in content}}")
'''
            
            sftp = client.open_sftp()
            with sftp.file("/tmp/update_final.py", "w") as f:
                f.write(python_script)
            sftp.close()
            
            # Run with sudo
            print("\n🚀 รัน Python script ด้วย sudo...")
            stdin, stdout, stderr = client.exec_command("sudo python3 /tmp/update_final.py", timeout=15)
            time.sleep(2)
            exit_status = stdout.channel.recv_exit_status()
            output = stdout.read().decode('utf-8', errors='replace')
            error = stderr.read().decode('utf-8', errors='replace')
            
            print("Output:")
            print(output)
            if error and "password" not in error.lower():
                print("Error:")
                print(error)
            
            if exit_status != 0 and "password" in error.lower():
                print("\n⚠️  ต้องการ sudo password")
                print("กรุณารันคำสั่งนี้บน server:")
                print("sudo python3 /tmp/update_final.py")
            else:
                # Set permissions
                run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
                
                # Verify again
                print("\n✅ ตรวจสอบอีกครั้ง...")
                exit_status, output, error = run_command(client, "grep -c 'ผู้เข้าแข่งขัน' /opt/devops-server/public/ipconfig/index.html")
                print(f"จำนวน 'ผู้เข้าแข่งขัน': {output.strip()}")
                
                exit_status, output, error = run_command(client, "tail -15 /opt/devops-server/public/ipconfig/index.html")
                print("\nส่วนท้ายของไฟล์:")
                print(output)
        else:
            print("\n✅ ไฟล์ถูกอัปเดตแล้ว!")
            print("อาจจะเป็นปัญหา cache ที่เบราว์เซอร์")
        
        # Restart PHP server to clear any cache
        print("\n🔄 Restart PHP server...")
        run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true")
        time.sleep(1)
        run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
        time.sleep(2)
        
        # Reload nginx
        print("\n🔄 Reload nginx...")
        run_command(client, "docker exec nginx nginx -s reload 2>&1")
        
        # Add cache-busting to nginx
        print("\n📝 เพิ่ม cache headers...")
        exit_status, output, error = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf | grep -i 'cache' | head -3")
        if "no-cache" not in output.lower():
            print("⚠️  อาจจะต้องเพิ่ม no-cache headers")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print("\n💡 ลองทำตามนี้:")
        print("   1. เปิด Developer Tools (F12)")
        print("   2. ไปที่ Network tab")
        print("   3. เลือก 'Disable cache'")
        print("   4. Refresh หน้าเว็บ")
        print("   5. หรือลองเปิดใน Incognito/Private mode")
        print(f"\n🌐 URL: http://{HOSTNAME}/ipconfig/?v=" + str(int(time.time())))
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

