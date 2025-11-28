# คำแนะนำการอัปเดต UI บน Server

เนื่องจากไฟล์ `/opt/devops-server/public/ipconfig/index.html` เป็นของ root และต้องการ sudo password

## วิธีที่ 1: อัปโหลดไฟล์แล้วรันคำสั่งบน server

1. ไฟล์ `ipconfig_ui.html` ถูกอัปโหลดไปยัง `/tmp/ipconfig_ui_new.html` แล้ว

2. SSH เข้าไปที่ server:
```bash
ssh dev@172.16.48.29
```

3. รันคำสั่งนี้:
```bash
sudo mv /tmp/ipconfig_ui_new.html /opt/devops-server/public/ipconfig/index.html
sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
```

## วิธีที่ 2: ใช้ Python script

1. อัปโหลดไฟล์ `ipconfig_ui.html` ไปยัง server (ใช้ SFTP หรือ scp)

2. SSH เข้าไปที่ server และรัน:
```bash
sudo python3 << 'EOF'
with open('/opt/devops-server/public/ipconfig/index.html', 'w', encoding='utf-8') as f:
    with open('ipconfig_ui.html', 'r', encoding='utf-8') as src:
        f.write(src.read())
EOF
sudo chmod 644 /opt/devops-server/public/ipconfig/index.html
```

## วิธีที่ 3: ใช้ cat และ heredoc

```bash
sudo bash << 'EOFMARKER'
cat > /opt/devops-server/public/ipconfig/index.html << 'HTMLCONTENT'
[วางเนื้อหา ipconfig_ui.html ที่นี่]
HTMLCONTENT
chmod 644 /opt/devops-server/public/ipconfig/index.html
EOFMARKER
```

## ตรวจสอบว่าไฟล์ถูกอัปเดต

```bash
# ตรวจสอบ footer
grep -i "footer" /opt/devops-server/public/ipconfig/index.html

# ตรวจสอบ "ผู้เข้าแข่งขัน"
grep "ผู้เข้าแข่งขัน" /opt/devops-server/public/ipconfig/index.html

# ดูส่วนท้ายของไฟล์
tail -20 /opt/devops-server/public/ipconfig/index.html
```

