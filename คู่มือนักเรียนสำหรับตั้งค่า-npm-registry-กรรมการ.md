# คู่มือนักเรียนสำหรับตั้งค่าใช้งาน NPM Registry

## วัตถุประสงค์
เพื่อให้นักเรียนสามารถติดตั้ง NPM Packages จาก NPM Registry Server กลางได้อย่างรวดเร็วโดยไม่ต้องเชื่อมต่อ Internet

---

## ข้อมูล NPM Registry Server
- **IP Address**: `172.16.48.29`
- **Port**: `4873`
- **Web UI**: `http://172.16.48.29:4873`

---

## ขั้นตอนการตั้งค่า

### 1. ตั้งค่า NPM Registry

```bash
npm set registry http://172.16.48.29:4873
```

### 2. ตรวจสอบการตั้งค่า

```bash
npm config get registry
```

**ผลลัพธ์ที่ถูกต้อง:**
```
http://172.16.48.29:4873/
```

### 3. ทดสอบการติดตั้ง Package

```bash
# ทดสอบติดตั้ง express
npm install express

# ทดสอบติดตั้ง vue
npm install vue
```

---

## วิธีใช้งาน

### ติดตั้ง Package

```bash
# ติดตั้ง package เดี่ยว
npm install express

# ติดตั้งหลาย packages พร้อมกัน
npm install express cors dotenv

# ติดตั้งเป็น dev dependency
npm install --save-dev eslint prettier

# ติดตั้ง package แบบ global
npm install -g nodemon
```

### สร้าง Project ใหม่

```bash
# สร้าง package.json
npm init -y

# ติดตั้ง dependencies
npm install express cors dotenv
npm install --save-dev nodemon

# รัน project
npm run dev
```

---

## การตั้งค่ากลับเป็นค่าเริ่มต้น

### วิธีที่ 1: ตั้งค่ากลับเป็น npmjs.org

```bash
npm set registry https://registry.npmjs.org
```

### วิธีที่ 2: ลบการตั้งค่า Registry

```bash
npm config delete registry
```

### วิธีที่ 3: ใช้ Registry เฉพาะคำสั่ง (ไม่เปลี่ยนค่าถาวร)

```bash
# ใช้ Registry กลางเฉพาะคำสั่งนี้
npm install express --registry http://172.16.48.29:4873

# ใช้ npmjs.org เฉพาะคำสั่งนี้
npm install express --registry https://registry.npmjs.org
```

### ตรวจสอบการตั้งค่าปัจจุบัน

```bash
# ดู registry ปัจจุบัน
npm config get registry

# ดูการตั้งค่าทั้งหมด
npm config list
```

---

## รายการ Packages ที่มีใน Registry

### Backend Packages
- `express` - Web framework
- `cors` - CORS middleware
- `dotenv` - Environment variables
- `jsonwebtoken` - JWT authentication
- `express-validator` - Input validation
- `multer` - File upload
- `nodemon` - Auto-restart server
- `bcrypt` - Password hashing
- `mongoose` - MongoDB ODM
- `sequelize` - SQL ORM
- `mysql2` - MySQL driver
- `pg` - PostgreSQL driver

### Frontend Packages (Vue Ecosystem)
- `vue` - Vue.js framework
- `vue-router` - Vue routing
- `pinia` - State management
- `axios` - HTTP client
- `vuetify` - UI components
- `vite-plugin-vuetify` - Vuetify plugin
- `nuxt` - Vue framework
- `tailwindcss` - CSS framework
- `@vitejs/plugin-vue` - Vite plugin
- `vite` - Build tool

### Development Tools
- `eslint` - Code linting
- `prettier` - Code formatting
- `typescript` - TypeScript
- `vitest` - Testing framework
- `@vue/test-utils` - Vue testing

### Utility Packages
- `lodash` - Utility functions
- `moment` / `dayjs` - Date/time manipulation
- `uuid` - UUID generator
- `validator` - String validation
- `socket.io` - WebSocket
- `chart.js` - Charts

