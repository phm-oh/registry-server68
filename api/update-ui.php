<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

// Security: Only allow from localhost or specific IPs
$allowed_ips = ['127.0.0.1', '::1', '172.16.48.29'];
if (!in_array($_SERVER['REMOTE_ADDR'], $allowed_ips)) {
    http_response_code(403);
    echo json_encode(['success' => false, 'error' => 'Access denied']);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $data = json_decode(file_get_contents('php://input'), true);
    
    if (!isset($data['html'])) {
        echo json_encode(['success' => false, 'error' => 'HTML content is required']);
        exit;
    }
    
    $target_file = '/opt/devops-server/public/ipconfig/index.html';
    $temp_file = '/tmp/ipconfig_ui_update_' . time() . '.html';
    
    // Write to temp file first
    if (file_put_contents($temp_file, $data['html']) === false) {
        echo json_encode(['success' => false, 'error' => 'Failed to write temp file']);
        exit;
    }
    
    // Try to move with sudo (requires passwordless sudo or specific sudoers config)
    $result = shell_exec("sudo mv $temp_file $target_file 2>&1");
    
    if (file_exists($target_file) && !file_exists($temp_file)) {
        shell_exec("sudo chmod 644 $target_file");
        echo json_encode(['success' => true, 'message' => 'UI updated successfully']);
    } else {
        echo json_encode(['success' => false, 'error' => 'Failed to move file. May need manual sudo: ' . $result]);
    }
} else {
    echo json_encode(['success' => false, 'error' => 'Invalid request method']);
}
?>

