#!/bin/bash
# Script สำหรับดาวน์โหลดและ Preload Docker Images
# ตามรายการใน todo.md ข้อ 4.1

echo "=== Starting Docker Images Preload ==="
echo "This will take a while, please be patient..."
echo ""

# สร้าง array ของ images ทั้งหมด
IMAGES=(
    # Runtime
    "node:18"
    "node:20"
    "node:latest"
    
    # Databases
    "mysql:latest"
    "mysql:8"
    "mariadb:latest"
    "mariadb:11"
    "postgres:latest"
    "postgres:16"
    "mongo:latest"
    "mongo:7"
    
    # Web Servers
    "httpd:latest"
    "httpd:2.4"
    "nginx:latest"
    "nginx:alpine"
    
    # DevOps Tools
    "docker:dind"
    "docker:latest"
    "gitlab/gitlab-ce:latest"
    "gitlab/gitlab-runner:latest"
    "jenkins/jenkins:lts"
    "registry:2"
    
    # Monitoring
    "grafana/grafana:latest"
    "prom/prometheus:latest"
    "gcr.io/cadvisor/cadvisor:latest"
    
    # IoT/MQTT
    "eclipse-mosquitto:latest"
    "eclipse-mosquitto:2"
    "emqx/emqx:latest"
    "nodered/node-red:latest"
    
    # Utils
    "curlimages/curl:latest"
    "busybox:latest"
    "phpmyadmin/phpmyadmin:latest"
    
    # Additional useful images
    "redis:latest"
    "redis:alpine"
    "rabbitmq:latest"
    "rabbitmq:management"
    "python:3.11"
    "python:3.12"
    "alpine:latest"
    "ubuntu:latest"
    "ubuntu:24.04"
)

# นับจำนวน images
TOTAL=${#IMAGES[@]}
CURRENT=0

# Pull แต่ละ image
for IMAGE in "${IMAGES[@]}"; do
    CURRENT=$((CURRENT + 1))
    echo "[$CURRENT/$TOTAL] Pulling $IMAGE..."
    docker pull $IMAGE
    
    if [ $? -eq 0 ]; then
        # Tag และ push ไปที่ local registry
        LOCAL_IMAGE="localhost:5000/$IMAGE"
        echo "  → Tagging as $LOCAL_IMAGE"
        docker tag $IMAGE $LOCAL_IMAGE
        
        echo "  → Pushing to local registry..."
        docker push $LOCAL_IMAGE
        
        if [ $? -eq 0 ]; then
            echo "  ✓ Success"
        else
            echo "  ✗ Failed to push $IMAGE"
        fi
    else
        echo "  ✗ Failed to pull $IMAGE"
    fi
    echo ""
done

echo ""
echo "=== Docker Images Preload Complete ==="
echo "Total images processed: $TOTAL"
echo ""
echo "You can verify by running:"
echo "  curl http://localhost:5000/v2/_catalog"
