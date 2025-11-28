#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import time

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
        print(f"🔌 เชื่อมต่อกับ {HOSTNAME}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        # Get gateway IP
        exit_status, output, error = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>/dev/null || echo '172.20.0.1'")
        gateway_ip = output.strip() or "172.20.0.1"
        print(f"Gateway IP: {gateway_ip}")
        
        # Create nginx config that properly handles POST requests
        print("\n📝 สร้าง nginx config ที่รองรับ POST...")
        nginx_config = f"""server {{
    listen 80;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html index.php;

    # Enable autoindex
    autoindex on;
    autoindex_localtime on;
    autoindex_exact_size off;

    # Increase body size for POST requests
    client_max_body_size 10M;

    # Main location - static files
    location / {{
        try_files $uri $uri/ =404;
    }}

    # ipconfig directory - handle both static and PHP
    location /ipconfig/ {{
        # For PHP files, proxy immediately
        if ($request_uri ~ \\.php$) {{
            proxy_pass http://{gateway_ip}:8081$request_uri;
            break;
        }}
        # For other files, try static first then proxy
        try_files $uri @php_proxy;
    }}
    
    location @php_proxy {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }}
    
    # Direct PHP files in ipconfig - MUST handle POST
    location ~ ^/ipconfig/.*\\.php$ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Content-Type $content_type;
        proxy_set_header Content-Length $content_length;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }}

    # PHP files - proxy to PHP built-in server
    location ~ \\.php$ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Content-Type $content_type;
        proxy_set_header Content-Length $content_length;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }}

    # API endpoints
    location /api/ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Content-Type $content_type;
        proxy_set_header Content-Length $content_length;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }}
    
    # Add no-cache headers for HTML files
    location ~ \\.html$ {{
        add_header Cache-Control "no-cache, no-store, must-revalidate";
        add_header Pragma "no-cache";
        add_header Expires "0";
        try_files $uri $uri/ =404;
    }}
}}
"""
        
        # Upload nginx config
        print("\n📤 อัปโหลด nginx config...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.post", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        # Backup and replace
        print("\n💾 Backup nginx config...")
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        
        print("📦 อัปเดต nginx config...")
        run_command(client, "sudo mv /tmp/nginx.conf.post /opt/devops-server/nginx.conf")
        run_command(client, "sudo chmod 644 /opt/devops-server/nginx.conf")
        
        # Test nginx config
        print("\n🧪 ทดสอบ nginx config...")
        exit_status, output, error = run_command(client, "docker exec nginx nginx -t")
        if exit_status == 0:
            print("✅ Nginx config ถูกต้อง")
            # Reload nginx
            print("🔄 Reload nginx...")
            run_command(client, "docker exec nginx nginx -s reload")
            print("✅ Reload สำเร็จ")
        else:
            print(f"❌ Nginx config error: {error}")
            return
        
        # Test POST request
        print("\n🧪 ทดสอบ POST request...")
        time.sleep(2)
        
        # Test POST to set.php
        test_post = """curl -X POST http://localhost/ipconfig/set.php \\
  -H "Content-Type: application/json" \\
  -d '{"ip1":"172.16.48.29/22","gw":"172.16.48.1","dns":"8.8.8.8","ip2":"10.10.10.1/24","reboot":false}' \\
  2>&1 | head -5"""
        
        exit_status, output, error = run_command(client, test_post)
        print(f"POST test response: {output[:200]}")
        
        # Test POST to nat.php
        test_nat = """curl -X POST http://localhost/ipconfig/nat.php \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d "nat=1" \\
  2>&1 | head -5"""
        
        exit_status, output, error = run_command(client, test_nat)
        print(f"NAT POST test response: {output[:200]}")
        
        # Ensure PHP server is running
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081")
        if ":8081" not in output:
            print("🚀 เริ่ม PHP server...")
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            time.sleep(2)
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print("💡 ลอง hard refresh (Ctrl+F5) และทดสอบเปิด/ปิด NAT")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

