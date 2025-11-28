#!/bin/bash
# Script สำหรับดาวน์โหลด Static Files
# ตามรายการใน todo.md ข้อ 4.3

echo "=== Starting Static Files Download ==="
echo ""

# สร้างโฟลเดอร์สำหรับเก็บไฟล์
DOWNLOAD_DIR="/opt/devops-server/public/downloads"
mkdir -p $DOWNLOAD_DIR
cd $DOWNLOAD_DIR

echo "Downloading Windows Software..."

# Git for Windows
echo "  → Git for Windows..."
wget -O git-installer.exe "https://github.com/git-for-windows/git/releases/download/v2.47.1.windows.1/Git-2.47.1-64-bit.exe" 2>&1 | grep -E "saved|failed"

# Node.js
echo "  → Node.js LTS (v20)..."
wget -O node-v20-installer.msi "https://nodejs.org/dist/v20.18.1/node-v20.18.1-x64.msi" 2>&1 | grep -E "saved|failed"

echo "  → Node.js Latest (v23)..."
wget -O node-v23-installer.msi "https://nodejs.org/dist/v23.3.0/node-v23.3.0-x64.msi" 2>&1 | grep -E "saved|failed"

# VSCode
echo "  → Visual Studio Code..."
wget -O vscode-setup.exe "https://code.visualstudio.com/sha/download?build=stable&os=win32-x64-user" 2>&1 | grep -E "saved|failed"

# Python
echo "  → Python 3.12..."
wget -O python-installer.exe "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe" 2>&1 | grep -E "saved|failed"

echo ""
echo "Downloading VSCode Extensions..."
mkdir -p vscode-extensions
cd vscode-extensions

# Vue 3 Extension
echo "  → Vue Language Features (Volar)..."
wget "https://marketplace.visualstudio.com/_apis/public/gallery/publishers/Vue/vsextensions/volar/2.1.10/vspackage" -O vue.volar.vsix 2>&1 | grep -E "saved|failed"

# ESLint
echo "  → ESLint..."
wget "https://marketplace.visualstudio.com/_apis/public/gallery/publishers/dbaeumer/vsextensions/vscode-eslint/3.0.13/vspackage" -O dbaeumer.vscode-eslint.vsix 2>&1 | grep -E "saved|failed"

# Prettier
echo "  → Prettier..."
wget "https://marketplace.visualstudio.com/_apis/public/gallery/publishers/esbenp/vsextensions/prettier-vscode/11.0.0/vspackage" -O esbenp.prettier-vscode.vsix 2>&1 | grep -E "saved|failed"

# Tailwind CSS
echo "  → Tailwind CSS IntelliSense..."
wget "https://marketplace.visualstudio.com/_apis/public/gallery/publishers/bradlc/vsextensions/vscode-tailwindcss/0.13.56/vspackage" -O bradlc.vscode-tailwindcss.vsix 2>&1 | grep -E "saved|failed"

cd ..

echo ""
echo "Downloading Arduino/IoT Libraries..."
mkdir -p arduino-libraries
cd arduino-libraries

# PubSubClient (MQTT)
echo "  → PubSubClient..."
wget "https://github.com/knolleary/pubsubclient/archive/refs/tags/v2.8.zip" -O PubSubClient.zip 2>&1 | grep -E "saved|failed"

# ArduinoJson
echo "  → ArduinoJson..."
wget "https://github.com/bblanchon/ArduinoJson/releases/download/v7.2.1/ArduinoJson-v7.2.1.zip" -O ArduinoJson.zip 2>&1 | grep -E "saved|failed"

# Adafruit BMP280
echo "  → Adafruit BMP280..."
wget "https://github.com/adafruit/Adafruit_BMP280_Library/archive/refs/tags/2.6.8.zip" -O Adafruit_BMP280.zip 2>&1 | grep -E "saved|failed"

# DHT Sensor Library
echo "  → DHT Sensor Library..."
wget "https://github.com/adafruit/DHT-sensor-library/archive/refs/tags/1.4.6.zip" -O DHT_sensor_library.zip 2>&1 | grep -E "saved|failed"

# WiFi Manager
echo "  → WiFiManager..."
wget "https://github.com/tzapu/WiFiManager/archive/refs/tags/v2.0.17.zip" -O WiFiManager.zip 2>&1 | grep -E "saved|failed"

cd ..

echo ""
echo "Creating README file..."
cat > README.txt <<EOF
=== DevOps Competition - Software Downloads ===

This directory contains offline installers and libraries for the competition.

Windows Software:
- git-installer.exe: Git for Windows
- node-v20-installer.msi: Node.js LTS v20
- node-v23-installer.msi: Node.js Latest v23
- vscode-setup.exe: Visual Studio Code
- python-installer.exe: Python 3.12

VSCode Extensions (vscode-extensions/):
- vue.volar.vsix: Vue Language Features
- dbaeumer.vscode-eslint.vsix: ESLint
- esbenp.prettier-vscode.vsix: Prettier
- bradlc.vscode-tailwindcss.vsix: Tailwind CSS IntelliSense

Arduino/IoT Libraries (arduino-libraries/):
- PubSubClient.zip: MQTT Library
- ArduinoJson.zip: JSON Library
- Adafruit_BMP280.zip: BMP280 Sensor
- DHT_sensor_library.zip: DHT Sensor
- WiFiManager.zip: WiFi Configuration

Installation:
- Windows: Double-click .exe or .msi files
- VSCode Extensions: Install via Extensions panel or command line
- Arduino Libraries: Extract to Arduino/libraries folder

Access via: http://172.16.48.29/downloads/
EOF

echo ""
echo "=== Static Files Download Complete ==="
echo ""
echo "Files saved to: $DOWNLOAD_DIR"
echo "Total size:"
du -sh $DOWNLOAD_DIR
echo ""
echo "Access via: http://172.16.48.29/downloads/"
