# คู่มือนักเรียนสำหรับตั้งค่าใช้งาน Docker Registry

## วัตถุประสงค์
เพื่อให้นักเรียนสามารถ Pull Docker Images จาก Registry Server กลางได้โดยไม่ต้องเชื่อมต่อ Internet

---

## ข้อมูล Registry Server
- **IP Address**: `172.16.48.29`
- **Port**: `5000`
- **Registry UI**: `http://172.16.48.29:8080`

---

## ขั้นตอนการตั้งค่า

### สำหรับ Ubuntu/Linux

#### 1. ตั้งค่า Docker ให้ยอมรับ Insecure Registry

```bash
# สร้างหรือแก้ไขไฟล์ daemon.json
sudo nano /etc/docker/daemon.json
```

เพิ่มเนื้อหาดังนี้:

```json
{
  "insecure-registries": ["172.16.48.29:5000"]
}
```

#### 2. Restart Docker Service

```bash
sudo systemctl restart docker
```

#### 3. ทดสอบการเชื่อมต่อ

```bash
# ทดสอบ pull image
docker pull 172.16.48.29:5000/node:18

# ดูรายการ images ที่มี
curl http://172.16.48.29:5000/v2/_catalog
```

---

### สำหรับ Windows (Docker Desktop)

#### 1. เปิด Docker Desktop Settings

1. คลิกขวาที่ไอคอน Docker Desktop ใน System Tray
2. เลือก **Settings**
3. ไปที่เมนู **Docker Engine**

#### 2. แก้ไข Configuration

เพิ่ม `insecure-registries` ในไฟล์ JSON:

```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "insecure-registries": [
    "172.16.48.29:5000"
  ]
}
```

#### 3. Apply & Restart

1. คลิก **Apply & Restart**
2. รอ Docker Desktop รีสตาร์ท

#### 4. ทดสอบการเชื่อมต่อ

เปิด PowerShell หรือ CMD:

```powershell
docker pull 172.16.48.29:5000/node:18
```

---

## วิธีใช้งาน

### Pull Image จาก Registry

```bash
# รูปแบบ: docker pull 172.16.48.29:5000/<image-name>:<tag>

# ตัวอย่าง
docker pull 172.16.48.29:5000/node:18
docker pull 172.16.48.29:5000/mysql:latest
docker pull 172.16.48.29:5000/nginx:alpine
```

### ดูรายการ Images ที่มีใน Registry

**วิธีที่ 1: ใช้ Web UI**
- เปิดเว็บเบราว์เซอร์: `http://172.16.48.29:8080`

**วิธีที่ 2: ใช้ Command Line**
```bash
curl http://172.16.48.29:5000/v2/_catalog
```

### ดู Tags ของ Image

```bash
# ดู tags ของ node
curl http://172.16.48.29:5000/v2/node/tags/list
```

---

## การแก้ปัญหา

### ปัญหา: "http: server gave HTTP response to HTTPS client"

**สาเหตุ**: Docker ยังไม่ได้ตั้งค่า insecure registry

**วิธีแก้**: ทำตามขั้นตอนการตั้งค่าข้างต้นอีกครั้ง และตรวจสอบว่า restart Docker แล้ว

### ปัญหา: "connection refused"

**สาเหตุ**: เชื่อมต่อ Registry Server ไม่ได้

**วิธีแก้**:
1. ตรวจสอบว่าเชื่อมต่อเครือข่ายถูกต้อง
2. Ping ไปที่ Registry Server: `ping 172.16.48.29`
3. ตรวจสอบว่า Registry Server ทำงานอยู่

### ปัญหา: Pull ช้ามาก

**สาเหตุ**: Image ยังไม่มีใน Registry หรือเครือข่ายช้า

**วิธีแก้**: ติดต่อกรรมการเพื่อตรวจสอบว่า Image ที่ต้องการมีใน Registry หรือไม่

---

## รายการ Images ที่มีใน Registry

- **Runtime**: `node:18`, `node:20`, `python:3.11`, `python:3.12`
- **Databases**: `mysql`, `mariadb`, `postgres`, `mongo`, `redis`
- **Web Servers**: `nginx`, `httpd`
- **DevOps Tools**: `docker:dind`, `gitlab/gitlab-ce`, `gitlab/gitlab-runner`, `jenkins/jenkins`
- **Monitoring**: `grafana/grafana`, `prom/prometheus`, `gcr.io/cadvisor/cadvisor`
- **IoT/MQTT**: `eclipse-mosquitto`, `emqx/emqx`, `nodered/node-red`
- **Utils**: `alpine`, `ubuntu`, `busybox`, `phpmyadmin/phpmyadmin`

---

## ตัวอย่างการใช้งาน

### สร้าง Container จาก Registry Image

```bash
# Pull image
docker pull 172.16.48.29:5000/node:18

# Run container
docker run -it 172.16.48.29:5000/node:18 bash
```

### ใช้ใน Docker Compose

```yaml
version: '3.8'
services:
  app:
    image: 172.16.48.29:5000/node:18
    ports:
      - "3000:3000"
    volumes:
      - ./app:/app
```

---

## หมายเหตุ

- Registry Server นี้ใช้สำหรับการแข่งขันเท่านั้น
- ห้ามใช้สำหรับวัตถุประสงค์อื่นนอกเหนือจากการแข่งขัน
- หากมีปัญหาให้ติดต่อกรรมการทันที
