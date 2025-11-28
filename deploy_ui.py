#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to deploy UI files to server
This will upload files and provide instructions for final deployment
"""
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def upload_file(sftp, local_path, remote_path):
    try:
        sftp.put(local_path, remote_path)
        print(f"✅ {local_path} -> {remote_path}")
        return True
    except Exception as e:
        print(f"❌ {local_path}: {e}")
        return False

def run_command(client, command):
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    return exit_status, output, error

def main():
    try:
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        sftp = client.open_sftp()
        
        print("\n" + "="*60)
        print("📤 อัปโหลดไฟล์...")
        print("="*60)
        
        # Create directories
        run_command(client, "mkdir -p /opt/devops-server/public/api")
        
        # Upload UI to public root (user can write here)
        print("\n📄 หน้า UI:")
        upload_file(sftp, "ipconfig_ui.html", "/opt/devops-server/public/ipconfig_new.html")
        
        # Upload API files
        print("\n🔧 API Files:")
        upload_file(sftp, "api/nginx-config.php", "/opt/devops-server/public/api/nginx-config.php")
        upload_file(sftp, "api/nginx-reload.php", "/opt/devops-server/public/api/nginx-reload.php")
        upload_file(sftp, "api/containers-status.php", "/opt/devops-server/public/api/containers-status.php")
        upload_file(sftp, "api/update-ui.php", "/opt/devops-server/public/api/update-ui.php")
        
        # Upload deploy script
        print("\n📜 Deploy Script:")
        upload_file(sftp, "deploy_with_sudo.sh", "/opt/devops-server/deploy_with_sudo.sh")
        run_command(client, "chmod +x /opt/devops-server/deploy_with_sudo.sh")
        
        # Set API permissions (user can do this)
        print("\n🔐 ตั้งค่าสิทธิ์ API files...")
        run_command(client, "chmod 755 /opt/devops-server/public/api/*.php")
        run_command(client, "chown -R dev:dev /opt/devops-server/public/api 2>/dev/null || true")
        
        print("\n" + "="*60)
        print("✅ อัปโหลดเสร็จสิ้น!")
        print("="*60)
        print("\n📋 ขั้นตอนต่อไป:")
        print("   1. SSH เข้าไปที่ server: ssh dev@172.16.48.29")
        print("   2. รันคำสั่ง: sudo /opt/devops-server/deploy_with_sudo.sh")
        print("   3. หรือรันคำสั่งนี้:")
        print("      sudo mv /opt/devops-server/public/ipconfig_new.html \\")
        print("              /opt/devops-server/public/ipconfig/index.html")
        print("      sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        print("\n🌐 หลังจากนั้นเข้าถึงได้ที่: http://172.16.48.29/ipconfig/")
        
        sftp.close()
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

