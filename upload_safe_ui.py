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
        
        # Read fixed UI
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        # Upload
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_safe.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        
        print("✅ อัปโหลด UI ที่มี IP validation แล้ว")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/ipconfig_ui_safe.html /opt/devops-server/public/ipconfig/index.html")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        print("")
        print("💡 UI จะเตือนถ้า IP ชนกับ Proxmox (172.16.48.30)")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

