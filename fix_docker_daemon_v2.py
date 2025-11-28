#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json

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
        
        print("🔧 แก้ไข Docker Daemon Config")
        print("=" * 60)
        
        # Create new config
        config = {
            "insecure-registries": [
                "172.16.48.28:5000",
                "10.10.10.10:5000",
                "localhost:5000"
            ]
        }
        config_json = json.dumps(config, indent=2)
        
        print(f"📝 Config ใหม่:\n{config_json}\n")
        
        # Write using sudo tee
        update_cmd = f"""sudo bash << 'EOF'
cat > /etc/docker/daemon.json << 'DAEMONJSON'
{config_json}
DAEMONJSON
chmod 644 /etc/docker/daemon.json
EOF
"""
        
        exit_status, output = run_command(client, update_cmd)
        if exit_status == 0:
            print("✅ อัปเดต /etc/docker/daemon.json สำเร็จ")
        else:
            print(f"⚠️  {output[:200]}")
            print("\n📋 รันคำสั่งนี้บน server:")
            print(f"sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'")
            print(config_json)
            print("EOF")
            client.close()
            return
        
        # Restart docker
        print("\n🔄 รีสตาร์ท Docker...")
        exit_status, output = run_command(client, "sudo systemctl restart docker")
        if exit_status == 0:
            print("✅ รีสตาร์ท Docker สำเร็จ")
        else:
            print(f"⚠️  {output[:200]}")
        
        # Verify
        print("\n🔍 ตรวจสอบ Config:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json")
        print(output)
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n📋 วิธี Pull Image ที่ถูกต้อง:")
        print("\n⚠️  ไม่มี image 'squid' ใน registry")
        print("\n💡 Images ที่มีใน registry:")
        print("   - alpine:latest, alpine:test")
        print("   - nginx:latest, nginx:alpine")
        print("   - node:latest, node:20, node:18")
        print("   - python:3.12, python:3.11")
        print("   - ubuntu:latest, ubuntu:24.04")
        print("   - mysql:latest, mysql:8")
        print("   - postgres:latest, postgres:16")
        print("   - redis:latest, redis:alpine")
        print("   - และอื่นๆ อีกมากมาย")
        print("\n📝 ตัวอย่างการ Pull:")
        print("   docker pull 172.16.48.28:5000/alpine:latest")
        print("   docker pull 172.16.48.28:5000/nginx:alpine")
        print("   docker pull 10.10.10.10:5000/node:20")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

