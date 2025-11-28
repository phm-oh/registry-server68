# แก้ปัญหา POST 405 Not Allowed - วิธีรวดเร็ว

## ปัญหา
- POST requests ไปยัง `/ipconfig/set.php` และ `/ipconfig/nat.php` ได้ 405 Not Allowed
- PHP ทำงานได้โดยตรง (port 8081) แต่ผ่าน nginx (port 80) ไม่ได้

## วิธีแก้ (รันบน server)

### 1. SSH เข้าไปที่ server
```bash
ssh dev@172.16.48.29
```

### 2. ตรวจสอบ PHP server
```bash
lsof -i :8081 || ss -tlnp | grep :8081
```

ถ้าไม่ทำงาน:
```bash
cd /opt/devops-server/public
nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &
```

### 3. แก้ไข nginx config

แก้ไขไฟล์ `/opt/devops-server/nginx.conf`:

```bash
sudo nano /opt/devops-server/nginx.conf
```

หรือใช้คำสั่งนี้เพื่อ replace ทั้งหมด:

```bash
sudo bash << 'EOF'
cat > /opt/devops-server/nginx.conf << 'NGINXCONF'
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
    
    # ipconfig PHP - ต้องอยู่ก่อน location ~ \.php$
    location ~ ^/ipconfig/.*\.php$ {
        proxy_pass http://172.20.0.1:8081$request_uri;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_pass_request_body on;
        proxy_pass_request_headers on;
        proxy_buffering off;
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
NGINXCONF
chmod 644 /opt/devops-server/nginx.conf
EOF
```

### 4. Test และ reload nginx
```bash
docker exec nginx nginx -t
docker exec nginx nginx -s reload
```

### 5. ทดสอบ POST
```bash
curl -X POST http://localhost/ipconfig/nat.php -d "nat=1"
```

ควรได้ "OK" หรือ JSON response

## ถ้ายังไม่ได้ผล

ลองลบไฟล์ config อื่นใน nginx:
```bash
docker exec nginx ls -la /etc/nginx/conf.d/
docker exec nginx rm -f /etc/nginx/conf.d/allow-all.conf 2>/dev/null
docker exec nginx nginx -s reload
```

## ตรวจสอบ
- PHP server: `lsof -i :8081`
- Nginx config: `docker exec nginx nginx -t`
- Test POST: `curl -X POST http://localhost/ipconfig/nat.php -d "nat=1"`