---

## ตัวอย่างการใช้งาน

### สร้าง Express API Server

```bash
# สร้าง project
mkdir my-api
cd my-api
npm init -y

# ตั้งค่า registry
npm set registry http://172.16.48.29:4873

# ติดตั้ง dependencies
npm install express cors dotenv
npm install --save-dev nodemon

# สร้างไฟล์ server.js และรัน
npm run dev
```

### สร้าง Vue 3 Project

```bash
# สร้าง project ด้วย Vite
npm create vite@latest my-vue-app -- --template vue

cd my-vue-app

# ตั้งค่า registry
npm set registry http://172.16.48.29:4873

# ติดตั้ง dependencies
npm install

# ติดตั้ง packages เพิ่มเติม
npm install vue-router pinia axios

# รัน dev server
npm run dev
```

---

## การแก้ปัญหา

### ปัญหา: "ECONNREFUSED" หรือ "connection refused"

**สาเหตุ**: เชื่อมต่อ NPM Registry Server ไม่ได้

**วิธีแก้**:
1. ตรวจสอบการเชื่อมต่อเครือข่าย
2. Ping ไปที่ Registry Server: `ping 172.16.48.29`
3. ตรวจสอบว่าตั้งค่า registry ถูกต้อง: `npm config get registry`
4. ลองเข้า Web UI: `http://172.16.48.29:4873`

### ปัญหา: "404 Not Found" - Package ไม่พบ

**สาเหตุ**: Package ที่ต้องการยังไม่มีใน Registry

**วิธีแก้**:
1. ตรวจสอบชื่อ package ว่าสะกดถูกต้อง
2. ดูรายการ packages ที่มีในคู่มือ
3. ติดต่อกรรมการเพื่อขอเพิ่ม package

### ปัญหา: ติดตั้งช้ามาก

**สาเหตุ**: Package ยังไม่ถูก cache หรือเครือข่ายช้า

**วิธีแก้**:
1. รอให้ติดตั้งเสร็จ (ครั้งแรกอาจช้า)
2. ครั้งต่อไปจะเร็วขึ้นเพราะถูก cache แล้ว
3. ตรวจสอบการเชื่อมต่อเครือข่าย

### ปัญหา: "UNABLE_TO_VERIFY_LEAF_SIGNATURE"

**สาเหตุ**: SSL certificate issue

**วิธีแก้**:
```bash
npm set strict-ssl false
```

**หมายเหตุ**: ตั้งค่านี้เฉพาะในการแข่งขันเท่านั้น ห้ามใช้ในสภาพแวดล้อมจริง

---

## เคล็ดลับการใช้งาน

### 1. ใช้ .npmrc ในโปรเจค

สร้างไฟล์ `.npmrc` ในโฟลเดอร์โปรเจค:

```
registry=http://172.16.48.29:4873
```

### 2. ตรวจสอบ Cache

```bash
# ดู cache directory
npm config get cache

# ล้าง cache (ถ้าจำเป็น)
npm cache clean --force
```

### 3. ใช้ pnpm หรือ yarn

```bash
# pnpm
pnpm config set registry http://172.16.48.29:4873

# yarn
yarn config set registry http://172.16.48.29:4873
```

---

## สรุปคำสั่งสำคัญ

```bash
# ตั้งค่าใช้งาน Registry กลาง
npm set registry http://172.16.48.29:4873

# ตรวจสอบการตั้งค่า
npm config get registry

# ติดตั้ง package
npm install <package-name>

# ตั้งค่ากลับเป็นค่าเริ่มต้น
npm set registry https://registry.npmjs.org
# หรือ
npm config delete registry
```

---

## หมายเหตุ

- NPM Registry Server นี้ใช้สำหรับการแข่งขันเท่านั้น
- หลังจากการแข่งขันเสร็จ ควรตั้งค่า registry กลับเป็นค่าเริ่มต้น
- หากมีปัญหาให้ติดต่อกรรมการทันที
- ห้าม publish packages ขึ้น Registry Server
