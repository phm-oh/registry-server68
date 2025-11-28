#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import time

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
        
        # 1. Start PHP server
        print("🚀 เริ่ม PHP server...")
        run_command(client, "pkill -f 'php -S.*8081' 2>/dev/null || true")
        time.sleep(1)
        run_command(client, "cd /opt/devops-server/public && nohup php -S 0.0.0.0:8081 > /tmp/php.log 2>&1 &")
        time.sleep(2)
        
        exit_status, output, error = run_command(client, "lsof -i :8081 || ss -tlnp | grep :8081")
        if ":8081" in output:
            print("✅ PHP server ทำงานแล้ว")
        else:
            print("❌ PHP server ยังไม่ทำงาน")
        
        # 2. Check nat.txt path and permissions
        print("\n🔍 ตรวจสอบ nat.txt...")
        exit_status, output, error = run_command(client, "ls -la /opt/devops-server/public/ipconfig/nat.txt")
        print(f"nat.txt: {output}")
        
        # Test writing to nat.txt
        print("\n🧪 ทดสอบเขียน nat.txt...")
        run_command(client, "echo '0' | sudo tee /opt/devops-server/public/ipconfig/nat.txt")
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"nat.txt content: {output.strip()}")
        
        # 3. Check sudoers for netplan
        print("\n🔍 ตรวจสอบ sudoers...")
        exit_status, output, error = run_command(client, "sudo cat /etc/sudoers.d/* 2>&1 | grep -i netplan | head -3")
        print(f"Sudoers netplan: {output}")
        
        # Create sudoers entry for netplan
        print("\n📝 สร้าง sudoers entry...")
        sudoers_content = """# Allow dev user to run netplan and iptables without password
dev ALL=(ALL) NOPASSWD: /usr/sbin/netplan
dev ALL=(ALL) NOPASSWD: /usr/sbin/iptables
dev ALL=(ALL) NOPASSWD: /bin/reboot
dev ALL=(ALL) NOPASSWD: /bin/cp /tmp/* /etc/netplan/*
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/sudoers_dev_netplan", "w") as f:
            f.write(sudoers_content)
        sftp.close()
        
        print("📋 รันคำสั่งนี้บน server:")
        print("   sudo cp /tmp/sudoers_dev_netplan /etc/sudoers.d/dev_netplan")
        print("   sudo chmod 440 /etc/sudoers.d/dev_netplan")
        print("   sudo visudo -c  # ตรวจสอบ syntax")
        
        # 4. Fix nat.php to ensure it writes to correct path
        print("\n🔍 ตรวจสอบ nat.php path...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
            nat_content = f.read().decode('utf-8')
        sftp.close()
        
        if "/opt/devops-server/public/ipconfig/nat.txt" in nat_content:
            print("✅ nat.php ใช้ path ถูกต้อง")
        else:
            print("⚠️  nat.php อาจจะใช้ path ผิด")
            print("Path ใน nat.php:")
            import re
            match = re.search(r"file_put_contents\(['\"]([^'\"]+)['\"]", nat_content)
            if match:
                print(f"  {match.group(1)}")
        
        # 5. Test nat.php again
        print("\n🧪 ทดสอบ nat.php อีกครั้ง...")
        run_command(client, "echo '1' | sudo tee /opt/devops-server/public/ipconfig/nat.txt")
        time.sleep(1)
        
        exit_status, output, error = run_command(client, 
            "curl -s -X POST http://localhost/ipconfig/nat.php -H 'Content-Type: application/json' -d '{\"nat\":false}'")
        print(f"Response: {output}")
        
        time.sleep(1)
        exit_status, output, error = run_command(client, "cat /opt/devops-server/public/ipconfig/nat.txt")
        print(f"nat.txt หลังปิด NAT: {output.strip()}")
        
        if output.strip() == "0":
            print("✅ nat.txt ถูกอัปเดตแล้ว!")
        else:
            print("❌ nat.txt ยังไม่ถูกอัปเดต")
            print("💡 อาจจะเป็นปัญหา permission หรือ path")
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print("\n📋 ขั้นตอนต่อไป:")
        print("   1. ตั้งค่า passwordless sudo สำหรับ netplan (ดูด้านบน)")
        print("   2. Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        print("   3. ทดสอบปิด NAT และเปลี่ยน IP อีกครั้ง")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

