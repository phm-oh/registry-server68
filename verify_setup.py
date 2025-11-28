import paramiko
import sys

HOSTNAME = '172.16.48.29'
USERNAME = 'dev'
PASSWORD = '12345678'

def log(msg):
    with open("verification_result.txt", "a") as f:
        f.write(msg + "\n")
    print(msg)

def run_command(ssh, command):
    log(f"Running: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if out: log(f"STDOUT: {out}")
    if err: log(f"STDERR: {err}")
    return exit_status == 0

def main():
    try:
        with open("verification_result.txt", "w") as f:
            f.write("Verification Started\n")

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=10)
        
        log("\n--- Checking Docker Services ---")
        run_command(client, "cd /opt/devops-server && docker compose ps")

        log("\n--- Checking Preloaded Files ---")
        run_command(client, "ls -R /opt/devops-server/public/downloads")

        log("\n--- Checking NPM Cache ---")
        run_command(client, "ls /opt/devops-server/verdaccio/storage")

        client.close()
        log("\nVerification Completed")

    except Exception as e:
        log(f"Error: {e}")

if __name__ == "__main__":
    main()
