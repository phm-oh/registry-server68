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

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Read nginx.conf
        with open("nginx.conf", "r", encoding="utf-8") as f:
            nginx_content = f.read()
        
        # Upload
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.fixed", "w") as f:
            f.write(nginx_content)
        sftp.close()
        
        print("✅ อัปโหลด nginx.conf สำเร็จ")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/nginx.conf.fixed /opt/devops-server/nginx.conf")
        print("   sudo chmod 644 /opt/devops-server/nginx.conf")
        print("   docker exec nginx nginx -t && docker exec nginx nginx -s reload")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

