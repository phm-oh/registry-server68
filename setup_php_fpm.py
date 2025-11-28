#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup PHP-FPM and configure nginx to use it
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
        
        print("\n" + "="*60)
        print("ตั้งค่า PHP-FPM และ Nginx")
        print("="*60)
        
        # Check if PHP-FPM is installed
        print("\n📋 ตรวจสอบ PHP-FPM...")
        exit_status, output, error = run_command(client, "which php-fpm8.3 || which php-fpm || which php8.3-fpm")
        php_fpm_path = output.strip()
        
        if exit_status != 0 or not php_fpm_path:
            print("⚠️  PHP-FPM ไม่พบ กำลังติดตั้ง...")
            exit_status, output, error = run_command(client, "sudo apt-get update && sudo apt-get install -y php-fpm")
            if exit_status != 0:
                print(f"❌ ไม่สามารถติดตั้ง PHP-FPM: {error}")
                print("\n💡 วิธีแก้: ใช้ PHP built-in server แทน")
                return
        
        # Check PHP-FPM config
        print("\n📋 ตรวจสอบ PHP-FPM config...")
        exit_status, output, error = run_command(client, "cat /etc/php/*/fpm/pool.d/www.conf | grep 'listen =' | head -1")
        if exit_status == 0:
            print(f"PHP-FPM listen: {output.strip()}")
        else:
            # Try to find PHP-FPM socket or port
            exit_status, output, error = run_command(client, "grep -r 'listen' /etc/php/*/fpm/pool.d/www.conf 2>/dev/null | head -1")
            print(f"PHP-FPM config: {output.strip() if exit_status == 0 else 'ไม่พบ'}")
        
        # Start PHP-FPM if not running
        print("\n📋 ตรวจสอบสถานะ PHP-FPM...")
        exit_status, output, error = run_command(client, "systemctl status php*-fpm 2>&1 | grep -i active")
        if "active" not in output.lower():
            print("🚀 กำลังเริ่ม PHP-FPM...")
            run_command(client, "sudo systemctl start php*-fpm")
            run_command(client, "sudo systemctl enable php*-fpm")
        
        # Configure PHP-FPM to listen on TCP port 9000 (accessible from container)
        print("\n📋 ตั้งค่า PHP-FPM ให้ listen บน TCP port 9000...")
        
        # Find PHP version
        exit_status, output, error = run_command(client, "php -v | head -1 | grep -oP 'PHP \\K[0-9]+\\.[0-9]+'")
        php_version = output.strip() or "8.3"
        print(f"PHP version: {php_version}")
        
        # Backup and update PHP-FPM config
        php_fpm_conf = f"/etc/php/{php_version}/fpm/pool.d/www.conf"
        exit_status, output, error = run_command(client, f"test -f {php_fpm_conf} && echo 'exists' || echo 'not found'")
        
        if "exists" in output:
            # Backup
            run_command(client, f"sudo cp {php_fpm_conf} {php_fpm_conf}.backup")
            
            # Change listen from socket to TCP
            run_command(client, f"sudo sed -i 's/listen = .*/listen = 0.0.0.0:9000/' {php_fpm_conf}")
            
            # Restart PHP-FPM
            print("🔄 Restart PHP-FPM...")
            run_command(client, "sudo systemctl restart php*-fpm")
            
            # Check if it's listening
            exit_status, output, error = run_command(client, "sudo netstat -tlnp | grep :9000 || sudo ss -tlnp | grep :9000")
            if ":9000" in output:
                print("✅ PHP-FPM กำลัง listen บน port 9000")
            else:
                print("⚠️  PHP-FPM อาจจะยังไม่ listen บน port 9000")
        else:
            print(f"⚠️  ไม่พบ config file: {php_fpm_conf}")
        
        # Update nginx config
        print("\n📋 อัปเดต nginx config...")
        sftp = client.open_sftp()
        
        # Read current nginx config
        with open("nginx.conf", "r", encoding="utf-8") as f:
            new_nginx_config = f.read()
        
        # Upload new config
        with sftp.file("/tmp/nginx.conf.new", "w") as f:
            f.write(new_nginx_config)
        sftp.close()
        
        # Backup and replace
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        run_command(client, "sudo mv /tmp/nginx.conf.new /opt/devops-server/nginx.conf")
        
        # Test nginx config
        print("\n🧪 ทดสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx nginx -t")
        if exit_status == 0:
            print("✅ Nginx config ถูกต้อง")
            # Reload nginx
            run_command(client, "docker exec nginx nginx -s reload")
            print("✅ Reload nginx สำเร็จ")
        else:
            print(f"❌ Nginx config มีปัญหา: {error}")
            print("💡 Restore backup ด้วย: sudo cp /opt/devops-server/nginx.conf.backup.* /opt/devops-server/nginx.conf")
        
        print("\n" + "="*60)
        print("✅ ตั้งค่าเสร็จสิ้น!")
        print("="*60)
        print("\n📝 หมายเหตุ:")
        print("   - PHP-FPM ควรจะ listen บน 0.0.0.0:9000")
        print("   - Nginx container จะเชื่อมต่อผ่าน host.docker.internal:9000")
        print("   - ถ้าไม่ได้ผล ลองใช้ IP ของ host แทน")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

