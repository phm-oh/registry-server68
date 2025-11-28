#!/usr/bin/env python3
import paramiko
import sys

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

def main():
    try:
        print(f"Connecting to {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("\n" + "="*60)
        print("1. Checking current directory structure")
        print("="*60)
        exit_status, output, error = run_command(client, "pwd")
        print(f"Current directory: {output.strip()}")
        
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server")
        print(f"\n/opt/devops-server contents:\n{output}")
        
        print("\n" + "="*60)
        print("2. Checking Docker containers status")
        print("="*60)
        exit_status, output, error = run_command(client, "cd /opt/devops-server && docker compose ps")
        print(output)
        
        print("\n" + "="*60)
        print("3. Checking nginx container details")
        print("="*60)
        exit_status, output, error = run_command(client, "docker inspect nginx")
        print(output[:2000])  # First 2000 chars
        
        print("\n" + "="*60)
        print("4. Checking nginx.conf file")
        print("="*60)
        exit_status, output, error = run_command(client, "cat /opt/devops-server/nginx.conf")
        print(output)
        
        print("\n" + "="*60)
        print("5. Checking docker-compose.yml")
        print("="*60)
        exit_status, output, error = run_command(client, "cat /opt/devops-server/docker-compose.yml")
        print(output)
        
        print("\n" + "="*60)
        print("6. Checking nginx container volumes")
        print("="*60)
        exit_status, output, error = run_command(client, "docker exec nginx ls -la /etc/nginx/conf.d/")
        print(output)
        
        exit_status, output, error = run_command(client, "docker exec nginx cat /etc/nginx/conf.d/default.conf")
        print(f"\nNginx config inside container:\n{output}")
        
        print("\n" + "="*60)
        print("7. Checking public directory")
        print("="*60)
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/public")
        print(output)
        
        print("\n" + "="*60)
        print("8. Checking network interfaces")
        print("="*60)
        exit_status, output, error = run_command(client, "hostname -I")
        print(f"Server IPs: {output}")
        
        exit_status, output, error = run_command(client, "ip addr show")
        print(output[:1000])
        
        print("\n" + "="*60)
        print("Exploration completed!")
        print("="*60)
        
        client.close()
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

