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

def run_command(client, command, timeout=15):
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
        
        # Ensure PHP server is running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" not in output:
            print("🚀 เริ่ม PHP server...")
            run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true")
            time.sleep(1)
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            time.sleep(3)
            exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081")
            if ":8081" in output:
                print("✅ PHP server เริ่มทำงานแล้ว")
            else:
                print("❌ ไม่สามารถเริ่ม PHP server ได้")
                print("📋 ตรวจสอบ log:")
                exit_status, output, error = run_command(client, "tail -10 /tmp/php.log 2>/dev/null || echo 'No log'")
                print(output)
        else:
            print("✅ PHP server ทำงานอยู่")
        
        # Test PHP directly
        print("\n🧪 ทดสอบ PHP โดยตรง (port 8081)...")
        exit_status, output, error = run_command(client, "curl -s -X POST http://localhost:8081/ipconfig/nat.php -d 'nat=1' 2>&1")
        print(f"Response: {output[:200]}")
        
        # Test through nginx
        print("\n🧪 ทดสอบ PHP ผ่าน nginx (port 80)...")
        exit_status, output, error = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -d 'nat=1' 2>&1")
        print(f"Response: {output[:200]}")
        
        if "OK" in output or "success" in output.lower():
            print("✅ POST ทำงานได้!")
        else:
            print("⚠️  POST อาจจะมีปัญหา")
            print(f"Full response: {output}")
        
        # Test set.php with JSON
        print("\n🧪 ทดสอบ set.php กับ JSON...")
        test_json = """curl -s -X POST http://localhost/ipconfig/set.php \\
  -H "Content-Type: application/json" \\
  -d '{"ip1":"172.16.48.29/22","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.1/24","reboot":false}' \\
  2>&1"""
        
        exit_status, output, error = run_command(client, test_json)
        print(f"Response: {output[:200]}")
        
        # Check nginx error log
        print("\n🔍 ตรวจสอบ nginx error log...")
        exit_status, output, error = run_command(client, "docker exec nginx tail -20 /var/log/nginx/error.log 2>&1 | grep -i '405\\|post\\|method' | tail -5")
        if output.strip():
            print(f"Nginx errors: {output}")
        
        # Check nginx config
        print("\n🔍 ตรวจสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf | grep -A 10 'ipconfig.*php' | head -15")
        print("Nginx config for ipconfig PHP:")
        print(output)
        
        print("\n" + "="*60)
        print("✅ การทดสอบเสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print("💡 ถ้ายังไม่ได้ผล ลอง:")
        print("   1. Hard refresh (Ctrl+F5)")
        print("   2. เปิดใน Incognito mode")
        print("   3. ตรวจสอบ browser console (F12) สำหรับ errors")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

