#!/bin/bash
# Script สำหรับ Preload NPM Packages (แบบแสดงความคืบหน้า)
# ตามรายการใน todo.md ข้อ 4.2

echo "=== Starting NPM Packages Preload ==="
echo ""

# สร้างโฟลเดอร์ชั่วคราว
TEMP_DIR="/tmp/npm-preload-$$"
mkdir -p $TEMP_DIR
cd $TEMP_DIR

# สร้าง package.json
cat > package.json <<EOF
{
  "name": "preload-cache",
  "version": "1.0.0",
  "description": "Temporary project to preload npm packages",
  "private": true
}
EOF

# ตั้งค่า registry ไปที่ verdaccio
npm set registry http://localhost:4873

echo "Installing packages one by one to show progress..."
echo ""

# Backend packages
BACKEND_PACKAGES=(
    "express"
    "cors"
    "dotenv"
    "jsonwebtoken"
    "express-validator"
    "multer"
    "nodemon"
    "bcrypt"
    "mongoose"
    "sequelize"
    "mysql2"
    "pg"
    "body-parser"
    "helmet"
    "morgan"
)

# Frontend packages
FRONTEND_PACKAGES=(
    "vue"
    "vue-router"
    "pinia"
    "axios"
    "vuetify"
    "vite-plugin-vuetify"
    "nuxt"
    "tailwindcss"
    "@vitejs/plugin-vue"
    "vite"
)

# Dev tools
DEV_PACKAGES=(
    "eslint"
    "prettier"
    "@typescript-eslint/eslint-plugin"
    "@typescript-eslint/parser"
    "typescript"
    "vitest"
    "@vue/test-utils"
)

# Additional packages
EXTRA_PACKAGES=(
    "lodash"
    "moment"
    "dayjs"
    "uuid"
    "validator"
    "socket.io"
    "socket.io-client"
    "@vueuse/core"
    "chart.js"
    "vue-chartjs"
)

# รวม packages ทั้งหมด
ALL_PACKAGES=("${BACKEND_PACKAGES[@]}" "${FRONTEND_PACKAGES[@]}" "${DEV_PACKAGES[@]}" "${EXTRA_PACKAGES[@]}")
TOTAL=${#ALL_PACKAGES[@]}
CURRENT=0
FAILED=()

echo "Total packages to install: $TOTAL"
echo ""

# ติดตั้งทีละ package
for PACKAGE in "${ALL_PACKAGES[@]}"; do
    CURRENT=$((CURRENT + 1))
    echo "[$CURRENT/$TOTAL] Installing $PACKAGE..."
    
    # ติดตั้งและแสดงเฉพาะ error
    npm install --save "$PACKAGE" --loglevel=error 2>&1 | grep -E "ERR|WARN|installed"
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
        FAILED+=("$PACKAGE")
    fi
    echo ""
done

echo ""
echo "=== NPM Packages Preload Complete ==="
echo ""
echo "Successfully installed: $((TOTAL - ${#FAILED[@]}))/$TOTAL packages"

if [ ${#FAILED[@]} -gt 0 ]; then
    echo ""
    echo "Failed packages:"
    for PKG in "${FAILED[@]}"; do
        echo "  - $PKG"
    done
fi

echo ""
echo "Cleaning up temporary directory..."
cd /
rm -rf $TEMP_DIR

echo ""
echo "Packages are now cached in Verdaccio!"
echo "You can verify by visiting: http://localhost:4873"
echo ""
echo "Users can now use:"
echo "  npm set registry http://172.16.48.29:4873"
echo "  npm install <package-name>"
