# แก้ปัญหา SSH เข้าไม่ได้หลังเปลี่ยน IP

## ปัญหา
- IP เปลี่ยนเป็น 172.16.48.30 แล้ว
- SSH เข้าไม่ได้ (เพราะ IP ที่ใช้เชื่อมต่อเปลี่ยนไป)

## วิธีแก้

### วิธีที่ 1: ใช้ IP ใหม่
```bash
ssh dev@172.16.48.30
# password: 12345678
```

### วิธีที่ 2: เปลี่ยน IP กลับเป็น 172.16.48.29

ถ้าสามารถเข้าผ่าน console หรือ VM interface ได้:

```bash
# เปลี่ยน IP กลับ
sudo nano /etc/netplan/50-cloud-init.yaml
```

แก้ไขเป็น:
```yaml
network:
  version: 2
  ethernets:
    ens18:
      dhcp4: no
      addresses: [172.16.48.29/22]
      routes:
        - to: default
          via: 172.16.48.1
      nameservers:
        addresses: [8.8.8.8]
    ens19:
      dhcp4: no
      addresses: [10.10.10.1/24]
```

แล้วรัน:
```bash
sudo netplan apply
```

### วิธีที่ 3: ใช้ UI เปลี่ยน IP กลับ

ถ้ายังเข้าถึง UI ได้ (http://172.16.48.30/ipconfig/):
1. เปิด UI
2. เปลี่ยน IP กลับเป็น 172.16.48.29/22
3. กดบันทึก

## หมายเหตุ

- เมื่อเปลี่ยน IP แล้ว SSH connection อาจจะขาด
- ควรใช้ IP ที่รู้ว่าเข้าถึงได้
- หรือเข้าผ่าน console/VM interface เพื่อแก้ไข

