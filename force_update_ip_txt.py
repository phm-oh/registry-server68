#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSTNAME = "172.16.48.28"
USERNAME = "dev"
PASSWORD = "12345678"

def run_command(client, command, timeout=8):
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
        
        # Get current IPs
        exit_status, output = run_command(client, "ip -4 addr show ens18 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip1 = output.strip()
        
        exit_status, output = run_command(client, "ip -4 addr show ens19 | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}(/\\d+)?'")
        ip2 = output.strip()
        
        print(f"IP ปัจจุบัน: ens18={ip1}, ens19={ip2}")
        
        # Create Python script to write file
        update_script = f"""#!/usr/bin/env python3
with open('/opt/devops-server/public/ip.txt', 'w', encoding='utf-8') as f:
    f.write('{ip1}\\n{ip2}\\n')
print(f"Updated ip.txt with: {ip1} and {ip2}")
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_ip_txt.py", "w") as f:
            f.write(update_script)
        sftp.close()
        
        # Run with sudo
        exit_status, output = run_command(client, "sudo python3 /tmp/update_ip_txt.py")
        print(output)
        
        # Verify
        exit_status, output = run_command(client, "cat /opt/devops-server/public/ip.txt")
        print(f"\nip.txt content: {output}")
        
        # Test
        exit_status, output = run_command(client, "curl -s http://localhost/ip.txt")
        print(f"GET /ip.txt: {output}")
        
        if ip1 in output and ip2 in output:
            print("✅ ip.txt อัปเดตสำเร็จ!")
        else:
            print("❌ ip.txt ยังไม่ถูกอัปเดต")
        
        print("\n✅ เสร็จ!")
        print("🌐 Hard refresh (Ctrl+F5) ที่เบราว์เซอร์")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

