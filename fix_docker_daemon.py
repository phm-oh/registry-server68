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
        
        # Read current config
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        if "No such file" in output:
            print("⚠️  ยังไม่มี /etc/docker/daemon.json")
            config = {
                "insecure-registries": [
                    "172.16.48.28:5000",
                    "10.10.10.10:5000",
                    "localhost:5000"
                ]
            }
        else:
            try:
                config = json.loads(output)
                print(f"📋 Config ปัจจุบัน: {json.dumps(config, indent=2)}")
                
                # Update IPs
                registries = config.get("insecure-registries", [])
                # Remove old IP
                registries = [r for r in registries if "172.16.48.29" not in r]
                # Add new IPs if not exists
                if "172.16.48.28:5000" not in registries:
                    registries.append("172.16.48.28:5000")
                if "10.10.10.10:5000" not in registries:
                    registries.append("10.10.10.10:5000")
                if "localhost:5000" not in registries:
                    registries.append("localhost:5000")
                
                config["insecure-registries"] = registries
            except:
                config = {
                    "insecure-registries": [
                        "172.16.48.28:5000",
                        "10.10.10.10:5000",
                        "localhost:5000"
                    ]
                }
        
        # Write new config
        config_json = json.dumps(config, indent=2)
        print(f"\n📝 Config ใหม่: {config_json}")
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/daemon.json", "w") as f:
            f.write(config_json)
        sftp.close()
        
        # Copy with sudo
        exit_status, output = run_command(client, "sudo cp /tmp/daemon.json /etc/docker/daemon.json")
        if exit_status == 0:
            print("✅ อัปเดต /etc/docker/daemon.json สำเร็จ")
        else:
            print(f"❌ Error: {output}")
            print("\n📋 รันคำสั่งนี้บน server:")
            print(f"sudo cp /tmp/daemon.json /etc/docker/daemon.json")
            client.close()
            return
        
        # Restart docker
        print("\n🔄 รีสตาร์ท Docker...")
        exit_status, output = run_command(client, "sudo systemctl restart docker")
        if exit_status == 0:
            print("✅ รีสตาร์ท Docker สำเร็จ")
        else:
            print(f"⚠️  {output}")
        
        # Verify
        print("\n🔍 ตรวจสอบ Config:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json")
        print(output)
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n📋 วิธี Pull Image ที่ถูกต้อง:")
        print("   # ตัวอย่าง: Pull alpine image")
        print("   docker pull 172.16.48.28:5000/alpine:latest")
        print("   # หรือ")
        print("   docker pull 10.10.10.10:5000/alpine:latest")
        print("\n💡 Images ที่มีใน registry:")
        print("   alpine, busybox, nginx, node, python, ubuntu, mysql, postgres, redis, etc.")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

