Prompt: รายละเอียดการจัดทำ Server กลางสำหรับการแข่งขันทักษะ DevOps
1. วัตถุประสงค์หลัก (Objective): เพื่อจัดเตรียม "Central Repository & Registry Server" (เครื่องแม่ข่ายส่วนกลาง) สำหรับใช้ในการแข่งขันทักษะวิชาชีพ สาขาเทคโนโลยีสารสนเทศ (DevOps). ระบบนี้จะทำหน้าที่เป็นแหล่งข้อมูลเพียงแหล่งเดียวให้กับผู้เข้าแข่งขัน (Client VMs) ที่อยู่ในระบบเครือข่ายปิด (Isolated Network/No Direct Internet Access) เพื่อให้สามารถติดตั้ง Package, Pull Image และดาวน์โหลด Software ที่จำเป็นต้องใช้ในการแข่งขันได้อย่างราบรื่นและรวดเร็ว

2. สถาปัตยกรรมระบบเครือข่าย (Network Architecture):

Server Side: เครื่อง Server กลางเชื่อมต่อ Internet ได้ (เพื่อดึงข้อมูลมา Cache) และเชื่อมต่อกับวง LAN ของผู้เข้าแข่งขัน


Client Side (User VMs): เครื่องของผู้เข้าแข่งขัน (VM1, VM2) จะ ไม่สามารถออก Internet โดยตรงได้ (No NAT). การเข้าถึง Resource ภายนอกทั้งหมดต้องกระทำผ่าน Service บน Server กลางเท่านั้น

3. รายละเอียดบริการที่ต้องติดตั้ง (Services Required):

ต้องติดตั้งและตั้งค่าบริการผ่าน Docker Compose โดยมีรายละเอียดดังนี้:

3.1 Docker Registry (Port 5000):

ทำหน้าที่เป็น Local Registry เพื่อแจกจ่าย Docker Images.

ต้องตั้งค่าให้รองรับการเชื่อมต่อแบบ HTTP (Insecure Registry) เพื่อความสะดวกในการแข่งขัน.

ต้องมี Docker Registry UI (Port 8080)  เพื่อให้กรรมการและผู้เข้าแข่งขันสามารถเข้าดูรายการ Image ผ่านหน้าเว็บได้.

3.2 NPM Registry - Verdaccio (Port 4873):

ทำหน้าที่เป็น Private NPM Proxy/Cache สำหรับ Node.js Packages.

ต้องตั้งค่าให้ผู้เข้าแข่งขันสามารถสั่ง npm install ผ่าน Server นี้ได้โดยไม่ต้องออกเน็ต.

ต้องอนุญาตให้ Anonymous Access หรือมี User กลาง (admin) สำหรับใช้งานได้ทันที.

3.3 Apt-Cacher NG (Port 3142):

ทำหน้าที่เป็น Proxy Cache สำหรับการติดตั้ง Package บน Linux (Ubuntu/Debian) ผ่านคำสั่ง apt install.

ช่วยลดภาระ Internet Gateway และทำให้ผู้เข้าแข่งขันติดตั้งโปรแกรมพื้นฐานได้รวดเร็ว.

3.4 Web File Server - Nginx (Port 80):

ทำหน้าที่เป็น HTTP Server ธรรมดา เพื่อให้บริการดาวน์โหลดไฟล์ Static สำหรับ Windows และ IoT.

ต้องเปิด Directory Listing (Autoindex) เพื่อให้ผู้เข้าแข่งขันเข้าผ่าน Browser เลือกโหลดไฟล์ได้ง่าย.

4. รายการข้อมูลที่ต้องเตรียมล่วงหน้า (Pre-loaded Content):

Server ต้องทำการดาวน์โหลดข้อมูลเหล่านี้มาเก็บไว้ (Pre-cache/Pull) ก่อนเริ่มการแข่งขัน:


4.1 Docker Images (ตามโจทย์ข้อ 3.2.5): 

Runtime: node:18 (หรือใหม่กว่า)

Databases: mysql, mariadb, postgres, mongo

Web Server: httpd (Apache), nginx

DevOps Tools: docker:dind, gitlab/gitlab-ce (หรือ EE), gitlab/gitlab-runner, jenkins/jenkins, registry:2

Monitoring: grafana/grafana, prom/prometheus, gcr.io/cadvisor/cadvisor

IoT/MQTT: eclipse-mosquitto, emqx/emqx, nodered/node-red

Utils: curlimages/curl, busybox, phpmyadmin/phpmyadmin


4.2 NPM Packages (ตามโจทย์ข้อ 3.4.2.4 - 3.4.2.6): 

Backend: express, cors, dotenv, jsonwebtoken, express-validator, multer, nodemon

Frontend (Vue ecosystem): vue, vue-router, pinia, axios, vuetify, vite-plugin-vuetify, nuxt, tailwindcss

Tools: eslint, prettier


4.3 Static Files (Offline Installers): 

Windows Software: Git for Windows (.exe), Node.js Installer (.msi), VSCode Setup (.exe).

VSCode Extensions: ไฟล์ .vsix สำหรับ Vue 3, ESLint, Prettier, Tailwind.

IoT Libraries: ไฟล์ .zip ของ Arduino Libraries เช่น PubSubClient, ArduinoJson, Adafruit_BMP280.

5. เป้าหมายความสำเร็จ (Success Criteria):

ผู้เข้าแข่งขันสามารถสั่ง docker pull localhost:5000/node:18 ได้สำเร็จ.

ผู้เข้าแข่งขันสามารถตั้งค่า npm set registry http://SERVER_IP:4873 แล้วสั่ง npm install express ได้สำเร็จในเวลาสั้นๆ.

ผู้เข้าแข่งขันสามารถสั่ง apt install git โดยวิ่งผ่าน Proxy Port 3142 ได้.

ผู้เข้าแข่งขันสามารถเข้าเว็บ http://SERVER_IP/ เพื่อดาวน์โหลด VSCode และ Library IoT ได้.

ระบบทั้งหมดต้องทำงานได้เสถียร รองรับการเชื่อมต่อพร้อมกันจากหลายทีมแข่ง.