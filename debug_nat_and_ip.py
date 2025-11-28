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
        
        print("🔍 ตรวจสอบ nat.txt...")
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"NAT status file: {output.strip()}")
        
        print("\n🔍 ตรวจสอบ iptables NAT...")
        exit_status, output, error = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep MASQUERADE")
        print(f"IPTables NAT rules: {output}")
        
        print("\n🧪 ทดสอบปิด NAT...")
        exit_status, output, error = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":false}'")
        print(f"Response: {output}")
        
        import time
        time.sleep(1)
        
        print("\n🔍 ตรวจสอบ nat.txt หลังปิด NAT...")
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"NAT status file: {output.strip()}")
        
        print("\n🔍 ตรวจสอบ iptables หลังปิด NAT...")
        exit_status, output, error = run_command(client, "sudo iptables -t nat -L POSTROUTING -n -v | grep MASQUERADE")
        print(f"IPTables NAT rules: {output}")
        
        # Check set.php
        print("\n🔍 ตรวจสอบ netplan...")
        exit_status, output, error = run_command(client, "cat /etc/netplan/50-cloud-init.yaml 2>&1")
        print(f"Netplan config: {output[:300]}")
        
        print("\n🧪 ทดสอบเปลี่ยน IP...")
        test_json = '{"ip1":"172.16.48.30/22","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.2/24","reboot":false}'
        exit_status, output, error = run_command(client, f"curl -s -X POST http://localhost/ipconfig/set.php -H 'Content-Type: application/json' -d '{test_json}'")
        print(f"Response: {output}")
        
        time.sleep(2)
        
        print("\n🔍 ตรวจสอบ netplan หลังเปลี่ยน IP...")
        exit_status, output, error = run_command(client, "cat /etc/netplan/50-cloud-init.yaml 2>&1")
        print(f"Netplan config: {output[:300]}")
        
        print("\n🔍 ตรวจสอบ IP ปัจจุบัน...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output}")
        exit_status, output, error = run_command(client, "ip -4 addr show ens19 | grep inet")
        print(f"ens19: {output}")
        
        # Check if netplan apply was run
        print("\n🔍 ตรวจสอบ netplan apply...")
        exit_status, output, error = run_command(client, "sudo netplan apply 2>&1")
        print(f"Netplan apply result: {output}")
        
        time.sleep(2)
        
        print("\n🔍 ตรวจสอบ IP หลัง netplan apply...")
        exit_status, output, error = run_command(client, "ip -4 addr show ens18 | grep inet")
        print(f"ens18: {output}")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

