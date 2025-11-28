# 📋 วิธีอัปเดต set.php และแก้ไข Docker daemon.json

## 🔧 ขั้นตอนการอัปเดต

### 1. อัปเดต set.php

รันคำสั่งนี้บน server:

```bash
sudo cp /tmp/set.php.new /opt/devops-server/public/ipconfig/set.php
sudo chmod 644 /opt/devops-server/public/ipconfig/set.php
```

หรือรันสคริปต์:

```bash
bash /tmp/update_set_php.sh
```

### 2. แก้ไข Docker daemon.json (ตอนนี้)

แก้ไข `/etc/docker/daemon.json` ให้ใช้ IP ใหม่:

```bash
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "insecure-registries": [
    "localhost:5000",
    "172.16.48.28:5000",
    "10.10.10.10:5000"
  ]
}
EOF

sudo systemctl restart docker
```

### 3. ทดสอบ

```bash
# ทดสอบ pull image
docker pull 172.16.48.28:5000/alpine:latest
```

## ✅ หลังจากอัปเดต set.php แล้ว

เมื่อเปลี่ยน IP จากหน้า UI (`http://172.16.48.28/ipconfig/`) ระบบจะ:

1. ✅ อัปเดต Netplan config
2. ✅ อัปเดต `/etc/docker/daemon.json` อัตโนมัติ
3. ✅ รีสตาร์ท Docker service อัตโนมัติ
4. ✅ อัปเดต `ip.txt` อัตโนมัติ
5. ✅ Apply netplan และ reboot (ถ้าต้องการ)

## 📋 ไฟล์ที่ต้องอัปเดตเมื่อเปลี่ยน IP

| ไฟล์ | อัปเดตอัตโนมัติ? | หมายเหตุ |
|------|------------------|----------|
| `/etc/netplan/50-cloud-init.yaml` | ✅ ใช่ | อัปเดตผ่าน set.php |
| `/etc/docker/daemon.json` | ✅ ใช่ | อัปเดตผ่าน set.php (ใหม่) |
| `/opt/devops-server/public/ip.txt` | ✅ ใช่ | อัปเดตผ่าน set.php |
| `/opt/devops-server/public/ipconfig/nat.txt` | ✅ ใช่ | อัปเดตผ่าน nat.php |
| คู่มือต่างๆ (*.md) | ❌ ไม่ | ต้องอัปเดตด้วยตนเอง |

## 🧪 ทดสอบการทำงาน

1. เปิด UI: `http://172.16.48.28/ipconfig/`
2. เปลี่ยน IP (เช่น 172.16.48.28 → 172.16.48.29)
3. ตรวจสอบว่า daemon.json ถูกอัปเดต:

```bash
cat /etc/docker/daemon.json
```

ควรเห็น IP ใหม่ใน `insecure-registries`

4. ทดสอบ pull image:

```bash
docker pull 172.16.48.28:5000/alpine:latest
```

## ⚠️ หมายเหตุ

- Docker service จะถูกรีสตาร์ทอัตโนมัติเมื่อเปลี่ยน IP
- ถ้าเปลี่ยน IP แล้วต้อง reboot เครื่อง อาจจะต้องรอสักครู่ก่อน SSH เข้าได้อีกครั้ง
- ตรวจสอบว่า IP ใหม่ไม่ชนกับ IP อื่นๆ ใน network

