# คู่มือการติดตั้งและใช้งาน Register Server (Zero‑to‑Finish)

> **เป้าหมาย**: ตั้งค่าเซิร์ฟเวอร์ Ubuntu ให้พร้อมใช้งาน Docker Registry, NPM Registry (Verdaccio), Apt‑Cacher‑NG, และ Web File Server (Nginx) พร้อมกับ preload Docker images, NPM packages, และไฟล์สถิต (software installers) เพื่อให้ผู้เข้าแข่งขันสามารถใช้ได้ทันทีโดยไม่ต้องดาวน์โหลดเพิ่มเติม

---

## 1️⃣ เตรียมเครื่อง Ubuntu (Fresh Install)

1. **ติดตั้งระบบปฏิบัติการ**
   - ดาวน์โหลด ISO ของ Ubuntu Server 22.04 LTS (หรือรุ่นที่รองรับ Docker) แล้วทำการติดตั้งบนเครื่อง (หรือ VM) ตามขั้นตอนมาตรฐาน
   - ระหว่างการติดตั้ง **สร้างผู้ใช้ `dev`** (หรือชื่อผู้ใช้ที่ต้องการ) และตั้งรหัสผ่าน `12345678` (ตามที่ใช้ในสคริปต์)

2. **อัพเดตแพคเกจพื้นฐาน**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

3. **ติดตั้งเครื่องมือพื้นฐาน**
   ```bash
   sudo apt install -y curl wget gnupg2 lsb-release ca-certificates apt-transport-https software-properties-common
   ```

---

## 2️⃣ ติดตั้ง Docker & Docker‑Compose

1. **เพิ่ม Docker GPG key**
   ```bash
   curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
   ```

2. **ตั้งค่า repository**
   ```bash
   echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] \
   https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | \
   sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
   ```

3. **ติดตั้ง Docker Engine**
   ```bash
   sudo apt update
   sudo apt install -y docker-ce docker-ce-cli containerd.io
   ```

4. **เพิ่มผู้ใช้ `dev` เข้า group `docker`**
   ```bash
   sudo usermod -aG docker dev
   newgrp docker   # หรือ logout/login ใหม่
   ```

5. **ติดตั้ง Docker‑Compose (v2)**
   ```bash
   sudo curl -L "https://github.com/docker/compose/releases/download/v2.27.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

---

## 3️⃣ เตรียมโฟลเดอร์และไฟล์คอนฟิกบนเซิร์ฟเวอร์

```bash
# สร้างโฟลเดอร์หลัก
sudo mkdir -p /opt/devops-server/{registry-data,verdaccio,apt-cacher-ng,nginx,public/downloads}

# ตั้ง permission ให้ docker สามารถเขียนได้ (uid 10001 ของ Verdaccio, gid 65533)
sudo chown -R 10001:65533 /opt/devops-server/verdaccio
sudo chmod -R 775 /opt/devops-server/verdaccio

# ให้ user dev เข้าถึงโฟลเดอร์อื่นๆ
sudo chown -R dev:dev /opt/devops-server
```

### 3.1 Docker‑Compose (`docker-compose.yml`)
> ไฟล์นี้อยู่ในโฟลเดอร์ `/opt/devops-server`

```yaml
services:
  registry:
    image: registry:2
    container_name: registry
    restart: always
    ports:
      - "5000:5000"
    volumes:
      - ./registry-data:/var/lib/registry

  registry-ui:
    image: joxit/docker-registry-ui:static
    container_name: registry-ui
    restart: always
    ports:
      - "8080:80"
    environment:
      - REGISTRY_URL=http://registry:5000
      - DELETE_IMAGES=true
      - SINGLE_REGISTRY=true
    depends_on:
      - registry

  verdaccio:
    image: verdaccio/verdaccio
    container_name: verdaccio
    restart: always
    ports:
      - "4873:4873"
    volumes:
      - ./verdaccio/config.yaml:/verdaccio/conf/config.yaml
      - ./verdaccio/storage:/verdaccio/storage

  apt-cacher-ng:
    image: sameersbn/apt-cacher-ng:latest
    container_name: apt-cacher-ng
    restart: always
    ports:
      - "3142:3142"
    volumes:
      - ./apt-cacher-ng:/var/cache/apt-cacher-ng

  nginx:
    image: nginx:alpine
    container_name: nginx
    restart: always
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./public:/usr/share/nginx/html
```

### 3.2 Verdaccio config (`verdaccio/config.yaml`)
> ตั้งให้เป็น **anonymous** (ผู้เข้าแข่งขันไม่ต้อง login) และเปิดให้ cache ทุกอย่าง

```yaml
storage: /verdaccio/storage
auth:
  htpasswd:
    file: /verdaccio/conf/htpasswd
    max_users: 1000
uplinks:
  npmjs:
    url: https://registry.npmjs.org/
packages:
  "*":
    access: $all
    publish: $all
    proxy: npmjs
logs:
  - {type: stdout, format: pretty, level: http}
