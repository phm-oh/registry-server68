#!/bin/bash
# สคริปต์ทดสอบการเข้าถึง Registry จากเครื่อง client

echo "=========================================="
echo "🧪 ทดสอบการเข้าถึง Registry Services"
echo "=========================================="

# ตั้งค่า IP ของ registry server
REGISTRY_IP_MAIN="172.16.48.28"
REGISTRY_IP_COMPETITION="10.10.10.10"

echo ""
echo "1️⃣  ทดสอบ Docker Registry (Port 5000):"
echo "   จาก IP หลัก ($REGISTRY_IP_MAIN):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_MAIN:5000/v2/

echo "   จาก IP วงผู้เข้าแข่งขัน ($REGISTRY_IP_COMPETITION):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_COMPETITION:5000/v2/

echo ""
echo "2️⃣  ทดสอบ Registry UI (Port 8080):"
echo "   จาก IP หลัก ($REGISTRY_IP_MAIN):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_MAIN:8080/

echo "   จาก IP วงผู้เข้าแข่งขัน ($REGISTRY_IP_COMPETITION):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_COMPETITION:8080/

echo ""
echo "3️⃣  ทดสอบ Verdaccio NPM Registry (Port 4873):"
echo "   จาก IP หลัก ($REGISTRY_IP_MAIN):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_MAIN:4873/

echo "   จาก IP วงผู้เข้าแข่งขัน ($REGISTRY_IP_COMPETITION):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_COMPETITION:4873/

echo ""
echo "4️⃣  ทดสอบ Apt-Cacher-NG (Port 3142):"
echo "   จาก IP หลัก ($REGISTRY_IP_MAIN):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_MAIN:3142/

echo "   จาก IP วงผู้เข้าแข่งขัน ($REGISTRY_IP_COMPETITION):"
curl -s -o /dev/null -w "   HTTP Status: %{http_code}\n" http://$REGISTRY_IP_COMPETITION:3142/

echo ""
echo "=========================================="
echo "📋 วิธีใช้งานจากเครื่อง Client:"
echo "=========================================="
echo ""
echo "🐳 Docker Registry:"
echo "   # ตั้งค่า insecure registry (ถ้ายังไม่ได้ตั้ง)"
echo "   # แก้ไข /etc/docker/daemon.json:"
echo "   {"
echo "     \"insecure-registries\": [\"$REGISTRY_IP_MAIN:5000\", \"$REGISTRY_IP_COMPETITION:5000\"]"
echo "   }"
echo "   sudo systemctl restart docker"
echo ""
echo "   # Pull image:"
echo "   docker pull $REGISTRY_IP_MAIN:5000/ชื่อ-image:tag"
echo "   # หรือ"
echo "   docker pull $REGISTRY_IP_COMPETITION:5000/ชื่อ-image:tag"
echo ""
echo "📦 NPM Registry (Verdaccio):"
echo "   npm config set registry http://$REGISTRY_IP_MAIN:4873"
echo "   # หรือ"
echo "   npm config set registry http://$REGISTRY_IP_COMPETITION:4873"
echo ""
echo "   npm install ชื่อ-package"
echo ""
echo "📥 Apt-Cacher-NG:"
echo "   # แก้ไข /etc/apt/apt.conf.d/01proxy:"
echo "   Acquire::http::Proxy \"http://$REGISTRY_IP_MAIN:3142\";"
echo "   # หรือ"
echo "   Acquire::http::Proxy \"http://$REGISTRY_IP_COMPETITION:3142\";"
echo ""
echo "   sudo apt update"
echo "   sudo apt install ชื่อ-package"
echo ""
echo "=========================================="

