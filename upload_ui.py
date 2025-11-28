#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import os
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def upload_file(sftp, local_path, remote_path):
    """Upload file to remote server"""
    try:
        sftp.put(local_path, remote_path)
        print(f"✅ อัปโหลดสำเร็จ: {local_path} -> {remote_path}")
        return True
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาดในการอัปโหลด {local_path}: {e}")
        return False

def run_command(client, command):
    """Run command on remote server"""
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
        sftp = client.open_sftp()
        
        print("\n" + "="*60)
        print("เริ่มอัปโหลดไฟล์...")
        print("="*60)
        
        # Create api directory if not exists
        print("\n📁 สร้าง directory api...")
        run_command(client, "mkdir -p /opt/devops-server/public/api")
        
        # Upload new UI to temp location first
        print("\n📄 อัปโหลดหน้า UI ใหม่...")
        temp_file = "/tmp/ipconfig_ui_new.html"
        upload_file(sftp, "ipconfig_ui.html", temp_file)
        
        # Move with sudo
        print("📦 ย้ายไฟล์ไปยัง ipconfig directory...")
        exit_status, output, error = run_command(client, f"sudo mv {temp_file} /opt/devops-server/public/ipconfig/index.html")
        if exit_status == 0:
            print("✅ ย้ายไฟล์สำเร็จ")
        else:
            print(f"⚠️  ใช้วิธีอื่น: {error}")
            # Try alternative: upload to public first then move
            upload_file(sftp, "ipconfig_ui.html", "/opt/devops-server/public/ipconfig_new.html")
            run_command(client, "sudo mv /opt/devops-server/public/ipconfig_new.html /opt/devops-server/public/ipconfig/index.html")
        
        # Upload API files
        print("\n🔧 อัปโหลดไฟล์ API...")
        upload_file(sftp, "api/nginx-config.php", "/opt/devops-server/public/api/nginx-config.php")
        upload_file(sftp, "api/nginx-reload.php", "/opt/devops-server/public/api/nginx-reload.php")
        upload_file(sftp, "api/containers-status.php", "/opt/devops-server/public/api/containers-status.php")
        
        # Set permissions
        print("\n🔐 ตั้งค่าสิทธิ์ไฟล์...")
        run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        run_command(client, "sudo chmod 755 /opt/devops-server/public/api/*.php")
        run_command(client, "sudo chown -R dev:dev /opt/devops-server/public/ipconfig")
        run_command(client, "sudo chown -R dev:dev /opt/devops-server/public/api")
        
        # Check if PHP is available in nginx container or need to install on host
        print("\n🔍 ตรวจสอบ PHP...")
        exit_status, output, error = run_command(client, "which php")
        if exit_status == 0:
            print(f"✅ พบ PHP: {output.strip()}")
        else:
            print("⚠️  ไม่พบ PHP บน host, กำลังตรวจสอบใน nginx container...")
            exit_status, output, error = run_command(client, "docker exec nginx which php")
            if exit_status != 0:
                print("⚠️  หมายเหตุ: PHP อาจจะต้องติดตั้งบน host หรือใช้ PHP-FPM")
                print("   ไฟล์ PHP จะทำงานผ่าน PHP-FPM หรือ Apache ที่ติดตั้งบน host")
        
        print("\n" + "="*60)
        print("✅ อัปโหลดเสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 เข้าถึงหน้า UI ได้ที่: http://{HOSTNAME}/ipconfig/")
        print(f"📊 หรือ: http://{HOSTNAME}/ipconfig/index.html")
        
        sftp.close()
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

