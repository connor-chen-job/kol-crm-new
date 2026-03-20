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
    echo "❌ 请在 .env.prod 中设置你的域名 DOMAIN=xxx"
    exit 1
fi

echo "→ 域名: $DOMAIN"
export DOMAIN

echo "→ 构建并启动服务..."
docker compose -f docker-compose.prod.yml up -d --build

echo ""
echo "✅ 部署完成！"
echo "   访问地址: https://$DOMAIN"
echo ""
echo "   查看日志: docker compose -f docker-compose.prod.yml logs -f"
echo "   停止服务: docker compose -f docker-compose.prod.yml down"
