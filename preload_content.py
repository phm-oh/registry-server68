import paramiko
import time
import sys

HOSTNAME = '172.16.48.29'
USERNAME = 'dev'
PASSWORD = '12345678'

DOCKER_IMAGES = [
    "node:18",
    "mysql", "mariadb", "postgres", "mongo",
    "httpd", "nginx",
    "docker:dind", "gitlab/gitlab-ce", "gitlab/gitlab-runner", "jenkins/jenkins", "registry:2",
    "grafana/grafana", "prom/prometheus", "gcr.io/cadvisor/cadvisor",
    "eclipse-mosquitto", "emqx/emqx", "nodered/node-red",
    "curlimages/curl", "busybox", "phpmyadmin/phpmyadmin"
]

NPM_PACKAGES = [
    "express", "cors", "dotenv", "jsonwebtoken", "express-validator", "multer", "nodemon",
    "vue", "vue-router", "pinia", "axios", "vuetify", "vite-plugin-vuetify", "nuxt", "tailwindcss",
    "eslint", "prettier"
]

STATIC_FILES = {
    "git-installer.exe": "https://github.com/git-for-windows/git/releases/download/v2.43.0.windows.1/Git-2.43.0-64-bit.exe",
    "node-installer.msi": "https://nodejs.org/dist/v20.10.0/node-v20.10.0-x64.msi",
    "vscode-setup.exe": "https://code.visualstudio.com/sha/download?build=stable&os=win32-x64-user"
}

def run_command(ssh, command):
    print(f"Running: {command}", flush=True)
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if out: print(f"STDOUT: {out}", flush=True)
    if err: print(f"STDERR: {err}", flush=True)
    if exit_status != 0:
        print(f"Error executing command: {command}", flush=True)
        return False
    return True

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        print(f"Connecting to {HOSTNAME}...", flush=True)
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=10)

        # 1. Pull Docker Images
        print("\n--- Pulling Docker Images ---")
        for image in DOCKER_IMAGES:
            run_command(client, f"docker pull {image}")

        # 2. Pre-cache NPM Packages
        print("\n--- Pre-caching NPM Packages ---")
        # Install verdaccio-cli or just use npm with registry
        # We need a temp dir
        run_command(client, "mkdir -p /tmp/npm-cache")
        # Initialize a dummy project
        run_command(client, "cd /tmp/npm-cache && npm init -y")
        
        packages_str = " ".join(NPM_PACKAGES)
        # Install through local verdaccio (port 4873)
        # Assuming verdaccio is running from previous setup
        run_command(client, f"cd /tmp/npm-cache && npm install --registry http://localhost:4873 {packages_str}")

        # 3. Download Static Files
        print("\n--- Downloading Static Files ---")
        run_command(client, "mkdir -p /opt/devops-server/public/downloads")
        for filename, url in STATIC_FILES.items():
            run_command(client, f"wget -O /opt/devops-server/public/downloads/{filename} '{url}'")

        client.close()
        print("Preload completed successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
