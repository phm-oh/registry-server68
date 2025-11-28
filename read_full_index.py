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

def read_file(client, filepath):
    sftp = client.open_sftp()
    try:
        with sftp.file(filepath, 'r') as f:
            content = f.read().decode('utf-8')
        return content
    except Exception as e:
        return f"Error: {e}"
    finally:
        sftp.close()

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("Reading full index.html from ipconfig directory:")
        print("="*60)
        content = read_file(client, "/opt/devops-server/public/ipconfig/index.html")
        print(content)
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

