#!/bin/bash
# Start PHP built-in server for handling PHP files
# This should run on the host (not in container)

PHP_PORT=8081
DOCUMENT_ROOT=/opt/devops-server/public

# Check if PHP server is already running
if lsof -Pi :$PHP_PORT -sTCP:LISTEN -t >/dev/null ; then
    echo "PHP server is already running on port $PHP_PORT"
    exit 0
fi

# Start PHP built-in server
echo "Starting PHP built-in server on port $PHP_PORT..."
cd $DOCUMENT_ROOT
php -S 0.0.0.0:$PHP_PORT -t $DOCUMENT_ROOT > /tmp/php-server.log 2>&1 &

PHP_PID=$!
echo $PHP_PID > /tmp/php-server.pid
echo "PHP server started with PID: $PHP_PID"
echo "Access PHP files through: http://localhost:$PHP_PORT"
echo "To stop: kill \$(cat /tmp/php-server.pid)"

