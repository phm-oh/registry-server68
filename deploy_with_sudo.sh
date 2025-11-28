#!/bin/bash
# Script to deploy UI files with sudo (run this on the server)

echo "Deploying UI files..."

# Move the new UI file
if [ -f /opt/devops-server/public/ipconfig_new.html ]; then
    sudo mv /opt/devops-server/public/ipconfig_new.html /opt/devops-server/public/ipconfig/index.html
    sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
    echo "✅ UI file deployed"
elif [ -f /tmp/ipconfig_ui_new.html ]; then
    sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html
    sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
    echo "✅ UI file deployed from /tmp"
else
    echo "⚠️  New UI file not found. Please upload it first."
fi

# Set API file permissions
sudo chmod 755 /opt/devops-server/public/api/*.php
sudo chown -R dev:dev /opt/devops-server/public/api

echo "✅ Deployment complete!"
echo "🌐 Access UI at: http://172.16.48.29/ipconfig/"

