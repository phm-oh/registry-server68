#!/bin/bash
# คำสั่งแก้ไขปัญหา Container ชื่อซ้ำ

# ลบ container เก่าที่ชื่อซ้ำ
echo "Removing old containers..."
docker rm -f apt-cacher-ng verdaccio registry nginx registry-ui 2>/dev/null

# เริ่ม services ใหม่
echo "Starting services..."
cd /opt/devops-server
docker compose up -d

# เช็คสถานะ
echo "Checking status..."
docker compose ps

echo ""
echo "=== Services Ready ==="
echo "Docker Registry: http://172.16.48.29:5000"
echo "Registry UI: http://172.16.48.29:8080"
echo "NPM Registry: http://172.16.48.29:4873"
echo "Apt Cache: http://172.16.48.29:3142"
echo "File Server: http://172.16.48.29"
