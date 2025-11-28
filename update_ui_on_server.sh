#!/bin/bash
# Script to update UI file on server
# Run this on the server: bash update_ui_on_server.sh

cd /opt/devops-server

# Download or create the update script
cat > /tmp/update_ui_final.py << 'PYEOF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys

# Read content from stdin
content = sys.stdin.read()

with open('/opt/devops-server/public/ipconfig/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ File updated successfully")
print(f"File size: {len(content)} bytes")
print(f"Has footer: {'footer' in content}")
print(f"Has 'ผู้เข้าแข่งขัน': {'ผู้เข้าแข่งขัน' in content}")
PYEOF

chmod +x /tmp/update_ui_final.py

echo "📋 Script created at /tmp/update_ui_final.py"
echo "💡 To update the file, run:"
echo "   cat ipconfig_ui.html | sudo python3 /tmp/update_ui_final.py"
echo ""
echo "   Or upload the file first, then:"
echo "   sudo python3 /tmp/update_ui_final.py < ipconfig_ui.html"

