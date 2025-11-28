#!/bin/bash
# Master Script - รันทุกอย่างพร้อมกัน
# สำหรับ Preload ข้อมูลทั้งหมดสำหรับการแข่งขัน DevOps

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   DevOps Competition - Complete Preload Script            ║"
echo "║   Server: 172.16.48.29                                     ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# เช็คว่า Docker services ทำงานอยู่หรือไม่
echo "Checking Docker services..."
cd /opt/devops-server
docker compose ps | grep -q "Up"
if [ $? -ne 0 ]; then
    echo "⚠ Warning: Some Docker services are not running!"
    echo "Starting services..."
    docker compose up -d
    sleep 5
fi

echo "✓ Docker services are running"
echo ""

# ขอ confirmation จาก user
echo "This script will:"
echo "  1. Download and cache ~30 Docker images (~10-15 GB)"
echo "  2. Install and cache ~50 NPM packages (~500 MB)"
echo "  3. Download static files (Git, Node.js, VSCode, etc.) (~2 GB)"
echo ""
echo "Total estimated download: ~15-20 GB"
echo "Estimated time: 30-60 minutes (depending on internet speed)"
echo ""
read -p "Do you want to continue? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 1
fi

# สร้าง log directory
LOG_DIR="/opt/devops-server/preload-logs"
mkdir -p $LOG_DIR
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "STEP 1/3: Preloading Docker Images"
echo "═══════════════════════════════════════════════════════════"
bash /opt/devops-server/preload_docker_images.sh 2>&1 | tee $LOG_DIR/docker_$TIMESTAMP.log

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "STEP 2/3: Preloading NPM Packages"
echo "═══════════════════════════════════════════════════════════"
bash /opt/devops-server/preload_npm_packages.sh 2>&1 | tee $LOG_DIR/npm_$TIMESTAMP.log

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "STEP 3/3: Downloading Static Files"
echo "═══════════════════════════════════════════════════════════"
bash /opt/devops-server/preload_static_files.sh 2>&1 | tee $LOG_DIR/static_$TIMESTAMP.log

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              PRELOAD COMPLETE!                             ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Summary:"
echo "  ✓ Docker Registry: http://172.16.48.29:5000"
echo "  ✓ Registry UI: http://172.16.48.29:8080"
echo "  ✓ NPM Registry: http://172.16.48.29:4873"
echo "  ✓ Apt Cache: http://172.16.48.29:3142"
echo "  ✓ File Server: http://172.16.48.29/downloads/"
echo ""
echo "Logs saved to: $LOG_DIR"
echo ""
echo "Verification commands:"
echo "  curl http://localhost:5000/v2/_catalog"
echo "  curl http://localhost:4873"
echo "  ls -lh /opt/devops-server/public/downloads/"
echo ""
