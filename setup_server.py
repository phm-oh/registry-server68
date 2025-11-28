import paramiko
import time
import sys

HOSTNAME = '172.16.48.29'
USERNAME = 'dev'
PASSWORD = '12345678'

def log(msg):
    with open("setup.log", "a") as f:
        f.write(msg + "\n")
    print(msg, flush=True)

def run_command(ssh, command):
    log(f"Running: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if out: log(f"STDOUT: {out}")
    if err: log(f"STDERR: {err}")
    if exit_status != 0:
        log(f"Error executing command: {command}")
        return False
    return True

def write_file(sftp, remote_path, content):
    log(f"Writing file: {remote_path}")
    with sftp.file(remote_path, 'w') as f:
        f.write(content)

def main():
    try:
        # Clear log file
        with open("setup.log", "w") as f:
            f.write("Starting setup...\n")
            
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        log(f"Connecting to {HOSTNAME}...")
        client.connect(HOSTNAME, username=USERNAME, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=10)
        sftp = client.open_sftp()

        # 1. Create Directory
        run_command(client, "mkdir -p /opt/devops-server/verdaccio")

        # 2. Write docker-compose.yml
        docker_compose = """version: '3.8'
services:
  registry:
    image: registry:2
    container_name: registry
    restart: always
    ports:
      - "5000:5000"
    volumes:
      - ./registry-data:/var/lib/registry

  registry-ui:
    image: joxit/docker-registry-ui:static
    container_name: registry-ui
    restart: always
    ports:
      - "8080:80"
    environment:
      - REGISTRY_URL=http://registry:5000
      - DELETE_IMAGES=true
    depends_on:
      - registry

  verdaccio:
    image: verdaccio/verdaccio
    container_name: verdaccio
    restart: always
    ports:
      - "4873:4873"
    volumes:
      - ./verdaccio/config.yaml:/verdaccio/conf/config.yaml
      - ./verdaccio/storage:/verdaccio/storage

  apt-cacher-ng:
    image: sameersbn/apt-cacher-ng:latest
    container_name: apt-cacher-ng
    restart: always
    ports:
      - "3142:3142"
    volumes:
      - ./apt-cacher-ng:/var/cache/apt-cacher-ng

  nginx:
    image: nginx:alpine
    container_name: nginx
    restart: always
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./public:/usr/share/nginx/html
"""
        write_file(sftp, "/opt/devops-server/docker-compose.yml", docker_compose)

        # 3. Write nginx.conf
        nginx_conf = """server {
    listen 80;
    server_name localhost;

    location / {
        root /usr/share/nginx/html;
        autoindex on;
        autoindex_localtime on;
        autoindex_exact_size off;
    }
}
"""
        write_file(sftp, "/opt/devops-server/nginx.conf", nginx_conf)

        # 4. Write verdaccio config.yaml
        verdaccio_config = """storage: /verdaccio/storage
auth:
  htpasswd:
    file: /verdaccio/conf/htpasswd
uplinks:
  npmjs:
    url: https://registry.npmjs.org/
packages:
  '@*/*':
    access: $all
    publish: $authenticated
    unpublish: $authenticated
    proxy: npmjs
  '**':
    access: $all
    publish: $authenticated
    unpublish: $authenticated
    proxy: npmjs
server:
  keepAliveTimeout: 60
"""
        write_file(sftp, "/opt/devops-server/verdaccio/config.yaml", verdaccio_config)

        # 5. Create public directory for nginx
        run_command(client, "mkdir -p /opt/devops-server/public")

        # 6. Start Services
        print("Starting services...", flush=True)
        run_command(client, "cd /opt/devops-server && docker compose up -d")
        
        # 7. Check status
        run_command(client, "docker compose ps")

        client.close()
        print("Setup completed successfully.", flush=True)

    except Exception as e:
        print(f"An error occurred: {e}", flush=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
