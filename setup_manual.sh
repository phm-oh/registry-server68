#!/bin/bash
# Manual setup script for DevOps Server
# Run this script on the server (172.16.48.29)

echo "=== DevOps Server Setup ==="

# 1. Create directory structure
echo "Creating directories..."
sudo mkdir -p /opt/devops-server/verdaccio
sudo mkdir -p /opt/devops-server/public/downloads
sudo chown -R $USER:$USER /opt/devops-server

# 2. Copy config files (you need to upload them first)
echo "Please upload these files to /opt/devops-server:"
echo "  - docker-compose.yml"
echo "  - nginx.conf"
echo "  - verdaccio-config.yaml (rename to verdaccio/config.yaml)"

# 3. Install Docker if not installed
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
fi

# 4. Start services
echo "Starting Docker services..."
cd /opt/devops-server
docker compose up -d

# 5. Check status
echo "Checking service status..."
docker compose ps

echo "=== Setup Complete ==="
echo "Services available at:"
echo "  - Docker Registry: http://172.16.48.29:5000"
echo "  - Registry UI: http://172.16.48.29:8080"
echo "  - NPM Registry: http://172.16.48.29:4873"
echo "  - Apt Cache: http://172.16.48.29:3142"
echo "  - File Server: http://172.16.48.29"
