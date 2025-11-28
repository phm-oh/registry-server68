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
        
        # Check current files
        print("🔍 ตรวจสอบไฟล์ปัจจุบัน...")
        sftp = client.open_sftp()
        with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
            current_nat = f.read().decode('utf-8')
        with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
            current_set = f.read().decode('utf-8')
        sftp.close()
        
        print(f"nat.php มี 'json_encode': {'json_encode' in current_nat}")
        print(f"set.php มี 'json_encode': {'json_encode' in current_set}")
        
        # Create new nat.php
        nat_php = """<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

// Support both JSON and FormData
$nat = false;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $contentType = $_SERVER['CONTENT_TYPE'] ?? '';
    if (strpos($contentType, 'application/json') !== false) {
        $data = json_decode(file_get_contents('php://input'), true);
        $nat = $data['nat'] ?? false;
    } else {
        $nat = isset($_POST['nat']) ? ($_POST['nat'] === '1' || $_POST['nat'] === true || $_POST['nat'] === 'true') : false;
    }
    
    $on = $nat ? true : false;
    
    // Remove existing rule first
    shell_exec("sudo iptables -t nat -D POSTROUTING -o ens18 -j MASQUERADE 2>/dev/null || true");
    
    if ($on) {
        // Add NAT rule
        shell_exec("sudo iptables -t nat -A POSTROUTING -o ens18 -j MASQUERADE");
    }
    
    // Update status file (correct path)
    $status_file = '/opt/devops-server/public/ipconfig/nat.txt';
    file_put_contents($status_file, $on ? '1' : '0');
    
    echo json_encode(['success' => true, 'message' => 'OK', 'nat' => $on]);
} else {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
}
?>"""
        
        # Create new set.php
        set_php = """<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    echo json_encode(['success' => false, 'error' => 'Invalid method']);
    exit;
}

// Support both JSON and FormData
$contentType = $_SERVER['CONTENT_TYPE'] ?? '';
if (strpos($contentType, 'application/json') !== false) {
    $data = json_decode(file_get_contents('php://input'), true);
    $ip1 = $data['ip1'] ?? '';
    $gw = $data['gw'] ?? '172.16.48.1';
    $dns = $data['dns'] ?? '8.8.8.8';
    $ip2 = $data['ip2'] ?? '';
    $reboot = $data['reboot'] ?? false;
} else {
    $ip1 = $_POST['ip1'] ?? '';
    $gw = $_POST['gw'] ?? '172.16.48.1';
    $dns = $_POST['dns'] ?? '8.8.8.8';
    $ip2 = $_POST['ip2'] ?? '';
    $reboot = isset($_POST['reboot']) && $_POST['reboot'] !== 'false';
}

if (empty($ip1) || empty($ip2)) {
    echo json_encode(['success' => false, 'error' => 'IP addresses are required']);
    exit;
}

// Create netplan config content
$netplan_content = "network:
  version: 2
  ethernets:
    ens18:
      dhcp4: no
      addresses: [{$ip1}]
      routes:
        - to: default
          via: {$gw}
      nameservers:
        addresses: [{$dns}]
    ens19:
      dhcp4: no
      addresses: [{$ip2}]
";

// Write to temp file first
$temp_file = '/tmp/netplan_config_' . time() . '.yaml';
file_put_contents($temp_file, $netplan_content);

// Copy to netplan directory using sudo
$copy_result = shell_exec("sudo cp {$temp_file} /etc/netplan/50-cloud-init.yaml 2>&1");
$chmod_result = shell_exec("sudo chmod 644 /etc/netplan/50-cloud-init.yaml 2>&1");

// Apply netplan
$apply_result = shell_exec('sudo netplan apply 2>&1');

// Update ip.txt
$ip_file = '/opt/devops-server/public/ip.txt';
file_put_contents($ip_file, "{$ip1}\\n{$ip2}\\n");

// Cleanup temp file
@unlink($temp_file);

if ($reboot) {
    shell_exec('sudo reboot');
    echo json_encode(['success' => true, 'message' => 'OK - Rebooting']);
} else {
    if (empty($apply_result) || strpos($apply_result, 'error') === false) {
        echo json_encode(['success' => true, 'message' => 'OK', 'apply_result' => trim($apply_result)]);
    } else {
        echo json_encode(['success' => false, 'error' => 'Netplan apply failed: ' . $apply_result]);
    }
}
?>"""
        
        # Upload using Python script on server
        print("\n📝 สร้าง Python script เพื่ออัปเดต...")
        update_script = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import shutil

# nat.php
nat_content = '''{nat_php.replace("'", "\\'")}'''
with open('/opt/devops-server/public/ipconfig/nat.php', 'w', encoding='utf-8') as f:
    f.write(nat_content)

# set.php
set_content = '''{set_php.replace("'", "\\'")}'''
with open('/opt/devops-server/public/ipconfig/set.php', 'w', encoding='utf-8') as f:
    f.write(set_content)

print("✅ Files updated")
print(f"nat.php size: {{len(nat_content)}} bytes")
print(f"set.php size: {{len(set_content)}} bytes")
print(f"nat.php has json_encode: {{'json_encode' in nat_content}}")
print(f"set.php has json_encode: {{'json_encode' in set_content}}")
"""
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/update_php_scripts.py", "w") as f:
            f.write(update_script)
        sftp.close()
        
        run_command(client, "chmod +x /tmp/update_php_scripts.py")
        
        print("\n🚀 รัน Python script ด้วย sudo...")
        stdin, stdout, stderr = client.exec_command("sudo python3 /tmp/update_php_scripts.py", timeout=15)
        import time
        time.sleep(2)
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        
        print("Output:")
        print(output)
        if error and "password" not in error.lower():
            print("Error:")
            print(error)
        
        if exit_status != 0 and "password" in error.lower():
            print("\n⚠️  ต้องการ sudo password")
            print("กรุณารันคำสั่งนี้บน server:")
            print("sudo python3 /tmp/update_php_scripts.py")
        else:
            # Set permissions
            run_command(client, "sudo chmod 644 /opt/devops-server/public/ipconfig/*.php")
            
            # Verify
            print("\n✅ ตรวจสอบไฟล์ที่อัปเดตแล้ว...")
            sftp = client.open_sftp()
            with sftp.file("/opt/devops-server/public/ipconfig/nat.php", "r") as f:
                updated_nat = f.read().decode('utf-8')
            with sftp.file("/opt/devops-server/public/ipconfig/set.php", "r") as f:
                updated_set = f.read().decode('utf-8')
            sftp.close()
            
            print(f"nat.php มี 'json_encode': {'json_encode' in updated_nat}")
            print(f"set.php มี 'json_encode': {'json_encode' in updated_set}")
        
        # Also update UI
        print("\n📄 อัปเดต UI...")
        with open("ipconfig_ui.html", "r", encoding="utf-8") as f:
            ui_content = f.read()
        
        sftp = client.open_sftp()
        with sftp.file("/tmp/ipconfig_ui_latest.html", "w") as f:
            f.write(ui_content)
        sftp.close()
        
        print("\n" + "="*60)
        print("✅ เสร็จสิ้น!")
        print("="*60)
        print("\n📋 ถ้ายังไม่ได้ผล รันคำสั่งนี้บน server:")
        print("   sudo python3 /tmp/update_php_scripts.py")
        print("   sudo cp /tmp/ipconfig_ui_latest.html /opt/devops-server/public/ipconfig/index.html")
        print("   sudo chmod 644 /opt/devops-server/public/ipconfig/index.html")
        
        client.close()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

