#!/bin/bash
# Final fix for 504 timeout

cd /opt/devops-server

echo "🔄 Applying final fix..."

# 1. Update docker-compose.yml
echo "📝 Updating docker-compose.yml..."
sudo cp docker-compose.yml docker-compose.yml.backup.$(date +%Y%m%d_%H%M%S)
sudo sed -i '/^  nginx:/a\    network_mode: "host"' docker-compose.yml
sudo sed -i '/nginx:/,/volumes:/ { /ports:/d }' docker-compose.yml

# 2. Update nginx.conf to use 127.0.0.1
echo "📝 Updating nginx.conf..."
sudo cp nginx.conf nginx.conf.backup.$(date +%Y%m%d_%H%M%S)
sudo sed -i 's/172\.16\.48\.29:8081/127.0.0.1:8081/g' nginx.conf
sudo sed -i 's/172\.20\.0\.1:8081/127.0.0.1:8081/g' nginx.conf

# 3. Restart nginx
echo "🔄 Restarting nginx..."
docker compose stop nginx
docker compose up -d nginx

# Wait a bit
sleep 2

# 4. Test
echo "🧪 Testing..."
curl -X POST http://localhost/ipconfig/nat.php -d "nat=1" && echo "✅ Success!" || echo "❌ Still has issues"

echo ""
echo "✅ Done! Test at: http://172.16.48.29/ipconfig/"

