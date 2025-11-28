<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

$config_file = '/opt/devops-server/nginx.conf';

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    // Read nginx config
    if (file_exists($config_file)) {
        $config = file_get_contents($config_file);
        echo json_encode([
            'success' => true,
            'config' => $config
        ]);
    } else {
        echo json_encode([
            'success' => false,
            'error' => 'Config file not found'
        ]);
    }
} elseif ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Write nginx config
    $data = json_decode(file_get_contents('php://input'), true);
    
    if (!isset($data['config'])) {
        echo json_encode([
            'success' => false,
            'error' => 'Config data is required'
        ]);
        exit;
    }
    
    // Validate nginx config syntax (basic check)
    $config = $data['config'];
    
    // Backup current config
    $backup_file = $config_file . '.backup.' . date('Y-m-d_H-i-s');
    if (file_exists($config_file)) {
        copy($config_file, $backup_file);
    }
    
    // Write new config
    if (file_put_contents($config_file, $config) !== false) {
        // Test nginx config syntax inside container
        $test_result = shell_exec('docker exec nginx nginx -t 2>&1');
        
        if (strpos($test_result, 'syntax is ok') !== false || strpos($test_result, 'test is successful') !== false) {
            echo json_encode([
                'success' => true,
                'message' => 'Config saved successfully',
                'backup' => $backup_file
            ]);
        } else {
            // Restore backup if syntax is invalid
            if (file_exists($backup_file)) {
                copy($backup_file, $config_file);
            }
            echo json_encode([
                'success' => false,
                'error' => 'Invalid nginx config syntax: ' . $test_result
            ]);
        }
    } else {
        echo json_encode([
            'success' => false,
            'error' => 'Failed to write config file'
        ]);
    }
} else {
    echo json_encode([
        'success' => false,
        'error' => 'Invalid request method'
    ]);
}
?>

