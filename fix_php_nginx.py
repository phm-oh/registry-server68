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
        
        # 1. Check PHP server
        print("\n🔍 ตรวจสอบ PHP server...")
        exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081 || netstat -tlnp | grep :8081")
        if ":8081" not in output:
            print("⚠️  PHP server ไม่ทำงาน กำลังเริ่ม...")
            run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true")
            time.sleep(1)
            run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
            time.sleep(2)
            exit_status, output, error = run_command(client, "lsof -i :8081 2>/dev/null || ss -tlnp | grep :8081")
            if ":8081" in output:
                print("✅ PHP server เริ่มทำงานแล้ว")
            else:
                print("❌ ไม่สามารถเริ่ม PHP server ได้")
        else:
            print("✅ PHP server ทำงานอยู่")
        
        # 2. Test PHP directly
        print("\n🧪 ทดสอบ PHP โดยตรง...")
        exit_status, output, error = run_command(client, "curl -s http://localhost:8081/api/containers-status.php | head -5")
        if "success" in output.lower() or "json" in output.lower():
            print("✅ PHP ทำงานได้")
        else:
            print(f"⚠️  PHP response: {output[:100]}")
        
        # 3. Get gateway IP
        print("\n🔍 ตรวจสอบ Docker network gateway...")
        exit_status, output, error = run_command(client, "docker network inspect devops-server_default --format '{{range .IPAM.Config}}{{.Gateway}}{{end}}' 2>/dev/null || echo '172.20.0.1'")
        gateway_ip = output.strip() or "172.20.0.1"
        print(f"Gateway IP: {gateway_ip}")
        
        # 4. Create fixed nginx config
        print("\n📝 สร้าง nginx config ใหม่...")
        nginx_config = f"""server {{
    listen 80;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html index.php;

    # Enable autoindex
    autoindex on;
    autoindex_localtime on;
    autoindex_exact_size off;

    # Main location - static files
    location / {{
        try_files $uri $uri/ =404;
    }}

    # PHP files - proxy to PHP built-in server
    location ~ \\.php$ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}

    # API endpoints
    location /api/ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }}

    # ipconfig directory
    location /ipconfig/ {{
        # Try static files first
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
    }}
    
    # Direct PHP files in ipconfig
    location ~ ^/ipconfig/.*\\.php$ {{
        proxy_pass http://{gateway_ip}:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_method $request_method;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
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
        sftp = client.open_sftp()
        with sftp.file("/tmp/nginx.conf.fixed", "w") as f:
            f.write(nginx_config)
        sftp.close()
        
        # Backup and replace
        print("\n💾 Backup nginx config...")
        run_command(client, "sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)")
        
        print("📦 อัปเดต nginx config...")
        run_command(client, "sudo mv /tmp/nginx.conf.fixed /opt/devops-server/nginx.conf")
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
            print("Restore backup ด้วย: sudo cp /opt/devops-server/nginx.conf.backup.* /opt/devops-server/nginx.conf")
        
        # Test PHP through nginx
        print("\n🧪 ทดสอบ PHP ผ่าน nginx...")
        time.sleep(2)
        exit_status, output, error = run_command(client, "curl -s http://localhost/api/containers-status.php | head -10")
        if "success" in output.lower() or "json" in output.lower() or "{" in output:
            print("✅ PHP ทำงานผ่าน nginx แล้ว")
        else:
            print(f"⚠️  Response: {output[:200]}")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print(f"\n🌐 ทดสอบได้ที่: http://{HOSTNAME}/ipconfig/")
        print("💡 ลอง hard refresh (Ctrl+F5)")
        
        client.close()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

