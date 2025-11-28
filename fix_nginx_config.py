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
        print("แก้ไข Nginx Config")
        print("="*60)
        
        # Check allow-all.conf
        print("\n🔍 ตรวจสอบ allow-all.conf...")
        exit_status, output, error = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/allow-all.conf 2>&1")
        print(f"Content:\n{output}")
        
        # Remove or fix allow-all.conf
        print("\n🗑️  ลบหรือแก้ไข allow-all.conf...")
        run_command(client, "docker exec nginx rm /etc/nginx/conf.d/allow-all.conf 2>&1 || echo 'File not in container'")
        
        # Check if it's in the mounted volume
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/ | grep allow")
        if "allow" in output.lower():
            print("⚠️  พบไฟล์ allow ใน host")
        
        # Get gateway IP
        exit_status, output, error = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>/dev/null || echo '172.20.0.1'")
        gateway_ip = output.strip() or "172.20.0.1"
        print(f"\nGateway IP: {gateway_ip}")
        
        # Read and update nginx config
        print("\n📝 อัปเดต nginx config...")
        with open("nginx.conf", "r", encoding="utf-8") as f:
            nginx_config = f.read()
        
        nginx_config = nginx_config.replace("172.20.0.1", gateway_ip)
        
        # Upload new config
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.fixed", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        # Backup and replace
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        run_command(client, "sudo mv /tmp/nginx.conf.fixed /opt/devops-server/nginx.conf")
        run_command(client, "sudo chmod 644 /opt/devops-server/nginx.conf")
        
        # Test nginx config
        print("\n🧪 ทดสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx nginx -t")
        if exit_status == 0:
            print("✅ Nginx config ถูกต้อง")
            # Reload
            run_command(client, "docker exec nginx nginx -s reload")
            print("✅ Reload nginx สำเร็จ")
        else:
            print(f"❌ ยังมีปัญหา: {error}")
            # Try to see what files are in conf.d
            exit_status, output, error = run_command(client, "docker exec nginx ls -la /etc/nginx/conf.d/")
            print(f"\nFiles in conf.d:\n{output}")
            
            # Try to remove problematic files
            run_command(client, "docker exec nginx sh -c 'rm -f /etc/nginx/conf.d/allow-all.conf 2>/dev/null; nginx -t'")
        
        # Verify PHP server is running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" in output:
            print("✅ PHP server กำลังทำงาน")
        else:
            print("⚠️  PHP server ไม่ทำงาน กำลังเริ่มใหม่...")
            run_command(client, "cd /opt/devops-server && nohup ./start_php_server.sh > /tmp/php-server-start2.log 2>&1 &")
            time.sleep(2)
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print(f"📊 API: http://{HOSTNAME}/api/containers-status.php")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import time
    main()

