# ระบบตั้งค่า IP และ Nginx Config UI

## สรุป

สร้างหน้า UI สำหรับจัดการ IP Configuration และ Nginx Config ของ Registry Server

## ไฟล์ที่สร้าง

### Frontend
- `ipconfig_ui.html` - หน้า UI หลักสำหรับจัดการ IP และ Nginx config

### Backend API
- `api/nginx-config.php` - อ่าน/เขียน nginx.conf
- `api/nginx-reload.php` - Reload nginx container
- `api/containers-status.php` - ดูสถานะ Docker containers
- `api/update-ui.php` - อัปเดตหน้า UI ผ่าน web (optional)

### Scripts
- `deploy_ui.py` - Script สำหรับอัปโหลดไฟล์ไปยัง server
- `deploy_with_sudo.sh` - Script สำหรับ deploy บน server (ต้องใช้ sudo)
- `explore_server.py` - Script สำหรับสำรวจระบบบน server

## ฟีเจอร์

### 1. ตั้งค่า IP (Tab: ตั้งค่า IP)
- แสดง IP ปัจจุบันของ ens18 และ ens19
- แก้ไข IP, Gateway, DNS
- บันทึกและใช้ทันที หรือบันทึกและรีบูต
- เปิด/ปิด NAT สำหรับให้เด็กออกเน็ต

### 2. Nginx Config (Tab: Nginx Config)
- อ่าน nginx.conf ปัจจุบัน
- แก้ไข config ผ่าน web interface
- บันทึก config (พร้อม validation)
- Reload nginx container

### 3. สถานะระบบ (Tab: สถานะระบบ)
- แสดง IP ของ server
- สถานะ Nginx container
- สถานะ Docker containers ทั้งหมด

## การติดตั้ง

### 1. อัปโหลดไฟล์ (ทำแล้ว)
ไฟล์ถูกอัปโหลดไปยัง server แล้ว:
- UI: `/opt/devops-server/public/ipconfig_new.html`
- API: `/opt/devops-server/public/api/*.php`

### 2. Deploy บน Server

SSH เข้าไปที่ server:
```bash
ssh dev@172.16.48.29
```

รันคำสั่ง:
```bash
sudo /opt/devops-server/deploy_with_sudo.sh
```

หรือรันคำสั่งนี้:
```bash
sudo mv /opt/devops-server/public/ipconfig_new.html \
        /opt/devops-server/public/ipconfig/index.html
sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
```

### 3. เข้าถึง UI

เปิดเบราว์เซอร์ไปที่:
```
http://172.16.48.29/ipconfig/
```

## หมายเหตุ

- ไฟล์ใน `/opt/devops-server/public/ipconfig/` เป็นของ root ดังนั้นต้องใช้ sudo ในการแก้ไข
- API files ถูกตั้งค่าให้ user dev เป็น owner แล้ว
- PHP ต้องติดตั้งบน host server (ไม่ใช่ใน nginx container)
- Nginx container จะ mount `/opt/devops-server/nginx.conf` เข้าไปที่ `/etc/nginx/conf.d/default.conf`

## การใช้งาน

1. **ตั้งค่า IP**: 
   - กรอก IP, Gateway, DNS
   - กด "บันทึกและใช้ทันที" หรือ "บันทึกและรีบูต"

2. **แก้ไข Nginx Config**:
   - กด "โหลด Config ปัจจุบัน"
   - แก้ไข config
   - กด "บันทึก Config"
   - กด "Reload Nginx" เพื่อใช้ config ใหม่

3. **ดูสถานะ**:
   - ดู IP และสถานะ containers
   - กด "รีเฟรชสถานะ" เพื่ออัปเดต

## Troubleshooting

### PHP ไม่ทำงาน
ตรวจสอบว่า PHP ติดตั้งบน host:
```bash
which php
php -v
```

### Nginx config ไม่ถูกต้อง
- ตรวจสอบ syntax ด้วย: `docker exec nginx nginx -t`
- ดู logs: `docker logs nginx`

### Permission denied
- ตรวจสอบสิทธิ์ไฟล์: `ls -la /opt/devops-server/public/ipconfig/`
- ใช้ sudo ในการแก้ไขไฟล์ที่เป็นของ root

