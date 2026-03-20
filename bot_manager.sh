#!/bin/bash
# Bot Manager Script

cd "$(dirname "$0")"

case "$1" in
    start)
        echo "Starting Multi-Agent CrewAI Telegram Bot..."
        nohup python3 telegram_bot.py > bot.log 2>&1 &
        echo "Bot started with PID $!"
        echo "Use 'tail -f bot.log' to see logs"
        ;;
    stop)
        echo "Stopping bot..."
        pkill -f "python3 telegram_bot.py"
        echo "Bot stopped"
        ;;
    status)
        if pgrep -f "python3 telegram_bot.py" > /dev/null; then
            echo "✅ Bot is running"
            ps aux | grep "python3 telegram_bot.py" | grep -v grep
        else
            echo "❌ Bot is not running"
        fi
        ;;
    log)
        tail -n 50 bot.log
        ;;
    *)
        echo "Multi-Agent CrewAI Telegram Bot Manager"
        echo ""
        echo "Usage: $0 {start|stop|status|log}"
        echo ""
        echo "Commands:"
        echo "  start  - Start the bot in background"
        echo "  stop   - Stop the bot"
        echo "  status - Check bot status"
        echo "  log    - Show bot logs"
        ;;
esac
