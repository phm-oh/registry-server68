# 🧪 คู่มือทดสอบการเข้าถึง Registry จากเครื่อง Client

## ✅ ผลการตรวจสอบ

จากการตรวจสอบพบว่า **ทุก services ทำงานปกติและสามารถเข้าถึงได้จากทั้งสอง IP**:

- **IP หลัก (172.16.48.28)**: ✅ ใช้งานได้
- **IP วงผู้เข้าแข่งขัน (10.10.10.10)**: ✅ ใช้งานได้

## 📋 Services ที่พร้อมใช้งาน

| Service | Port | URL (IP หลัก) | URL (IP วงผู้เข้าแข่งขัน) |
|---------|------|---------------|---------------------------|
| Docker Registry | 5000 | `http://172.16.48.28:5000` | `http://10.10.10.10:5000` |
| Registry UI | 8080 | `http://172.16.48.28:8080` | `http://10.10.10.10:8080` |
| Verdaccio (NPM) | 4873 | `http://172.16.48.28:4873` | `http://10.10.10.10:4873` |
| Apt-Cacher-NG | 3142 | `http://172.16.48.28:3142` | `http://10.10.10.10:3142` |

## 🐳 วิธีใช้งาน Docker Registry

### 1. ตั้งค่า Insecure Registry (ถ้ายังไม่ได้ตั้ง)

แก้ไข `/etc/docker/daemon.json`:
```json
{
  "insecure-registries": [
    "172.16.48.28:5000",
    "10.10.10.10:5000"
  ]
}
```

รีสตาร์ท Docker:
```bash
sudo systemctl restart docker
```

### 2. Pull Image

```bash
# จาก IP หลัก
docker pull 172.16.48.28:5000/ชื่อ-image:tag

# จาก IP วงผู้เข้าแข่งขัน
docker pull 10.10.10.10:5000/ชื่อ-image:tag
```

### 3. Push Image

```bash
# Tag image
docker tag ชื่อ-image:tag 172.16.48.28:5000/ชื่อ-image:tag

# Push
docker push 172.16.48.28:5000/ชื่อ-image:tag
```

## 📦 วิธีใช้งาน NPM Registry (Verdaccio)

### ตั้งค่า Registry

```bash
# ใช้ IP หลัก
npm config set registry http://172.16.48.28:4873

# หรือใช้ IP วงผู้เข้าแข่งขัน
npm config set registry http://10.10.10.10:4873
```

### ใช้งาน

```bash
# Install package
npm install ชื่อ-package

# Publish package
npm publish
```

### ดู Web UI

เปิดเบราว์เซอร์ไปที่:
- `http://172.16.48.28:4873` หรือ
- `http://10.10.10.10:4873`

## 📥 วิธีใช้งาน Apt-Cacher-NG

### ตั้งค่า Proxy

สร้างไฟล์ `/etc/apt/apt.conf.d/01proxy`:
```
Acquire::http::Proxy "http://172.16.48.28:3142";
```

หรือใช้ IP วงผู้เข้าแข่งขัน:
```
Acquire::http::Proxy "http://10.10.10.10:3142";
```

### ใช้งาน

```bash
sudo apt update
sudo apt install ชื่อ-package
```

## 🧪 ทดสอบการเชื่อมต่อ

### ทดสอบจากเครื่อง Client

```bash
# Docker Registry
curl http://172.16.48.28:5000/v2/
# หรือ
curl http://10.10.10.10:5000/v2/

# Registry UI
curl http://172.16.48.28:8080/
# หรือ
curl http://10.10.10.10:8080/

# Verdaccio
curl http://172.16.48.28:4873/
# หรือ
curl http://10.10.10.10:4873/

# Apt-Cacher-NG
curl http://172.16.48.28:3142/
# หรือ
curl http://10.10.10.10:3142/
```

## ⚠️ หมายเหตุ

1. **IP หลัก (172.16.48.28)**: ใช้สำหรับเครื่องใน network หลัก (172.16.48.0/22)
2. **IP วงผู้เข้าแข่งขัน (10.10.10.10)**: ใช้สำหรับเครื่องในวงผู้เข้าแข่งขัน (10.10.10.0/24)
3. **Firewall**: ตรวจสอบว่า firewall อนุญาตให้เข้าถึง ports เหล่านี้
4. **Network**: ตรวจสอบว่าเครื่อง client อยู่ใน network เดียวกันหรือสามารถ route ไปยัง IP เหล่านี้ได้

## ✅ สรุป

**ทุก services พร้อมใช้งานจากทั้งสอง IP แล้ว!** 🎉

เครื่อง client สามารถ:
- ✅ ดึง Docker images จากทั้งสอง IP
- ✅ ดึง NPM packages จากทั้งสอง IP
- ✅ ใช้ Apt-Cacher-NG จากทั้งสอง IP
- ✅ เข้าถึง Web UI จากทั้งสอง IP

