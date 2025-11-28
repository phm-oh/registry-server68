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
        
        print("=" * 60)
        print("🔍 ตรวจสอบ Registry Services และ Network Access")
        print("=" * 60)
        
        # 1. Check Docker containers
        print("\n1️⃣  Docker Containers Status:")
        exit_status, output = run_command(client, "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'")
        print(output)
        
        # 2. Check Docker Registry
        print("\n2️⃣  Docker Registry (Port 5000):")
        exit_status, output = run_command(client, "docker logs registry --tail 10 2>&1 | tail -5")
        print(output)
        
        exit_status, output = run_command(client, "ss -tlnp | grep :5000 || lsof -i :5000")
        print(f"Port 5000 listener: {output}")
        
        # 3. Check Registry UI (Port 8080)
        print("\n3️⃣  Registry UI (Port 8080):")
        exit_status, output = run_command(client, "ss -tlnp | grep :8080 || lsof -i :8080")
        print(f"Port 8080 listener: {output}")
        
        # 4. Check Verdaccio (NPM Registry)
        print("\n4️⃣  Verdaccio NPM Registry (Port 4873):")
        exit_status, output = run_command(client, "ss -tlnp | grep :4873 || lsof -i :4873")
        print(f"Port 4873 listener: {output}")
        
        # 5. Check Apt-Cacher-NG
        print("\n5️⃣  Apt-Cacher-NG (Port 3142):")
        exit_status, output = run_command(client, "ss -tlnp | grep :3142 || lsof -i :3142")
        print(f"Port 3142 listener: {output}")
        
        # 6. Check Nginx
        print("\n6️⃣  Nginx (Port 80):")
        exit_status, output = run_command(client, "ss -tlnp | grep :80 || lsof -i :80")
        print(f"Port 80 listener: {output}")
        
        # 7. Test access from both IPs
        print("\n7️⃣  ทดสอบการเข้าถึงจาก IP หลัก (172.16.48.28):")
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://172.16.48.28:5000/v2/ 2>&1")
        print(f"Docker Registry: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://172.16.48.28:8080/ 2>&1")
        print(f"Registry UI: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://172.16.48.28:4873/ 2>&1")
        print(f"Verdaccio: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://172.16.48.28:3142/ 2>&1")
        print(f"Apt-Cacher-NG: {output}")
        
        print("\n8️⃣  ทดสอบการเข้าถึงจาก IP วงผู้เข้าแข่งขัน (10.10.10.10):")
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://10.10.10.10:5000/v2/ 2>&1")
        print(f"Docker Registry: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://10.10.10.10:8080/ 2>&1")
        print(f"Registry UI: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://10.10.10.10:4873/ 2>&1")
        print(f"Verdaccio: {output}")
        
        exit_status, output = run_command(client, "curl -s -o /dev/null -w 'HTTP %{http_code}' http://10.10.10.10:3142/ 2>&1")
        print(f"Apt-Cacher-NG: {output}")
        
        # 9. Check docker-compose.yml ports mapping
        print("\n9️⃣  ตรวจสอบ Port Mapping ใน docker-compose.yml:")
        exit_status, output = run_command(client, "grep -A 5 'ports:' /opt/devops-server/docker-compose.yml | head -20")
        print(output)
        
        # 10. Check firewall/iptables
        print("\n🔟  ตรวจสอบ Firewall Rules:")
        exit_status, output = run_command(client, "sudo iptables -L -n -v | grep -E '(5000|8080|4873|3142|80)' | head -10")
        print(output if output.strip() else "ไม่มี firewall rules ที่เกี่ยวข้อง")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

