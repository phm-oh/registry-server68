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
        
        print("=" * 60)
        print("🔍 ตรวจสอบ Images ใน Docker Registry")
        print("=" * 60)
        
        # 1. List all repositories
        print("\n1️⃣  รายการ Repositories ใน Registry:")
        exit_status, output = run_command(client, "curl -s http://localhost:5000/v2/_catalog")
        if exit_status == 0:
            try:
                catalog = json.loads(output)
                repos = catalog.get('repositories', [])
                if repos:
                    for repo in repos:
                        print(f"   - {repo}")
                else:
                    print("   ⚠️  ยังไม่มี repositories")
            except:
                print(f"   Response: {output[:200]}")
        else:
            print(f"   Error: {output}")
        
        # 2. Check specific image tags
        print("\n2️⃣  ตรวจสอบ Tags ของ Image 'squid':")
        exit_status, output = run_command(client, "curl -s http://localhost:5000/v2/squid/tags/list")
        if exit_status == 0:
            try:
                tags_data = json.loads(output)
                print(f"   Image: {tags_data.get('name', 'N/A')}")
                tags = tags_data.get('tags', [])
                if tags:
                    print(f"   Tags: {', '.join(tags)}")
                else:
                    print("   ⚠️  ยังไม่มี tags สำหรับ image นี้")
            except:
                print(f"   Response: {output[:200]}")
        else:
            print(f"   Error: {output}")
        
        # 3. List all images with tags
        print("\n3️⃣  รายการ Images พร้อม Tags:")
        exit_status, output = run_command(client, "curl -s http://localhost:5000/v2/_catalog?n=1000")
        if exit_status == 0:
            try:
                catalog = json.loads(output)
                repos = catalog.get('repositories', [])
                for repo in repos:
                    exit_status2, tags_output = run_command(client, f"curl -s http://localhost:5000/v2/{repo}/tags/list")
                    if exit_status2 == 0:
                        try:
                            tags_data = json.loads(tags_output)
                            tags = tags_data.get('tags', [])
                            if tags:
                                print(f"   {repo}: {', '.join(tags)}")
                            else:
                                print(f"   {repo}: (ไม่มี tags)")
                        except:
                            pass
            except:
                pass
        
        # 4. Test pull command format
        print("\n4️⃣  วิธี Pull Image ที่ถูกต้อง:")
        print("   # ถ้ามี tag:")
        print("   docker pull 172.16.48.28:5000/squid:tag-name")
        print("")
        print("   # ถ้าไม่มี tag ระบุ (ใช้ latest):")
        print("   docker pull 172.16.48.28:5000/squid")
        print("")
        print("   # หรือใช้ IP วงผู้เข้าแข่งขัน:")
        print("   docker pull 10.10.10.10:5000/squid:tag-name")
        
        # 5. Check docker daemon.json
        print("\n5️⃣  ตรวจสอบ Docker Daemon Config:")
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json 2>&1")
        if "No such file" in output:
            print("   ⚠️  ยังไม่มี /etc/docker/daemon.json")
            print("   💡 ต้องสร้างไฟล์นี้เพื่อตั้งค่า insecure registry")
        else:
            print(f"   {output}")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

