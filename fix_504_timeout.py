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
        return exit_status, output
    except:
        return -1, ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบ PHP server...")
        exit_status, output = run_command(client, "lsof -i :8081 || ss -tlnp | grep :8081")
        print(f"PHP server: {output[:100]}")
        
        # Test PHP directly
        print("\n🧪 ทดสอบ PHP โดยตรง...")
        exit_status, output = run_command(client, "curl -s -X POST http://localhost:8081/ipconfig/nat.php -d 'nat=1' | head -5")
        print(f"Direct PHP: {output[:100]}")
        
        # Check if nginx can reach gateway
        print("\n🔍 ตรวจสอบ network connectivity...")
        exit_status, output = run_command(client, "docker exec nginx ping -c 2 172.20.0.1 2>&1 | head -5")
        print(f"Ping gateway: {output}")
        
        # Check if nginx can reach PHP server
        print("\n🔍 ตรวจสอบ nginx -> PHP server...")
        exit_status, output = run_command(client, "docker exec nginx curl -s --connect-timeout 3 http://172.20.0.1:8081/ipconfig/nat.php 2>&1 | head -5")
        print(f"Nginx -> PHP: {output[:100]}")
        
        # Get actual host IP that PHP server is listening on
        print("\n🔍 ตรวจสอบ host IP...")
        exit_status, output = run_command(client, "hostname -I | awk '{print $1}'")
        host_ip = output.strip()
        print(f"Host IP: {host_ip}")
        
        # Try using host network mode or host IP instead of gateway
        print("\n💡 แก้ไข: ใช้ host IP แทน gateway IP")
        
        # Get gateway IP
        exit_status, output = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>&1")
        gateway = output.strip() or "172.20.0.1"
        
        # Try host IP first
        test_ips = [host_ip, gateway, "host.docker.internal"]
        
        for test_ip in test_ips:
            if not test_ip:
                continue
            print(f"\n🧪 ทดสอบกับ IP: {test_ip}")
            exit_status, output = run_command(client, f"docker exec nginx curl -s --connect-timeout 2 http://{test_ip}:8081/ipconfig/nat.php 2>&1 | head -3")
            if "OK" in output or "success" in output.lower() or exit_status == 0:
                print(f"✅ ใช้ IP นี้ได้: {test_ip}")
                working_ip = test_ip
                break
            print(f"Response: {output[:50]}")
        else:
            working_ip = host_ip  # Default to host IP
        
        # Update nginx config with working IP
        print(f"\n📝 อัปเดต nginx config ใช้ IP: {working_ip}")
        
        nginx_config = f"""server {{
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;
    
    client_max_body_size 10M;
    autoindex on;
    autoindex_localtime on;
    autoindex_exact_size off;
    
    location / {{
        try_files $uri $uri/ =404;
    }}
    
    location ~ ^/ipconfig/.*\\.php$ {{
        proxy_pass http://{working_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 10s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
    
    location /ipconfig/ {{
        try_files $uri $uri/ =404;
    }}
    
    location ~ \\.php$ {{
        proxy_pass http://{working_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 10s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
    
    location /api/ {{
        proxy_pass http://{working_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 10s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
}}
"""
        
        # Upload
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.working", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        print("\n📋 รันคำสั่งนี้บน server:")
        print(f"   sudo cp /tmp/nginx.conf.working /opt/devops-server/nginx.conf")
        print("   sudo chmod 644 /opt/devops-server/nginx.conf")
        print("   docker exec nginx nginx -t && docker exec nginx nginx -s reload")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

