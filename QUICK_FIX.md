# แก้ปัญหา POST 405 - วิธีรวดเร็ว

## รันคำสั่งนี้บน server:

```bash
ssh dev@172.16.48.29

# 1. ตรวจสอบ PHP server
lsof -i :8081 || ss -tlnp | grep :8081

# ถ้าไม่ทำงาน:
cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &

# 2. อัปเดต nginx config (ใช้ไฟล์ nginx.conf ที่แก้ไขแล้ว)
sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup
# อัปโหลดไฟล์ nginx.conf ใหม่ไปยัง server แล้ว:
sudo cp /tmp/nginx.conf /opt/devops-server/nginx.conf
sudo chmod 644 /opt/devops-server/nginx.conf

# 3. Test และ reload
docker exec nginx nginx -t
docker exec nginx nginx -s reload

# 4. ทดสอบ
curl -X POST http://localhost/ipconfig/nat.php -d "nat=1"
```

## หรือใช้คำสั่งนี้ทั้งหมด:

```bash
# Backup และแก้ไข nginx.conf โดยตรง
sudo bash << 'EOF'
cat > /opt/devops-server/nginx.conf << 'NGINX'
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;
    
    client_max_body_size 10M;
    autoindex on;
    autoindex_localtime on;
    autoindex_exact_size off;
    
    location / {
        try_files $uri $uri/ =404;
    }
    
    # ipconfig PHP - ต้องอยู่ก่อน location อื่น
    location ~ ^/ipconfig/.*\.php$ {
        proxy_pass http://172.20.0.1:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }
    
    location /ipconfig/ {
        try_files $uri $uri/ =404;
    }
    
    location ~ \.php$ {
        proxy_pass http://172.20.0.1:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }
    
    location /api/ {
        proxy_pass http://172.20.0.1:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
    }
}
NGINX
chmod 644 /opt/devops-server/nginx.conf
docker exec nginx nginx -t && docker exec nginx nginx -s reload
EOF
```

## ตรวจสอบ:
```bash
curl -X POST http://localhost/ipconfig/nat.php -d "nat=1"
# ควรได้: OK หรือ JSON
```

