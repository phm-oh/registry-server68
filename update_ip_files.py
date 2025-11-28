#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.28"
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
        
        # Get current IPs
        print("🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip1 = output.strip()
        print(f"ens18: {ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip2 = output.strip()
        print(f"ens19: {ip2}")
        
        # Update ip.txt with current IPs
        print("\n📝 อัปเดต ip.txt...")
        ip_content = f"{ip1}\n{ip2}\n"
        run_command(client, f"echo -e '{ip_content}' | sudo tee /opt/devops-server/public/ip.txt")
        
        # Verify
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ip.txt")
        print(f"ip.txt content: {output}")
        
        # Check nat.txt
        print("\n🔍 ตรวจสอบ nat.txt...")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"nat.txt: {output.strip()}")
        
        # Test access through nginx
        print("\n🧪 ทดสอบผ่าน nginx...")
        exit_status, output = run_command(client, "curl -s http://localhost/ip.txt")
        print(f"GET /ip.txt: {output}")
        
        exit_status, output = run_command(client, "curl -s http://localhost/ipconfig/nat.txt")
        print(f"GET /ipconfig/nat.txt: {output}")
        
        print("\n✅ เสร็จ!")
        print("🌐 Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        print("   URL: http://172.16.48.28/ipconfig/")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

