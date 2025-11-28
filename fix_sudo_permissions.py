#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.32"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        return exit_status, output
    except:
        return -1, ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("=" * 60)
        print("🔧 แก้ไข Sudo Permissions")
        print("=" * 60)
        
        # 1. อ่าน sudoers ปัจจุบัน
        print("\n1️⃣  ตรวจสอบ sudoers ปัจจุบัน:")
        exit_status, output = run_command(client, "sudo cat /etc/sudoers.d/dev_netplan 2>&1")
        print(output)
        
        # 2. สร้าง sudoers ใหม่
        sudoers_content = """# Sudoers for dev user - IP Configuration
dev ALL=(ALL) NOPASSWD: /usr/sbin/netplan
dev ALL=(ALL) NOPASSWD: /usr/sbin/iptables
dev ALL=(ALL) NOPASSWD: /sbin/reboot
dev ALL=(ALL) NOPASSWD: /bin/cp /tmp/* /etc/netplan/*
dev ALL=(ALL) NOPASSWD: /usr/bin/tee /opt/devops-server/public/ipconfig/nat.txt
dev ALL=(ALL) NOPASSWD: /bin/cp /tmp/daemon.json /etc/docker/daemon.json
dev ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart docker
"""
        
        # 3. อัปโหลด sudoers ใหม่
        print("\n2️⃣  อัปโหลด sudoers ใหม่...")
        sftp = client.open_sftp()
        with sftp.file("/tmp/dev_netplan.new", "w") as f:
            f.write(sudoers_content)
        sftp.close()
        
        print("   ✅ อัปโหลดไปที่ /tmp/dev_netplan.new แล้ว")
        
        # 4. Copy sudoers (ต้องใช้ sudo)
        print("\n3️⃣  อัปเดต sudoers...")
        print("   📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/dev_netplan.new /etc/sudoers.d/dev_netplan")
        print("   sudo chmod 440 /etc/sudoers.d/dev_netplan")
        print("   sudo visudo -c  # ตรวจสอบ syntax")
        
        # 5. ทดสอบ permissions
        print("\n4️⃣  ทดสอบ permissions:")
        print("   📋 หลังจากอัปเดต sudoers แล้ว รันคำสั่งนี้เพื่อทดสอบ:")
        print("   sudo systemctl restart docker")
        print("   sudo cp /tmp/test.json /etc/docker/daemon.json")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n📋 ขั้นตอนต่อไป:")
        print("   1. รันคำสั่งบน server:")
        print("      sudo cp /tmp/dev_netplan.new /etc/sudoers.d/dev_netplan")
        print("      sudo chmod 440 /etc/sudoers.d/dev_netplan")
        print("      sudo visudo -c")
        print("   2. ทดสอบจาก UI:")
        print("      - เปลี่ยน IP จาก http://172.16.48.32/ipconfig/")
        print("      - ตรวจสอบว่า daemon.json ถูกอัปเดตและ Docker restart อัตโนมัติ")
        print("      - เปิด/ปิด NAT จาก UI")
        print("      - ตรวจสอบว่า iptables ถูกอัปเดต")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

