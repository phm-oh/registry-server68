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

def run_command(client, command, timeout=8):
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
        
        # Get gateway
        exit_status, output = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>/dev/null || echo '172.20.0.1'")
        gateway = output.strip() or "172.20.0.1"
        
        # Create simpler nginx config
        nginx_config = f"""server {{
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;
    
    client_max_body_size 10M;
    
    autoindex on;
    autoindex_localtime on;
    autoindex_exact_size off;
    
    # Static files
    location / {{
        try_files $uri $uri/ =404;
    }}
    
    # ipconfig PHP files - proxy ALL requests (including POST)
    location ~ ^/ipconfig/.*\\.php$ {{
        proxy_pass http://{gateway}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
    
    # Other PHP files
    location ~ \\.php$ {{
        proxy_pass http://{gateway}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
    
    # API
    location /api/ {{
        proxy_pass http://{gateway}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}
}}
"""
        
        # Upload
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.simple", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        # Update
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        run_command(client, "sudo mv /tmp/nginx.conf.simple /opt/devops-server/nginx.conf")
        run_command(client, "sudo chmod 644 /opt/devops-server/nginx.conf")
        
        # Test and reload
        exit_status, output = run_command(client, "docker exec nginx nginx -t")
        if exit_status == 0:
            run_command(client, "docker exec nginx nginx -s reload")
            print("✅ Nginx reloaded")
        
        # Test POST
        exit_status, output = run_command(client, "curl -s -X POST http://localhost/ipconfig/nat.php -d 'nat=1' | head -3")
        print(f"POST test: {output[:50]}")
        
        print("\n✅ เสร็จ!")
        print("🌐 ทดสอบที่: http://172.16.48.29/ipconfig/")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

