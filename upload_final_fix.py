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
        
        # Upload files
        sftp = client.open_sftp()
        
        # docker-compose.yml
        with open("docker-compose.yml", "r", encoding="utf-8") as f:
            docker_compose = f.read()
        with sftp.file("/tmp/docker-compose.yml.fixed", "w") as f:
            f.write(docker_compose)
        
        # nginx.conf
        with open("nginx.conf", "r", encoding="utf-8") as f:
            nginx_conf = f.read()
        with sftp.file("/tmp/nginx.conf.fixed", "w") as f:
            f.write(nginx_conf)
        
        # apply_final_fix.sh
        with open("apply_final_fix.sh", "r", encoding="utf-8") as f:
            fix_script = f.read()
        with sftp.file("/tmp/apply_final_fix.sh", "w") as f:
            f.write(fix_script)
        
        sftp.close()
        
        # Make script executable
        stdin, stdout, stderr = client.exec_command("chmod +x /tmp/apply_final_fix.sh", timeout=5)
        
        print("✅ ไฟล์อัปโหลดสำเร็จ!")
        print("\n📋 รันคำสั่งนี้บน server:")
        print("   bash /tmp/apply_final_fix.sh")
        print("")
        print("   หรือรันทีละขั้นตอน:")
        print("   sudo cp /tmp/docker-compose.yml.fixed /opt/devops-server/docker-compose.yml")
        print("   sudo cp /tmp/nginx.conf.fixed /opt/devops-server/nginx.conf")
        print("   docker compose stop nginx")
        print("   docker compose up -d nginx")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