listen: 0.0.0.0:4873
```

### 3.3 Nginx config (`nginx.conf`)
> ให้ทำ auto‑index ของโฟลเดอร์ `public/downloads`

```nginx
server {
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    location /downloads/ {
        autoindex on;
        alias /usr/share/nginx/html/downloads/;
    }
    location / {
        try_files $uri $uri/ =404;
    }
}
```

---

## 4️⃣ Deploy Services (Docker‑Compose)

```bash
cd /opt/devops-server
sudo docker compose up -d
```

ตรวจสอบสถานะ:
```bash
sudo docker compose ps
```
ควรเห็น 5 containers (registry, registry‑ui, verdaccio, apt‑cacher‑ng, nginx) อยู่ในสถานะ **Up**

---

## 5️⃣ Pre‑load Docker Images

สคริปต์ `preload_docker_images.sh` จะทำการ pull, tag, และ push ไปยัง local registry ของเรา

```bash
./preload_docker_images.sh
```
เมื่อเสร็จแล้ว `curl http://localhost:5000/v2/_catalog` ควรแสดงรายการ images ทั้งหมด (~26 images)

---

## 6️⃣ Pre‑load NPM Packages (Verdaccio Cache)

สคริปต์ `preload_npm_packages.sh` จะสร้างโปรเจคชั่วคราวและ `npm install` รายการ packages ที่ระบุใน `todo.md`

```bash
./preload_npm_packages.sh
```
ตรวจสอบว่า storage ของ Verdaccio มีหลายร้อยโฟลเดอร์ (เช่น `abbrev`, `acorn` …) แสดงว่าการ cache ทำงานสำเร็จ

---

## 7️⃣ ดาวน์โหลด Static Files (Software & Extensions)

สคริปต์ `preload_static_files.sh` จะดาวน์โหลด:
- Git for Windows
- Node.js LTS & Latest
- VSCode + extensions (Volar, ESLint, Prettier, Tailwind)
- Python 3.12 installer
- Arduino/IoT libraries (PubSubClient, ArduinoJson, BMP280, DHT, WiFiManager)

```bash
./preload_static_files.sh
```
ไฟล์ทั้งหมดจะอยู่ใน `/opt/devops-server/public/downloads` และสามารถเข้าถึงได้จาก `http://172.16.48.29/downloads/`

---

## 8️⃣ ตั้งค่า Firewall (UFW) – **สำคัญ**

```bash
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 5000/tcp    # Docker Registry
sudo ufw allow 8080/tcp    # Registry UI
sudo ufw allow 4873/tcp    # Verdaccio
sudo ufw allow 3142/tcp    # Apt‑Cacher‑NG
sudo ufw allow 80/tcp      # Nginx (Web Server)
sudo ufw enable
```
ตรวจสอบสถานะ:
```bash
sudo ufw status
```

---

## 9️⃣ ตรวจสอบความสมบูรณ์ (Verification)

ใช้สคริปต์ `verify_setup.py` เพื่อเช็ค:
- Docker services อยู่ในสถานะ **healthy**
- NPM registry สามารถ `npm install` ได้เร็ว (< 5 s)
- Static files สามารถดาวน์โหลดจาก URL ได้

```bash
python verify_setup.py
```
ผลลัพธ์ควรแสดง `All checks passed!`

---

## 🔟 สรุปขั้นตอนสำหรับผู้เข้าแข่งขัน

1. ตั้งค่า **Docker registry** ของตนเอง:
   ```bash
   npm set registry http://172.16.48.29:4873
   docker pull 172.16.48.29:5000/node:18   # หรือ image ที่ต้องการ
   ```
2. ใช้ **Apt‑Cacher‑NG** เป็น proxy ของ apt:
   ```bash
   echo 'Acquire::http::Proxy "http://172.16.48.29:3142";' | sudo tee /etc/apt/apt.conf.d/01proxy
   sudo apt update && sudo apt install git
   ```
3. ดาวน์โหลด **software installers** จากเว็บ:
   ```bash
   wget http://172.16.48.29/downloads/git-installer.exe
   wget http://172.16.48.29/downloads/vscode-setup.exe
   ```
4. หากต้องการ **publish package** ของตนเองไปยัง Verdaccio:
   ```bash
   npm adduser --registry http://172.16.48.29:4873
   npm publish --registry http://172.16.48.29:4873
   ```

---

## 📌 หมายเหตุสำคัญ
- **Permission**: ทุกโฟลเดอร์ที่ Verdaccio ใช้ (`/opt/devops-server/verdaccio`) ต้องเป็น `uid 10001` และ `gid 65533` (หรือ `chown -R 10001:65533`)
- **Docker daemon** ต้องตั้งค่า `insecure-registries` เพื่อให้ `docker` สามารถ push/pull จาก `localhost:5000` ได้โดยไม่ต้อง TLS
  ```json
  {
    "insecure-registries": ["localhost:5000", "172.16.48.29:5000"]
  }
  ```
  แล้ว `sudo systemctl restart docker`
- **การอัปเดต**: หากต้องการเพิ่ม package หรือ image ใหม่ ให้รันสคริปต์ preload อีกครั้งหรือใช้ `docker pull` / `npm install` ตามปกติ

---

**เสร็จสิ้น!** ตอนนี้เซิร์ฟเวอร์พร้อมให้ทีมแข่งขันใช้งานได้เต็มที่ ทั้ง Docker images, NPM packages, และไฟล์ติดตั้งทั้งหมดพร้อมให้ดาวน์โหลด.

> หากต้องการแก้ไขหรือเพิ่มบริการอื่น ๆ สามารถแก้ไข `docker-compose.yml` แล้วรัน `docker compose up -d` อีกครั้ง.

---

*จัดทำโดยทีม DevOps Competition Support*
