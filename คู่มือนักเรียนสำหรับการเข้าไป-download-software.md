# คู่มือนักเรียนสำหรับดาวน์โหลด Software และ Libraries

## วัตถุประสงค์
เพื่อให้นักเรียนสามารถดาวน์โหลด Software, VSCode Extensions และ Arduino Libraries ที่จำเป็นสำหรับการแข่งขันได้อย่างรวดเร็ว

---

## ข้อมูล File Server
- **IP Address**: `172.16.48.29`
- **URL**: `http://172.16.48.29/downloads/`

---

## วิธีเข้าถึง File Server

### วิธีที่ 1: ใช้ Web Browser

1. เปิด Web Browser (Chrome, Firefox, Edge)
2. พิมพ์ URL: `http://172.16.48.29/downloads/`
3. คลิกที่ไฟล์ที่ต้องการดาวน์โหลด

### วิธีที่ 2: ใช้ Command Line

**สำหรับ Linux/Ubuntu:**
```bash
# ดาวน์โหลดไฟล์เดี่ยว
wget http://172.16.48.29/downloads/git-installer.exe

# ดาวน์โหลดหลายไฟล์
wget http://172.16.48.29/downloads/git-installer.exe
wget http://172.16.48.29/downloads/vscode-setup.exe
```

**สำหรับ Windows (PowerShell):**
```powershell
# ดาวน์โหลดไฟล์
Invoke-WebRequest -Uri "http://172.16.48.29/downloads/git-installer.exe" -OutFile "git-installer.exe"
```

---

## รายการไฟล์ที่มีให้ดาวน์โหลด

### 📦 Windows Software

#### 1. Git for Windows
- **ไฟล์**: `git-installer.exe`
- **ขนาด**: ~69 MB
- **URL**: `http://172.16.48.29/downloads/git-installer.exe`
- **วิธีติดตั้ง**: Double-click และทำตาม wizard

#### 2. Node.js LTS (v20)
- **ไฟล์**: `node-v20-installer.msi`
- **ขนาด**: ~26 MB
- **URL**: `http://172.16.48.29/downloads/node-v20-installer.msi`
- **วิธีติดตั้ง**: Double-click และทำตาม wizard

#### 3. Node.js Latest (v23)
- **ไฟล์**: `node-v23-installer.msi`
- **ขนาด**: ~31 MB
- **URL**: `http://172.16.48.29/downloads/node-v23-installer.msi`
- **วิธีติดตั้ง**: Double-click และทำตาม wizard

#### 4. Visual Studio Code
- **ไฟล์**: `vscode-setup.exe`
- **ขนาด**: ~115 MB
- **URL**: `http://172.16.48.29/downloads/vscode-setup.exe`
- **วิธีติดตั้ง**: Double-click และทำตาม wizard

#### 5. Python 3.12
- **ไฟล์**: `python-installer.exe`
- **ขนาด**: ~27 MB
- **URL**: `http://172.16.48.29/downloads/python-installer.exe`
- **วิธีติดตั้ง**: Double-click และเลือก "Add Python to PATH"

---

### 🔌 VSCode Extensions

Extensions อยู่ในโฟลเดอร์ `vscode-extensions/`

#### 1. Vue Language Features (Volar)
- **ไฟล์**: `vscode-extensions/vue.volar.vsix`
- **URL**: `http://172.16.48.29/downloads/vscode-extensions/vue.volar.vsix`

#### 2. ESLint
- **ไฟล์**: `vscode-extensions/dbaeumer.vscode-eslint.vsix`
- **URL**: `http://172.16.48.29/downloads/vscode-extensions/dbaeumer.vscode-eslint.vsix`

#### 3. Prettier
- **ไฟล์**: `vscode-extensions/esbenp.prettier-vscode.vsix`
- **URL**: `http://172.16.48.29/downloads/vscode-extensions/esbenp.prettier-vscode.vsix`

#### 4. Tailwind CSS IntelliSense
- **ไฟล์**: `vscode-extensions/bradlc.vscode-tailwindcss.vsix`
- **URL**: `http://172.16.48.29/downloads/vscode-extensions/bradlc.vscode-tailwindcss.vsix`

**วิธีติดตั้ง VSCode Extensions:**

**วิธีที่ 1: ใช้ Command Line**
```bash
code --install-extension vue.volar.vsix
code --install-extension dbaeumer.vscode-eslint.vsix
code --install-extension esbenp.prettier-vscode.vsix
code --install-extension bradlc.vscode-tailwindcss.vsix
```

**วิธีที่ 2: ใช้ VSCode UI**
1. เปิด VSCode
2. กด `Ctrl+Shift+X` (Windows/Linux) หรือ `Cmd+Shift+X` (Mac)
3. คลิกที่ไอคอน `...` (More Actions)
4. เลือก "Install from VSIX..."
5. เลือกไฟล์ `.vsix` ที่ดาวน์โหลดมา

---

### 🤖 Arduino/IoT Libraries

Libraries อยู่ในโฟลเดอร์ `arduino-libraries/`

#### 1. PubSubClient (MQTT Library)
- **ไฟล์**: `arduino-libraries/PubSubClient.zip`
- **URL**: `http://172.16.48.29/downloads/arduino-libraries/PubSubClient.zip`
- **คำอธิบาย**: ใช้สำหรับการสื่อสารผ่าน MQTT Protocol

#### 2. ArduinoJson
- **ไฟล์**: `arduino-libraries/ArduinoJson.zip`
- **URL**: `http://172.16.48.29/downloads/arduino-libraries/ArduinoJson.zip`
- **คำอธิบาย**: ใช้สำหรับ parse และสร้าง JSON

