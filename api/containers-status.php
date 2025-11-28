<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    // Get docker containers status
    $output = shell_exec('cd /opt/devops-server && docker compose ps 2>&1');
    
    // Check if nginx is running
    $nginx_check = shell_exec('docker ps --filter "name=nginx" --format "{{.Status}}" 2>&1');
    $nginx_running = strpos($nginx_check, 'Up') !== false;
    
    echo json_encode([
        'success' => true,
        'status' => $output ?: 'No output',
        'nginx_running' => $nginx_running
    ]);
} else {
    echo json_encode([
        'success' => false,
        'error' => 'Invalid request method'
    ]);
}
?>

