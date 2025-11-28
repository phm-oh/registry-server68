#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.32"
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
        print("🔧 แก้ไข Registry UI และ daemon.json update")
        print("=" * 60)
        
        # 1. ตรวจสอบ Registry UI error
        print("\n1️⃣  ตรวจสอบ Registry UI error:")
        exit_status, output = run_command(client, "docker logs registry-ui --tail 20 2>&1")
        print(output)
        
        # 2. ตรวจสอบ Registry config
        print("\n2️⃣  ตรวจสอบ Registry config:")
        exit_status, output = run_command(client, "cat /opt/devops-server/registry-config/config.yml 2>&1 | head -30")
        print(output)
        
        # 3. ตรวจสอบ docker-compose.yml สำหรับ registry-ui
        print("\n3️⃣  ตรวจสอบ docker-compose.yml:")
        exit_status, output = run_command(client, "grep -A 10 'registry-ui:' /opt/devops-server/docker-compose.yml")
        print(output)
        
        # 4. ทดสอบ Registry API
        print("\n4️⃣  ทดสอบ Registry API:")
        exit_status, output = run_command(client, "curl -s http://localhost:5000/v2/_catalog?n=100 | head -20")
        print(output[:500])
        
        # 5. ตรวจสอบ set.php
        print("\n5️⃣  ตรวจสอบ set.php (updateDockerDaemon function):")
        exit_status, output = run_command(client, "grep -A 30 'function updateDockerDaemon' /opt/devops-server/public/ipconfig/set.php | head -35")
        print(output)
        
        # 6. ทดสอบ set.php
        print("\n6️⃣  ทดสอบ set.php:")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        
        print(f"   IP ปัจจุบัน: {current_ip1}, {current_ip2}")
        
        # ตรวจสอบ daemon.json ก่อน
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(f"   daemon.json ก่อน: {output[:200]}")
        
        # ทดสอบ set.php
        test_data = f'{{"ip1":"{current_ip1}","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"{current_ip2}","reboot":false}}'
        curl_cmd = f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_data}'"
        exit_status, output = run_command(client, curl_cmd)
        print(f"   ผลลัพธ์: {output}")
        
        # ตรวจสอบ daemon.json หลัง
        import time
        time.sleep(2)
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        print(f"   daemon.json หลัง: {output[:200]}")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import time
    main()

