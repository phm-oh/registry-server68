<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Reload nginx inside container
    $result = shell_exec('docker exec nginx nginx -s reload 2>&1');
    
    if ($result === null || trim($result) === '') {
        // Check if nginx is still running
        $status = shell_exec('docker exec nginx nginx -t 2>&1');
        if (strpos($status, 'syntax is ok') !== false || strpos($status, 'test is successful') !== false) {
            echo json_encode([
                'success' => true,
                'message' => 'Nginx reloaded successfully'
            ]);
        } else {
            echo json_encode([
                'success' => false,
                'error' => 'Nginx reload may have failed. Status: ' . $status
            ]);
        }
    } else {
        echo json_encode([
            'success' => false,
            'error' => 'Failed to reload nginx: ' . $result
        ]);
    }
} else {
    echo json_encode([
        'success' => false,
        'error' => 'Invalid request method'
    ]);
}
?>

