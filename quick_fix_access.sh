#!/bin/bash
# Quick fix for access issue

echo "🔍 ตรวจสอบ nginx..."
docker ps | grep nginx || echo "❌ Nginx ไม่ทำงาน"

echo ""
echo "🔄 Restart nginx..."
cd /opt/devops-server
docker compose restart nginx

echo ""
echo "⏳ รอ 2 วินาที..."
sleep 2

echo ""
echo "🔍 ตรวจสอบ status..."
docker ps | grep nginx
ss -tlnp | grep :80

echo ""
echo "🧪 ทดสอบ..."
curl -I http://localhost/ipconfig/ 2>&1 | head -3

echo ""
echo "✅ เสร็จ!"
echo "🌐 ทดสอบที่: http://172.16.48.29/ipconfig/"

