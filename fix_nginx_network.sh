#!/bin/bash
# Fix nginx network to use host network mode

echo "🔄 แก้ไข docker-compose.yml..."

cd /opt/devops-server

# Backup
cp docker-compose.yml docker-compose.yml.backup.$(date +%Y%m%d_%H%M%S)

# Add network_mode: host to nginx service
sed -i '/nginx:/a\    network_mode: "host"' docker-compose.yml

# Or use this if the above doesn't work:
# sed -i '/^  nginx:/,/^$/ { /^  nginx:/a\    network_mode: "host"
# }' docker-compose.yml

echo "✅ แก้ไขเสร็จ"
echo ""
echo "📋 Restart nginx container:"
echo "   docker compose stop nginx"
echo "   docker compose up -d nginx"
echo ""
echo "หรือ restart ทั้งหมด:"
echo "   docker compose restart nginx"

