#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup PHP built-in server and update nginx config to proxy to it
"""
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
        print("ตั้งค่า PHP Built-in Server และ Nginx Proxy")
        print("="*60)
        
        # Upload start script
        print("\n📜 อัปโหลด PHP server script...")
        with open("start_php_server.sh", "r", encoding="utf-8") as f:
            script_content = f.read()
        
        with sftp.file("/opt/devops-server/start_php_server.sh", "w") as f:
            f.write(script_content)
        sftp.close()
        
        run_command(client, "chmod +x /opt/devops-server/start_php_server.sh")
        
        # Check if PHP server is already running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" in output:
            print("⚠️  PHP server กำลังทำงานอยู่แล้ว")
            print("🛑 หยุด server เดิม...")
            run_command(client, "pkill -f 'php -S.*8081' || kill $(cat /tmp/php-server.pid 2>/dev/null) 2>/dev/null || true")
            time.sleep(1)
        
        # Start PHP server
        print("\n🚀 เริ่ม PHP built-in server...")
        exit_status, output, error = run_command(client, "cd /opt/devops-server && nohup ./start_php_server.sh > /tmp/php-server-start.log 2>&1 &")
        time.sleep(2)
        
        # Check if it's running
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" in output:
            print("✅ PHP server เริ่มทำงานแล้วบน port 8081")
        else:
            print("⚠️  PHP server อาจจะยังไม่เริ่มทำงาน")
            print("📋 ตรวจสอบ log:")
            exit_status, output, error = run_command(client, "cat /tmp/php-server-start.log 2>/dev/null || echo 'No log file'")
            print(output)
        
        # Get gateway IP for nginx config
        print("\n🔍 ตรวจสอบ Docker network gateway...")
        exit_status, output, error = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>/dev/null || echo '172.20.0.1'")
        gateway_ip = output.strip() or "172.20.0.1"
        print(f"Gateway IP: {gateway_ip}")
        
        # Update nginx config with correct gateway IP
        print("\n📝 อัปเดต nginx config...")
        with open("nginx.conf", "r", encoding="utf-8") as f:
            nginx_config = f.read()
        
        # Replace gateway IP if needed
        nginx_config = nginx_config.replace("172.20.0.1", gateway_ip)
        
        # Upload new nginx config (reopen sftp if needed)
        try:
            sftp = client.open_sftp()
        except:
            pass
        with sftp.file("/tmp/nginx.conf.new", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        # Backup and replace
        print("💾 Backup nginx config...")
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S) 2>/dev/null || true")
        
        print("📦 อัปเดต nginx config...")
        run_command(client, "sudo mv /tmp/nginx.conf.new /opt/devops-server/nginx.conf")
        run_command(client, "sudo chmod 644 /opt/devops-server/nginx.conf")
        
        # Test nginx config
        print("\n🧪 ทดสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx nginx -t")
        if exit_status == 0:
            print("✅ Nginx config ถูกต้อง")
            # Reload nginx
            print("🔄 Reload nginx...")
            run_command(client, "docker exec nginx nginx -s reload")
            print("✅ Reload nginx สำเร็จ")
        else:
            print(f"❌ Nginx config มีปัญหา:")
            print(error)
            print("\n💡 Restore backup ด้วย:")
            print("   sudo cp /opt/devops-server/nginx.conf.backup.* /opt/devops-server/nginx.conf")
            print("   docker exec nginx nginx -s reload")
        
        # Create systemd service for PHP server (optional)
        print("\n📋 สร้าง systemd service สำหรับ PHP server...")
        service_content = f"""[Unit]
Description=PHP Built-in Server for Registry
After=network.target

[Service]
Type=simple
User=dev
WorkingDirectory=/opt/devops-server/public
ExecStart=/usr/bin/php -S 0.0.0.0:8081 -t /opt/devops-server/public
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/php-registry.service", "w") as f:
            f.write(service_content)
        sftp.close()
        
        run_command(client, "sudo mv /tmp/php-registry.service /etc/systemd/system/php-registry.service")
        run_command(client, "sudo systemctl daemon-reload")
        run_command(client, "sudo systemctl enable php-registry.service")
        run_command(client, "sudo systemctl restart php-registry.service")
        
        # Check service status
        exit_status, output, error = run_command(client, "sudo systemctl status php-registry.service --no-pager | head -10")
        if "active" in output.lower():
            print("✅ PHP server service ทำงานแล้ว")
        else:
            print("⚠️  PHP server service อาจจะมีปัญหา")
        
        print("\n" + "="*60)
        print("✅ ตั้งค่าเสร็จสิ้น!")
        print("="*60)
        print(f"\n📝 สรุป:")
        print(f"   - PHP server: http://{HOSTNAME}:8081")
        print(f"   - Nginx proxy: http://{HOSTNAME}/")
        print(f"   - UI: http://{HOSTNAME}/ipconfig/")
        print(f"\n🔧 คำสั่งที่มีประโยชน์:")
        print(f"   - ดู PHP server log: tail -f /tmp/php-server.log")
        print(f"   - ดู PHP service status: sudo systemctl status php-registry")
        print(f"   - Restart PHP server: sudo systemctl restart php-registry")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

