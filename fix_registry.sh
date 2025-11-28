#!/bin/bash
# Fix Docker Registry Configuration

echo "=== Fixing Docker Registry Configuration ==="
echo ""

# 1. หยุด services ก่อน
echo "Stopping services..."
cd /opt/devops-server
docker compose down

# 2. สร้าง registry config ที่อนุญาต anonymous push
echo "Creating registry config..."
mkdir -p /opt/devops-server/registry-config
cat > /opt/devops-server/registry-config/config.yml <<EOF
version: 0.1
log:
  fields:
    service: registry
storage:
  cache:
    blobdescriptor: inmemory
  filesystem:
    rootdirectory: /var/lib/registry
  delete:
    enabled: true
http:
  addr: :5000
  headers:
    X-Content-Type-Options: [nosniff]
    Access-Control-Allow-Origin: ['*']
    Access-Control-Allow-Methods: ['HEAD', 'GET', 'OPTIONS', 'DELETE', 'POST', 'PUT']
    Access-Control-Allow-Headers: ['Authorization', 'Accept', 'Content-Type']
    Access-Control-Max-Age: [1728000]
    Access-Control-Allow-Credentials: [true]
    Access-Control-Expose-Headers: ['Docker-Content-Digest']
health:
  storagedriver:
    enabled: true
    interval: 10s
    threshold: 3
EOF

# 3. อัพเดท docker-compose.yml ให้ใช้ config ใหม่
echo "Updating docker-compose.yml..."
cat > /opt/devops-server/docker-compose.yml <<EOF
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
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./public:/usr/share/nginx/html
EOF

# 4. ตั้งค่า Docker daemon ให้ใช้ insecure registry
echo "Configuring Docker daemon for insecure registry..."
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
  "insecure-registries": ["localhost:5000", "172.16.48.29:5000"]
}
EOF

# 5. Restart Docker daemon
echo "Restarting Docker daemon..."
sudo systemctl restart docker
sleep 3

# 6. เริ่ม services ใหม่
echo "Starting services..."
cd /opt/devops-server
docker compose up -d

# 7. รอให้ registry พร้อม
echo "Waiting for registry to be ready..."
sleep 5

# 8. ทดสอบ push
echo ""
echo "Testing registry push..."
docker pull busybox:latest
docker tag busybox:latest localhost:5000/busybox:latest
docker push localhost:5000/busybox:latest

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Registry is working correctly!"
    echo ""
    echo "You can now run: ./preload_docker_images.sh"
else
    echo ""
    echo "✗ Registry push still failing. Checking logs..."
    docker logs registry
fi
