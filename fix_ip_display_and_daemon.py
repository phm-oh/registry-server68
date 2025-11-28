#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.27"  # IP ปัจจุบัน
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
        print("🔧 แก้ไข IP Display และ Docker daemon.json")
        print("=" * 60)
        
        # 1. ตรวจสอบ IP ปัจจุบัน
        print("\n1️⃣  IP ปัจจุบัน:")
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip1 = output.strip()
        print(f"   ens18: {current_ip1}")
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        current_ip2 = output.strip()
        print(f"   ens19: {current_ip2}")
        
        # 2. ตรวจสอบ ip.txt ปัจจุบัน
        print("\n2️⃣  ตรวจสอบ ip.txt:")
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ip.txt 2>&1")
        print(f"   ปัจจุบัน: {output.strip()}")
        
        # 3. อัปเดต ip.txt
        print("\n3️⃣  อัปเดต ip.txt...")
        ip_txt_content = f"{current_ip1}\n{current_ip2}\n"
        update_cmd = f"""sudo bash << 'EOF'
cat > /opt/devops-server/public/ip.txt << 'IPTXT'
{current_ip1}
{current_ip2}
IPTXT
chmod 644 /opt/devops-server/public/ip.txt
EOF
"""
        exit_status, output = run_command(client, update_cmd)
        if exit_status == 0:
            print("   ✅ อัปเดต ip.txt สำเร็จ")
        else:
            print(f"   ⚠️  {output[:200]}")
        
        # ตรวจสอบ
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ip.txt")
        print(f"   ใหม่: {output.strip()}")
        
        # 4. อัปเดต Docker daemon.json
        print("\n4️⃣  อัปเดต Docker daemon.json...")
        ip1_addr = current_ip1.split('/')[0]
        ip2_addr = current_ip2.split('/')[0]
        
        daemon_config = {
            "insecure-registries": [
                "localhost:5000",
                f"{ip1_addr}:5000",
                f"{ip2_addr}:5000"
            ]
        }
        
        daemon_json = json.dumps(daemon_config, indent=2)
        
        update_daemon_cmd = f"""sudo bash << 'EOF'
cat > /etc/docker/daemon.json << 'DAEMONJSON'
{daemon_json}
DAEMONJSON
chmod 644 /etc/docker/daemon.json
EOF
"""
        exit_status, output = run_command(client, update_daemon_cmd)
        if exit_status == 0:
            print("   ✅ อัปเดต daemon.json สำเร็จ")
        else:
            print(f"   ⚠️  {output[:200]}")
        
        # ตรวจสอบ
        exit_status, output = run_command(client, "cat /etc/docker/daemon.json")
        print(f"   daemon.json:\n{output}")
        
        # 5. Restart Docker
        print("\n5️⃣  รีสตาร์ท Docker...")
        exit_status, output = run_command(client, "sudo systemctl restart docker")
        if exit_status == 0:
            print("   ✅ รีสตาร์ท Docker สำเร็จ")
        else:
            print(f"   ⚠️  {output[:200]}")
        
        # 6. ทดสอบการเข้าถึง
        print("\n6️⃣  ทดสอบการเข้าถึง ip.txt ผ่าน nginx:")
        exit_status, output = run_command(client, "curl -s http://localhost/ip.txt")
        print(f"   GET /ip.txt: {output.strip()}")
        
        if current_ip1 in output and current_ip2 in output:
            print("   ✅ UI จะแสดง IP ที่ถูกต้องแล้ว!")
        else:
            print("   ⚠️  ยังไม่ถูกต้อง")
        
        print("\n" + "=" * 60)
        print("✅ เสร็จ!")
        print("=" * 60)
        print("\n💡 ขั้นตอนต่อไป:")
        print("   1. Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        print("   2. ตรวจสอบ UI: http://172.16.48.27/ipconfig/")
        print("   3. UI ควรแสดง IP ที่ถูกต้องแล้ว")
        print("   4. ทดสอบ Docker pull:")
        print(f"      docker pull {ip1_addr}:5000/alpine:latest")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        print(f"\n💡 ลองใช้ IP อื่น: ssh dev@172.16.48.27")

if __name__ == "__main__":
    main()

