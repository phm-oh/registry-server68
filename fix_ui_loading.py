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

def run_command(client, command, timeout=8):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบไฟล์ที่ UI ต้องการ...")
        
        # Check /ip.txt
        print("\n📄 ตรวจสอบ /ip.txt...")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ip.txt 2>&1")
        print(f"Content: {output}")
        if exit_status != 0 or not output.strip():
            print("⚠️  ไฟล์ ip.txt ไม่มีหรือว่าง")
            # Create it
            exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
            ip1 = output.strip()
            exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
            ip2 = output.strip()
            print(f"Creating ip.txt with: {ip1} and {ip2}")
            run_command(client, f"echo -e '{ip1}\\n{ip2}' | sudo tee /opt/devops-server/public/ip.txt")
        
        # Check /ipconfig/nat.txt
        print("\n📄 ตรวจสอบ /ipconfig/nat.txt...")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt 2>&1")
        print(f"Content: {output}")
        if exit_status != 0 or not output.strip():
            print("⚠️  ไฟล์ nat.txt ไม่มี")
            run_command(client, "echo '0' | sudo tee /opt/devops-server/public/ipconfig/nat.txt")
        
        # Check permissions
        print("\n🔐 ตรวจสอบสิทธิ์...")
        exit_status, output = run_command(client, "ls -la /opt/devops-server/public/ip.txt /opt/devops-server/public/ipconfig/nat.txt 2>&1")
        print(output)
        
        # Test access through nginx
        print("\n🧪 ทดสอบการเข้าถึงผ่าน nginx...")
        exit_status, output = run_command(client, "curl -s http://localhost/ip.txt 2>&1 | head -3")
        print(f"/ip.txt: {output}")
        
        exit_status, output = run_command(client, "curl -s http://localhost/ipconfig/nat.txt 2>&1 | head -3")
        print(f"/ipconfig/nat.txt: {output}")
        
        # Ensure PHP server is running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output = run_command(client, "lsof -i :8081 || ss -tlnp | grep :8081")
        if ":8081" not in output:
            print("🚀 เริ่ม PHP server...")
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            import time
            time.sleep(2)
        
        print("\n✅ เสร็จ!")
        print("🌐 ทดสอบที่: http://172.16.48.29/ipconfig/")
        print("💡 Hard refresh (Ctrl+F5) เพื่อดูการเปลี่ยนแปลง")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

