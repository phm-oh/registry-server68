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

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        return exit_status, output, error
    except:
        return -1, "", ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบ nat.php...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
            nat_php = f.read().decode('utf-8')
        sftp.close()
        print("nat.php content:")
        print(nat_php[:500])
        
        print("\n🔍 ตรวจสอบ set.php...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            set_php = f.read().decode('utf-8')
        sftp.close()
        print("set.php content:")
        print(set_php[:500])
        
        # Test nat.php
        print("\n🧪 ทดสอบ nat.php...")
        exit_status, output, error = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -d 'nat=0'")
        print(f"Response: {output}")
        print(f"Error: {error}")
        
        # Check nat.txt
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"\nNAT status file: {output}")
        
        # Check iptables
        print("\n🔍 ตรวจสอบ iptables NAT rules...")
        exit_status, output, error = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | head -10")
        print(f"IPTables NAT: {output}")
        
        # Test set.php
        print("\n🧪 ทดสอบ set.php...")
        test_json = '{"ip1":"172.16.48.29/22","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.1/24","reboot":false}'
        exit_status, output, error = run_command(client, f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_json}'")
        print(f"Response: {output}")
        
        # Check current IP
        print("\n🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output}")
        exit_status, output, error = run_command(client, "ip -4 addr show ens19 | grep inet")
        print(f"ens19: {output}")
        
        # Check netplan
        print("\n🔍 ตรวจสอบ netplan config...")
        exit_status, output, error = run_command(client, "sudo cat /etc/netplan/50-cloud-init.yaml 2>&1")
        print(f"Netplan: {output[:500]}")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

