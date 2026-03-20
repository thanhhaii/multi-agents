#!/usr/bin/env python3
"""
Telegram Bot Integration for Multi-Agent CrewAI Team
Controls the CrewAI team via Telegram commands with status tracking
"""

import os
import sys
import asyncio
import time
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from crewai import Agent, Task, Crew, Process
from langchain_ollama import ChatOllama

# Load environment variables
load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "glm-4.7-flash:latest")

# Set OpenAI API key (required by CrewAI even for Ollama)
os.environ.setdefault("OPENAI_API_KEY", "not-needed-for-ollama")
os.environ.setdefault("OPENAI_API_BASE", OLLAMA_BASE_URL)

# Initialize the LLM
llm = ChatOllama(
    base_url=OLLAMA_BASE_URL,
    model=OLLAMA_MODEL,
    temperature=0.7,
)

# Bot configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8653461556:AAGaJy-G4xCAALHKwaYTivfH6cIYMiwJcjo")

# Store active crews and their status
active_crews = {}
workflow_status = {}

def create_ba_agent():
    """Business Analyst Agent"""
    return Agent(
        role="Business Analyst",
        goal="Analyze business requirements and create detailed specifications",
        backstory="You are an experienced Business Analyst with 10+ years of experience.",
        llm=llm,
        verbose=False,
    )

def create_dev_agent():
    """Developer Agent"""
    return Agent(
        role="Senior Developer",
        goal="Write clean, efficient, and well-documented code",
        backstory="You are a Senior Developer with expertise in modern frameworks.",
        llm=llm,
        verbose=False,
    )

def create_qc_agent():
    """Quality Control Agent"""
    return Agent(
        role="Quality Control Specialist",
        goal="Ensure the highest quality of deliverables through thorough testing",
        backstory="You are a meticulous QC Specialist who never misses bugs.",
        llm=llm,
        verbose=False,
    )

