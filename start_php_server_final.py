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
        print("เริ่ม PHP Built-in Server")
        print("="*60)
        
        # Stop any existing PHP server
        print("\n🛑 หยุด PHP server เดิม...")
        run_command(client, "pkill -f 'php -S.*8081' || kill $(cat /tmp/php-server.pid 2>/dev/null) 2>/dev/null || true")
        time.sleep(1)
        
        # Start PHP server using systemd service
        print("\n🚀 เริ่ม PHP server ผ่าน systemd...")
        exit_status, output, error = run_command(client, "sudo systemctl restart php-registry.service")
        time.sleep(2)
        
        # Check status
        exit_status, output, error = run_command(client, "sudo systemctl status php-registry.service --no-pager | head -15")
        print(output)
        
        # Check if port is listening
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" in output:
            print("\n✅ PHP server กำลังทำงานบน port 8081")
        else:
            print("\n⚠️  PHP server ยังไม่ทำงาน กำลังเริ่มแบบ manual...")
            # Start manually
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php-server.log 2>&1 &")
            time.sleep(2)
            exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081")
            if ":8081" in output:
                print("✅ PHP server เริ่มทำงานแล้ว")
            else:
                print("❌ ไม่สามารถเริ่ม PHP server ได้")
                print("📋 ตรวจสอบ log:")
                exit_status, output, error = run_command(client, "cat /tmp/php-server.log 2>/dev/null || echo 'No log'")
                print(output)
        
        # Test PHP file
        print("\n🧪 ทดสอบ PHP file...")
        exit_status, output, error = run_command(client, "curl -s http://localhost:8081/api/containers-status.php | head -5")
        if exit_status == 0 and output:
            print("✅ PHP server ตอบสนองแล้ว")
        else:
            print(f"⚠️  PHP server อาจจะมีปัญหา: {error}")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่:")
        print(f"   - UI: http://{HOSTNAME}/ipconfig/")
        print(f"   - API: http://{HOSTNAME}/api/containers-status.php")
        print(f"   - PHP Direct: http://{HOSTNAME}:8081/api/containers-status.php")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

