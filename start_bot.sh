#!/bin/bash
# Telegram Bot Startup Script

cd "$(dirname "$0")"

echo "====== Multi-Agent CrewAI Telegram Bot ======"
echo ""
echo "Starting bot..."
echo ""

python3 telegram_bot.py
