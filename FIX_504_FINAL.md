# แก้ปัญหา 504 Gateway Timeout - วิธีสุดท้าย

## ปัญหา
- nginx container ไม่สามารถเข้าถึง PHP server ที่รันบน host (172.16.48.29:8081)
- nginx อยู่ใน Docker network แต่ PHP server รันบน host

## วิธีแก้: เปลี่ยน nginx ให้ใช้ host network

### วิธีที่ 1: แก้ไข docker-compose.yml

```bash
cd /opt/devops-server

# Backup
cp docker-compose.yml docker-compose.yml.backup

# แก้ไข nginx service
sudo nano docker-compose.yml
```

เพิ่ม `network_mode: "host"` ใต้ `nginx:`:

```yaml
  nginx:
    image: nginx:alpine
    container_name: nginx
    restart: always
    network_mode: "host"  # เพิ่มบรรทัดนี้
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./public:/usr/share/nginx/html
```

**หมายเหตุ:** เมื่อใช้ `network_mode: "host"` แล้ว ไม่ต้องระบุ `ports:` เพราะจะใช้ port ของ host โดยตรง

### วิธีที่ 2: ใช้คำสั่ง sed

```bash
cd /opt/devops-server
sudo sed -i '/^  nginx:/a\    network_mode: "host"' docker-compose.yml
```

### วิธีที่ 3: ใช้คำสั่งนี้ทั้งหมด

```bash
cd /opt/devops-server
sudo bash << 'EOF'
# Backup
cp docker-compose.yml docker-compose.yml.backup.$(date +%Y%m%d_%H%M%S)

# Create new docker-compose with host network for nginx
cat > docker-compose.yml.new << 'COMPOSE'
services:
  registry:
    image: registry:2
    container_name: registry
    restart: always
    ports:
      - "5000:5000"
    volumes:
      - ./registry-data:/var/lib/registry
      - ./registry-config/config.yml:/etc/docker/registry/config.yml
    environment:
      - REGISTRY_STORAGE_DELETE_ENABLED=true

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
    network_mode: "host"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./public:/usr/share/nginx/html
COMPOSE

mv docker-compose.yml.new docker-compose.yml
EOF

# Restart nginx
docker compose stop nginx
docker compose up -d nginx
```

### หลังจากแก้ไขแล้ว

1. **อัปเดต nginx.conf ให้ใช้ 127.0.0.1 แทน 172.16.48.29:**
```bash
sudo sed -i 's/172.16.48.29:8081/127.0.0.1:8081/g' /opt/devops-server/nginx.conf
docker exec nginx nginx -s reload
```

2. **ทดสอบ:**
```bash
curl -X POST http://localhost/ipconfig/nat.php -d "nat=1"
```

ควรได้ "OK" แล้ว!

## หมายเหตุ
- เมื่อใช้ `network_mode: "host"` nginx จะใช้ network ของ host โดยตรง
- สามารถเข้าถึง 127.0.0.1:8081 ได้เลย
- ไม่ต้องใช้ gateway IP หรือ host IP อีกต่อไป

