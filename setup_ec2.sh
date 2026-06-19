#!/bin/bash
# ─────────────────────────────────────────────────────────────
# AWS EC2 Setup Script for Campaigns MCP Server (Ubuntu)
# Run this script ONCE after SSHing into your EC2 instance
# Usage: bash setup_ec2.sh
# ─────────────────────────────────────────────────────────────

set -e  # Exit on any error

echo "=== [1/6] Updating system packages ==="
sudo apt-get update -y

echo "=== [2/6] Installing Python 3 and pip ==="
sudo apt-get install -y python3 python3-pip git

echo "=== [3/6] Creating app directory ==="
mkdir -p /home/ubuntu/mcp_automation
cd /home/ubuntu/mcp_automation

echo "=== [4/6] Installing Python dependencies ==="
pip3 install fastapi "uvicorn[standard]" httpx mcp --break-system-packages

echo "=== [5/6] Setting up systemd service ==="
sudo tee /etc/systemd/system/campaigns-mcp.service > /dev/null <<'EOF'
[Unit]
Description=Campaigns MCP Automation Server
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/mcp_automation
ExecStart=/usr/bin/python3 /home/ubuntu/mcp_automation/server.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

echo "=== [6/6] Enabling and starting the service ==="
sudo systemctl daemon-reload
sudo systemctl enable campaigns-mcp
sudo systemctl start campaigns-mcp

echo ""
echo "========================================"
echo " Deployment Complete!"
echo " Server is running on port 8000"
echo " Check status: sudo systemctl status campaigns-mcp"
echo " View logs:    sudo journalctl -u campaigns-mcp -f"
echo "========================================"
