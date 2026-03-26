#!/bin/bash
set -e

echo "=== KOL CRM 生产部署 ==="

# Check .env.prod exists
if [ ! -f .env.prod ]; then
    echo "❌ 请先创建 .env.prod 文件："
    echo "   cp .env.prod.example .env.prod"
    echo "   然后修改里面的配置值"
    exit 1
fi

# Source domain from .env.prod
DOMAIN=$(grep "^DOMAIN=" .env.prod | cut -d= -f2)
if [ -z "$DOMAIN" ] || [ "$DOMAIN" = "crm.yourdomain.com" ]; then
    echo "❌ 请在 .env.prod 中设置你的域名 DOMAIN=xxx (无域名可设置 :80 使用 HTTP 模式)"
    exit 1
fi

# Determine access URL based on DOMAIN value
if [ "$DOMAIN" = ":80" ]; then
    # EC2 IMDSv2: need token first
    IMDS_TOKEN=$(curl -s --connect-timeout 2 -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 30" 2>/dev/null)
    SERVER_IP=$(curl -s --connect-timeout 2 -H "X-aws-ec2-metadata-token: $IMDS_TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null)
    [ -z "$SERVER_IP" ] && SERVER_IP=$(hostname -I | awk '{print $1}')
    ACCESS_URL="http://${SERVER_IP}:3000"
    echo "→ HTTP 模式 (无域名), IP: $SERVER_IP"
else
    ACCESS_URL="https://$DOMAIN"
    echo "→ 域名: $DOMAIN"
fi
export DOMAIN

echo "→ 构建并启动服务..."
docker compose -f docker-compose.prod.yml up -d --build

echo ""
echo "✅ 部署完成！"
echo "   访问地址: $ACCESS_URL"
echo ""
echo "   查看日志: docker compose -f docker-compose.prod.yml logs -f"
echo "   停止服务: docker compose -f docker-compose.prod.yml down"
