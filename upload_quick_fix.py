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
        
        # Upload quick fix script
        with open("quick_fix_access.sh", "r", encoding="utf-8") as f:
            script_content = f.read()
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/quick_fix_access.sh", "w") as f:
            f.write(script_content)
        sftp.close()
        
        stdin, stdout, stderr = client.exec_command("chmod +x /tmp/quick_fix_access.sh", timeout=5)
        
        print("✅ อัปโหลด script สำเร็จ")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   bash /tmp/quick_fix_access.sh")
        print("")
        print("   หรือรันคำสั่งนี้:")
        print("   cd /opt/devops-server")
        print("   docker compose restart nginx")
        print("   curl -I http://localhost/ipconfig/")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

