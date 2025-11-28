#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.29"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=10):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        return exit_status, output, error
    except:
        return -1, "", ""

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, 
                      look_for_keys=False, allow_agent=False, timeout=10)
        
        print("🔍 ตรวจสอบ sudo permissions...")
        exit_status, output, error = run_command(client, "sudo -n iptables -L 2>&1 | head -3")
        if "password" not in error.lower():
            print("✅ มี passwordless sudo สำหรับ iptables")
        else:
            print("⚠️  ต้องการ sudo password")
            print("💡 ต้องตั้งค่า passwordless sudo")
        
        print("\n🔍 ตรวจสอบ sudoers...")
        exit_status, output, error = run_command(client, "sudo cat /etc/sudoers.d/* 2>&1 | grep -i dev | head -5")
        print(f"Sudoers: {output}")
        
        print("\n💡 วิธีแก้:")
        print("   1. ตั้งค่า passwordless sudo สำหรับ user dev")
        print("   2. หรือใช้ setcap ให้ PHP สามารถแก้ไข network ได้")
        print("   3. หรือใช้วิธีอื่นที่ไม่ต้องใช้ sudo")
        
        # Create sudoers entry
        sudoers_entry = """# Allow dev user to run iptables and netplan without password
dev ALL=(ALL) NOPASSWD: /usr/sbin/iptables
dev ALL=(ALL) NOPASSWD: /usr/sbin/netplan
dev ALL=(ALL) NOPASSWD: /bin/reboot
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/sudoers_dev", "w") as f:
            f.write(sudoers_entry)
        sftp.close()
        
        print("\n📋 สร้าง sudoers file แล้ว")
        print("   รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/sudoers_dev /etc/sudoers.d/dev")
        print("   sudo chmod 440 /etc/sudoers.d/dev")
        print("   sudo visudo -c  # ตรวจสอบ syntax")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

