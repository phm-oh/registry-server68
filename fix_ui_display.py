#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.28"  # IP ใหม่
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
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        print("✅ เชื่อมต่อสำเร็จ!")
        
        # Get current IPs
        print("\n🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip1 = output.strip()
        print(f"ens18: {ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip2 = output.strip()
        print(f"ens19: {ip2}")
        
        # Update ip.txt
        print("\n📝 อัปเดต ip.txt...")
        ip_content = f"{ip1}\n{ip2}\n"
        sftp = client.open_sftp()
        with sftp.file("/tmp/ip.txt.new", "w") as f:
            f.write(ip_content)
        sftp.close()
        
        run_command(client, "sudo cp /tmp/ip.txt.new /opt/devops-server/public/ip.txt")
        run_command(client, "sudo chmod 644 /opt/devops-server/public/ip.txt")
        
        # Check nat.txt
        print("\n🔍 ตรวจสอบ nat.txt...")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt 2>&1")
        if "No such file" in output or not output.strip():
            print("⚠️  nat.txt ไม่มีหรือว่าง")
            run_command(client, "echo '0' | sudo tee /opt/devops-server/public/ipconfig/nat.txt")
        else:
            print(f"NAT status: {output.strip()}")
        
        # Test access
        print("\n🧪 ทดสอบการเข้าถึงไฟล์...")
        exit_status, output = run_command(client, "curl -s http://localhost/ip.txt")
        print(f"/ip.txt: {output}")
        
        exit_status, output = run_command(client, "curl -s http://localhost/ipconfig/nat.txt")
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
        print("🌐 ทดสอบที่: http://172.16.48.28/ipconfig/")
        print("💡 Hard refresh (Ctrl+F5) เพื่อดูการเปลี่ยนแปลง")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        print(f"\n💡 ลองใช้ IP อื่น: ssh dev@172.16.48.28")

if __name__ == "__main__":
    main()

