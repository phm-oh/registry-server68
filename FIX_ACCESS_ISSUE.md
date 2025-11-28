# แก้ปัญหาเข้า http://172.16.48.29/ipconfig/ ไม่ได้

## ตรวจสอบและแก้ไข

### 1. ตรวจสอบ nginx ทำงานอยู่หรือไม่
```bash
docker ps | grep nginx
```

ถ้าไม่ทำงาน:
```bash
cd /opt/devops-server
docker compose up -d nginx
```

### 2. ตรวจสอบ port 80
```bash
ss -tlnp | grep :80
```

ควรเห็น: `0.0.0.0:80` (รับ connection จากทุกที่)

### 3. ตรวจสอบ firewall
```bash
sudo ufw status
sudo ufw allow 80/tcp
```

หรือตรวจสอบ iptables:
```bash
sudo iptables -L -n | grep 80
```

### 4. ทดสอบจาก server เอง
```bash
curl -I http://localhost/ipconfig/
curl -I http://172.16.48.29/ipconfig/
```

ควรได้ `HTTP/1.1 200 OK`

### 5. ตรวจสอบไฟล์ index.html
```bash
ls -la /opt/devops-server/public/ipconfig/index.html
cat /opt/devops-server/public/ipconfig/index.html | head -20
```

### 6. ตรวจสอบ nginx config
```bash
docker exec nginx nginx -t
docker exec nginx cat /etc/nginx/conf.d/default.conf | grep -A 5 "location /ipconfig"
```

### 7. ตรวจสอบ nginx logs
```bash
docker logs nginx --tail 20
```

ดูว่ามี errors หรือไม่

### 8. Restart nginx
```bash
docker compose restart nginx
# หรือ
docker restart nginx
```

### 9. ตรวจสอบ network routing
```bash
ip route
ping 172.16.48.29
```

### 10. ถ้ายังไม่ได้ผล - ตรวจสอบจาก browser
1. เปิด Developer Tools (F12)
2. ดู Console tab สำหรับ errors
3. ดู Network tab ว่ามี requests ไปยัง server หรือไม่
4. ดูว่าได้ response อะไรกลับมา

## Quick Fix Script

รันคำสั่งนี้ทั้งหมด:
```bash
cd /opt/devops-server

# Restart nginx
docker compose restart nginx

# Check status
docker ps | grep nginx
ss -tlnp | grep :80

# Test
curl -I http://localhost/ipconfig/

# Check firewall (ถ้าต้องการ)
sudo ufw allow 80/tcp 2>/dev/null || echo "UFW not active or already allowed"
```

## ถ้ายังไม่ได้ผล

ลอง:
1. ใช้ IP อื่น: `http://172.16.48.29/ipconfig/` (ไม่มี trailing slash)
2. ตรวจสอบว่า network ระหว่างเครื่องคุณกับ server เปิดอยู่
3. ตรวจสอบ router/firewall ระหว่างทาง

