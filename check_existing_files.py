#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command):
    """Run a command on remote server and return output"""
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    return exit_status, output, error

def read_file(client, filepath):
    """Read file content from remote server"""
    sftp = client.open_sftp()
    try:
        with sftp.file(filepath, 'r') as f:
            content = f.read().decode('utf-8')
        return content
    except Exception as e:
        return f"Error reading file: {e}"
    finally:
        sftp.close()

def main():
    try:
        print(f"Connecting to {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("\n" + "="*60)
        print("Reading existing files in /opt/devops-server/public")
        print("="*60)
        
        print("\n--- index.html ---")
        content = read_file(client, "/opt/devops-server/public/index.html")
        print(content)
        
        print("\n--- ip.txt ---")
        content = read_file(client, "/opt/devops-server/public/ip.txt")
        print(content)
        
        print("\n--- set.php ---")
        content = read_file(client, "/opt/devops-server/public/set.php")
        print(content)
        
        print("\n--- Checking ipconfig directory ---")
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/public/ipconfig")
        print(output)
        
        exit_status, output, error = run_command(client, "find /opt/devops-server/public/ipconfig -type f")
        if output.strip():
            print("\nFiles in ipconfig:")
            for file in output.strip().split('\n'):
                print(f"\n--- {file} ---")
                content = read_file(client, file)
                print(content[:500])  # First 500 chars
        
        client.close()
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

