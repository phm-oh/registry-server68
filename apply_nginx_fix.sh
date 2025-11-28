#!/bin/bash
# Quick fix script - run on server

echo "🔄 Updating nginx config..."

# Backup
sudo cp /opt/devops-server/nginx.conf /opt/devops-server/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)

# Copy new config
sudo cp nginx.conf /opt/devops-server/nginx.conf
sudo chmod 644 /opt/devops-server/nginx.conf

# Test and reload
echo "🧪 Testing nginx config..."
docker exec nginx nginx -t && docker exec nginx nginx -s reload && echo "✅ Done!" || echo "❌ Error!"