#### 3. Adafruit BMP280
- **ไฟล์**: `arduino-libraries/Adafruit_BMP280.zip`
- **URL**: `http://172.16.48.29/downloads/arduino-libraries/Adafruit_BMP280.zip`
- **คำอธิบาย**: Library สำหรับ BMP280 Sensor (อุณหภูมิ/ความกดอากาศ)

#### 4. DHT Sensor Library
- **ไฟล์**: `arduino-libraries/DHT_sensor_library.zip`
- **URL**: `http://172.16.48.29/downloads/arduino-libraries/DHT_sensor_library.zip`
- **คำอธิบาย**: Library สำหรับ DHT11/DHT22 Sensor (อุณหภูมิ/ความชื้น)

#### 5. WiFiManager
- **ไฟล์**: `arduino-libraries/WiFiManager.zip`
- **URL**: `http://172.16.48.29/downloads/arduino-libraries/WiFiManager.zip`
- **คำอธิบาย**: ใช้สำหรับจัดการ WiFi Configuration

**วิธีติดตั้ง Arduino Libraries:**

**วิธีที่ 1: ใช้ Arduino IDE**
1. เปิด Arduino IDE
2. ไปที่ `Sketch` → `Include Library` → `Add .ZIP Library...`
3. เลือกไฟล์ `.zip` ที่ดาวน์โหลดมา
4. คลิก `Open`

**วิธีที่ 2: Manual Installation**
1. Extract ไฟล์ `.zip`
2. Copy โฟลเดอร์ไปที่ `Documents/Arduino/libraries/`
3. Restart Arduino IDE

---

## ตัวอย่างการดาวน์โหลดและติดตั้ง

### สำหรับ Windows

```powershell
# สร้างโฟลเดอร์สำหรับเก็บไฟล์
mkdir C:\Downloads\Competition
cd C:\Downloads\Competition

# ดาวน์โหลด Git
Invoke-WebRequest -Uri "http://172.16.48.29/downloads/git-installer.exe" -OutFile "git-installer.exe"

# ดาวน์โหลด Node.js
Invoke-WebRequest -Uri "http://172.16.48.29/downloads/node-v20-installer.msi" -OutFile "node-installer.msi"

# ดาวน์โหลด VSCode
Invoke-WebRequest -Uri "http://172.16.48.29/downloads/vscode-setup.exe" -OutFile "vscode-setup.exe"

# ติดตั้งทีละตัว
.\git-installer.exe
.\node-installer.msi
.\vscode-setup.exe
```

### สำหรับ Linux/Ubuntu

```bash
# สร้างโฟลเดอร์สำหรับเก็บไฟล์
mkdir -p ~/Downloads/Competition
cd ~/Downloads/Competition

# ดาวน์โหลด VSCode Extensions
wget http://172.16.48.29/downloads/vscode-extensions/vue.volar.vsix
wget http://172.16.48.29/downloads/vscode-extensions/dbaeumer.vscode-eslint.vsix
wget http://172.16.48.29/downloads/vscode-extensions/esbenp.prettier-vscode.vsix

# ติดตั้ง Extensions
code --install-extension vue.volar.vsix
code --install-extension dbaeumer.vscode-eslint.vsix
code --install-extension esbenp.prettier-vscode.vsix
```

---

## การแก้ปัญหา

### ปัญหา: ไม่สามารถเข้าถึง File Server

**วิธีแก้**:
1. ตรวจสอบการเชื่อมต่อเครือข่าย
2. Ping ไปที่ File Server: `ping 172.16.48.29`
3. ลองเปิด URL ในเบราว์เซอร์: `http://172.16.48.29/downloads/`

### ปัญหา: ดาวน์โหลดช้า

**วิธีแก้**:
1. ตรวจสอบการเชื่อมต่อเครือข่าย
2. ลองดาวน์โหลดไฟล์เล็กๆ ก่อน (เช่น Extensions)
3. ติดต่อกรรมการหากปัญหายังคงอยู่

### ปัญหา: ไฟล์ดาวน์โหลดไม่สมบูรณ์

**วิธีแก้**:
1. ลบไฟล์เก่าทิ้ง
2. ดาวน์โหลดใหม่อีกครั้ง
3. ตรวจสอบขนาดไฟล์ว่าตรงกับที่ระบุหรือไม่

---

## เคล็ดลับ

### 1. ดาวน์โหลดล่วงหน้า
ควรดาวน์โหลดไฟล์ที่จำเป็นทั้งหมดก่อนเริ่มการแข่งขัน

### 2. เก็บไฟล์ไว้ใน USB
สำรองไฟล์ที่ดาวน์โหลดไว้ใน USB เผื่อต้องใช้ในเครื่องอื่น

### 3. ตรวจสอบ Version
ตรวจสอบว่าติดตั้ง Software เวอร์ชันที่ถูกต้องตามที่โจทย์กำหนด

---

## สรุปขั้นตอนการเตรียมตัว

1. เข้าเว็บ: `http://172.16.48.29/downloads/`
2. ดาวน์โหลด Software ที่จำเป็น (Git, Node.js, VSCode)
3. ดาวน์โหลด VSCode Extensions ที่ต้องใช้
4. ดาวน์โหลด Arduino Libraries (ถ้าทำโจทย์ IoT)
5. ติดตั้ง Software ทั้งหมด
6. ติดตั้ง Extensions และ Libraries
7. ทดสอบว่าทุกอย่างทำงานถูกต้อง

---

## หมายเหตุ

- File Server นี้ใช้สำหรับการแข่งขันเท่านั้น
- ไฟล์ทั้งหมดเป็น Official Releases จากแหล่งที่เชื่อถือได้
- หากมีปัญหาให้ติดต่อกรรมการทันที
- ห้ามดาวน์โหลดไฟล์เพื่อนำไปใช้นอกการแข่งขัน
