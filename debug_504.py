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

def run_command(client, command, timeout=10):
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
        
        print("🔍 ตรวจสอบ PHP server...")
        exit_status, output = run_command(client, "ps aux | grep 'php -S' | grep -v grep")
        print(f"PHP process: {output[:100]}")
        
        exit_status, output = run_command(client, "lsof -i :8081 || ss -tlnp | grep :8081")
        print(f"Port 8081: {output[:100]}")
        
        # Test from host
        print("\n🧪 ทดสอบจาก host...")
        exit_status, output = run_command(client, "curl -s -X POST http://127.0.0.1:8081/ipconfig/nat.php -d 'nat=1' | head -3")
        print(f"127.0.0.1: {output}")
        
        exit_status, output = run_command(client, "curl -s -X POST http://172.16.48.29:8081/ipconfig/nat.php -d 'nat=1' | head -3")
        print(f"172.16.48.29: {output}")
        
        # Test from nginx container
        print("\n🧪 ทดสอบจาก nginx container...")
        exit_status, output = run_command(client, "docker exec nginx curl -s --connect-timeout 3 http://172.16.48.29:8081/ipconfig/nat.php -X POST -d 'nat=1' 2>&1 | head -5")
        print(f"Nginx -> 172.16.48.29:8081: {output}")
        
        # Check nginx network mode
        print("\n🔍 ตรวจสอบ nginx network...")
        exit_status, output = run_command(client, "docker inspect nginx --format '{{.HostConfig.NetworkMode}}'")
        print(f"Network mode: {output.strip()}")
        
        exit_status, output = run_command(client, "docker inspect nginx --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'")
        print(f"Nginx IP: {output.strip()}")
        
        # Check if PHP server is accessible from container network
        print("\n💡 ลองใช้ host network หรือ expose port...")
        
        # Check docker-compose
        exit_status, output = run_command(client, "grep -A 5 'nginx:' /opt/devops-server/docker-compose.yml | head -10")
        print(f"Docker compose nginx: {output}")
        
        # Solution: Use host network or add extra_hosts
        print("\n📝 แก้ไข: ใช้ host.docker.internal หรือเพิ่ม network_mode: host")
        print("หรือใช้วิธีอื่น: ให้ PHP server listen บน Docker network")
        
        # Try using container's host IP
        exit_status, output = run_command(client, "docker exec nginx getent hosts host.docker.internal 2>&1 || echo 'not found'")
        print(f"host.docker.internal: {output.strip()}")
        
        # Alternative: Use the bridge network gateway
        exit_status, output = run_command(client, "ip route | grep default | awk '{print $3}' | head -1")
        default_gw = output.strip()
        print(f"Default gateway: {default_gw}")
        
        # Best solution: Use host network mode for nginx or run PHP in container
        print("\n💡 วิธีแก้ที่ดีที่สุด:")
        print("   1. เปลี่ยน nginx ให้ใช้ network_mode: host")
        print("   2. หรือรัน PHP server ใน Docker container")
        print("   3. หรือใช้ host.docker.internal (ถ้า Docker รองรับ)")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