def create_po_agent():
    """Product Owner Agent"""
    return Agent(
        role="Product Owner",
        goal="Define product vision, prioritize features, and ensure stakeholder satisfaction",
        backstory="You are a visionary Product Owner who understands both business and technology.",
        llm=llm,
        verbose=False,
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "*🤖 Multi-Agent CrewAI Bot*\n\n"
        "Hello! I'm your multi-agent CrewAI team assistant.\n\n"
        "Available commands:\n"
        "/start - Show this help message\n"
        "/status - Check bot status\n"
        "/project - Create a new project crew\n"
        "/tasks <description> - Run tasks with your crew\n"
        "/agents - List available agents\n"
        "/stats - Show workflow statistics",
        parse_mode=ParseMode.MARKDOWN
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command"""
    active_count = len(active_crews)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    await update.message.reply_text(
        f"*📊 CrewAI Bot Status*\n\n"
        f"🤖 Model: {OLLAMA_MODEL}\n"
        f"🔗 Ollama URL: {OLLAMA_BASE_URL}\n"
        f"👥 Active Crews: {active_count}\n"
        f"⏰ Current Time: {current_time}\n\n"
        "Status: ✅ Online",
        parse_mode=ParseMode.MARKDOWN
    )

async def list_agents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /agents command"""
    agents = [
        "📊 BA - Business Analyst (Requirements analysis)",
        "💻 DEV - Senior Developer (Code implementation)",
        "✅ QC - Quality Control (Testing & validation)",
        "🎯 PO - Product Owner (Vision & priorities)"
    ]
    
    await update.message.reply_text(
        "*👥 Available Agents*\n\n" + "\n".join(agents),
        parse_mode=ParseMode.MARKDOWN
    )

async def create_project_crew(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /project command - Create a new project crew"""
    user_id = update.message.from_user.id
    
    if user_id in active_crews:
        await update.message.reply_text(
            "⚠️ You already have an active crew. Complete it or use /stop to create a new one.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # Create agents
    ba = create_ba_agent()
    dev = create_dev_agent()
    qc = create_qc_agent()
    po = create_po_agent()
    
    # Create tasks
    task1 = Task(
        description="Analyze the project requirements and create user stories.",
        agent=ba,
        expected_output="Detailed requirements document with user stories",
    )
    
    task2 = Task(
        description="Implement the solution based on the requirements.",
        agent=dev,
        expected_output="Working implementation code",
    )
    
    task3 = Task(
        description="Test the implementation and ensure quality.",
        agent=qc,
        expected_output="Test results and quality report",
    )
    
    task4 = Task(
        description="Review the project and approve for deployment.",
        agent=po,
        expected_output="Final review and deployment approval",
    )
    
    # Create crew
    crew = Crew(
        agents=[ba, dev, qc, po],
        tasks=[task1, task2, task3, task4],
        process=Process.sequential,
        verbose=False,
    )
    
    active_crews[user_id] = {
        "crew": crew,
        "status": "idle",
        "start_time": datetime.now().isoformat(),
        "stats": {
            "total_time": 0,
            "agents": {},
            "steps": []
        }
    }
    
    await update.message.reply_text(
        "*✅ Project crew created!*\n\n"
        "Your multi-agent team is ready to work.\n"
        "Use /tasks <description> to give your crew a job.",
        parse_mode=ParseMode.MARKDOWN
    )

def print_workflow_status(stats, step_name, agent_name, status="working"):
    """Print workflow status"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    emoji = {
        "working": "➡️",
        "completed": "✅",
        "error": "❌"
    }.get(status, "➡️")
    
    if status == "working":
        print(f"{timestamp} {emoji} [{agent_name}] {step_name}...")
    else:
        print(f"{timestamp} {emoji} [{agent_name}] {step_name} completed!")
    
    # Update stats
    stats["steps"].append({
        "step": step_name,
        "agent": agent_name,
        "status": status,
        "timestamp": timestamp
    })

async def run_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /tasks command - Run tasks with the crew"""
    user_id = update.message.from_user.id
    
    if user_id not in active_crews:
        await update.message.reply_text(
            "❌ No active crew found. Use /project to create one first.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # Get task description from command
    task_description = " ".join(context.args) if context.args else "Complete your assigned tasks"
    
    # Update status
    active_crews[user_id]["status"] = "working"
    active_crews[user_id]["start_time"] = datetime.now().isoformat()
    
    # Send starting message
    start_msg = await update.message.reply_text(
        f"*🚀 Starting crew with task:*\n\n"
        f"{task_description}\n\n"
        f"*Please wait while your multi-agent team works...*",
        parse_mode=ParseMode.MARKDOWN
    )
    
    # Show status updates
    await update.message.reply_text(
        "*🤖 Workflow Progress:*\n\n"
        "1️⃣ [BA] Analyzing requirements...\n"
        "2️⃣ [DEV] Creating technical design...\n"
        "3️⃣ [DEV] Implementing solution...\n"
        "4️⃣ [QC] Creating test plan...\n"
        "5️⃣ [PO] Reviewing deliverables...",
        parse_mode=ParseMode.MARKDOWN
    )
    
    try:
        crew_info = active_crews[user_id]
        crew = crew_info["crew"]
        stats = crew_info["stats"]
        
        # Create a specific task for this command
        task = Task(
            description=task_description,
            agent=crew.agents[0],
            expected_output="Task completion report",
        )
        
        # Add task to crew
        crew.tasks.append(task)
        
        # Record start time
        stats["start_time"] = datetime.now()
        
        # Run the crew
        result = crew.kickoff()
        
        # Record end time and calculate duration
        stats["end_time"] = datetime.now()
        stats["total_time"] = (stats["end_time"] - stats["start_time"]).total_seconds()
        
        # Update status
        active_crews[user_id]["status"] = "completed"
        
        # Send result (truncate if too long)
        result_str = str(result)[:3500]  # Telegram limit
        
        # Send completion message with stats
        completion_msg = (
            f"*✅ Task completed!*\n\n"
            f"*Duration:* {stats['total_time']:.1f} seconds\n"
            f"*Agents involved:* {len(crew.agents)}\n"
            f"*Steps completed:* {len(stats['steps'])}\n\n"
            f"*Results:*\n{result_str}"
        )
        
        await update.message.reply_text(
            completion_msg,
            parse_mode=ParseMode.MARKDOWN
        )
        
    except Exception as e:
        active_crews[user_id]["status"] = "error"
        error_msg = f"❌ *Error:* {str(e)}\n\n*Please check the logs for more details.*"
        await update.message.reply_text(
            error_msg,
            parse_mode=ParseMode.MARKDOWN
        )

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command - Show workflow statistics"""
    user_id = update.message.from_user.id
    
    if user_id not in active_crews:
        await update.message.reply_text(
            "❌ No crew found. Use /project to create one first.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    crew_info = active_crews[user_id]
    stats = crew_info.get("stats", {})
    
    start_time = stats.get("start_time", "N/A")
    end_time = stats.get("end_time", "N/A")
    total_time = stats.get("total_time", 0)
    
    await update.message.reply_text(
        f"*📊 Workflow Statistics:*\n\n"
        f"*Start Time:* {start_time}\n"
        f"*End Time:* {end_time}\n"
        f"*Total Time:* {total_time:.1f} seconds\n"
        f"*Steps Completed:* {len(stats.get('steps', []))}\n\n"
        f"*Status:* {crew_info.get('status', 'unknown').upper()}",
        parse_mode=ParseMode.MARKDOWN
    )

async def stop_crew(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stop command - Stop current crew and start new one"""
    user_id = update.message.from_user.id
    
    if user_id not in active_crews:
        await update.message.reply_text(
            "❌ No active crew found.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    del active_crews[user_id]
    
    await update.message.reply_text(
        "*✅ Crew stopped.*\n\n"
        "You can now create a new crew with /project.",
        parse_mode=ParseMode.MARKDOWN
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle general messages"""
    await update.message.reply_text(
        "🤖 I'm a multi-agent CrewAI bot. Use /start to see available commands.",
        parse_mode=ParseMode.MARKDOWN
    )

def main():
    """Main function to start the Telegram bot"""
    print("🤖 Starting Multi-Agent CrewAI Telegram Bot...")
    print(f"📡 Model: {OLLAMA_MODEL}")
    print(f"🔗 Ollama URL: {OLLAMA_BASE_URL}")
    print()
    
    # Create the application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("agents", list_agents))
    application.add_handler(CommandHandler("project", create_project_crew))
    application.add_handler(CommandHandler("tasks", run_tasks))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("stop", stop_crew))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ Bot started successfully!")
    print("📱 Ready to receive commands!")
    
    # Run the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
