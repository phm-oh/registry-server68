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

def run_command(client, command, timeout=5):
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
        
        # 1. Start PHP server
        print("\n🚀 เริ่ม PHP server...")
        run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true", timeout=2)
        time.sleep(1)
        run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &", timeout=2)
        time.sleep(2)
        
        # 2. Update nginx config
        print("\n📝 อัปเดต nginx config...")
        with open("nginx.conf", "r", encoding="utf-8") as f:
            nginx_config = f.read()
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.new", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        run_command(client, "sudo mv /tmp/nginx.conf.new /opt/devops-server/nginx.conf")
        
        # Test and reload nginx
        exit_status, output, error = run_command(client, "docker exec nginx nginx -t", timeout=5)
        if exit_status == 0:
            run_command(client, "docker exec nginx nginx -s reload", timeout=3)
            print("✅ Nginx reloaded")
        else:
            print(f"⚠️  Nginx config error: {error}")
        
        # 3. Upload new UI
        print("\n📄 อัปโหลด UI ใหม่...")
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_new.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        
        run_command(client, "sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html")
        run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        
        # 4. Check registry
        print("\n🔍 ตรวจสอบ Registry...")
        exit_status, output, error = run_command(client, "docker exec registry ls /var/lib/registry/docker/registry/v2/repositories/ 2>&1 | head -10", timeout=5)
        print(f"Registry images: {output[:200]}")
        
        # 5. Check apt-cacher-ng
        print("\n🔍 ตรวจสอบ Apt-Cacher-NG...")
        exit_status, output, error = run_command(client, "curl -s http://localhost:3142/acng-report.html 2>&1 | head -5", timeout=5)
        if "Apt-Cacher-NG" in output or exit_status == 0:
            print("✅ Apt-Cacher-NG ทำงานอยู่")
        else:
            print("⚠️  Apt-Cacher-NG อาจจะมีปัญหา")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

