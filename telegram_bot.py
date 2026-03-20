#!/usr/bin/env python3
"""
Telegram Bot Integration for Multi-Agent CrewAI Team
Controls the CrewAI team via Telegram commands
"""

import os
import sys
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from crewai import Agent, Task, Crew, Process
from langchain_ollama import ChatOllama

# Load environment variables
load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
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

# Store active crews
active_crews = {}

# Helper functions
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
        "🤖 *Multi-Agent CrewAI Bot*\n\n"
        "Hello! I'm your multi-agent CrewAI team assistant.\n\n"
        "Available commands:\n"
        "/start - Show this help message\n"
        "/status - Check bot status\n"
        "/project - Create a new project crew\n"
        "/tasks <description> - Run tasks with your crew\n"
        "/agents - List available agents\n",
        parse_mode="Markdown"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command"""
    await update.message.reply_text(
        "📊 *CrewAI Bot Status*\n\n"
        f"🤖 Model: {OLLAMA_MODEL}\n"
        f"🔗 Ollama URL: {OLLAMA_BASE_URL}\n"
        f"👥 Active Crews: {len(active_crews)}\n\n"
        "Status: ✅ Online",
        parse_mode="Markdown"
    )

async def list_agents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /agents command"""
    agents = [
        "BA - Business Analyst (Requirements analysis)",
        "DEV - Senior Developer (Code implementation)",
        "QC - Quality Control (Testing & validation)",
        "PO - Product Owner (Vision & priorities)"
    ]
    
    await update.message.reply_text(
        "👥 *Available Agents*\n\n" + "\n".join(agents),
        parse_mode="Markdown"
    )

async def create_project_crew(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /project command - Create a new project crew"""
    user_id = update.message.from_user.id
    
    if user_id in active_crews:
        await update.message.reply_text(
            "⚠️ You already have an active crew. Complete it or use /stop to create a new one.",
            parse_mode="Markdown"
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
    
    active_crews[user_id] = crew
    
    await update.message.reply_text(
        "✅ *Project crew created!*\n\n"
        "Your multi-agent team is ready to work.\n"
        "Use /tasks <description> to give your crew a job.",
        parse_mode="Markdown"
    )

async def run_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /tasks command - Run tasks with the crew"""
    user_id = update.message.from_user.id
    
    if user_id not in active_crews:
        await update.message.reply_text(
            "❌ No active crew found. Use /project to create one first.",
            parse_mode="Markdown"
        )
        return
    
    # Get task description from command
    task_description = " ".join(context.args) if context.args else "Complete your assigned tasks"
    
    await update.message.reply_text(
        f"🚀 *Starting crew with task:*\n\n{task_description}\n\n"
        f"*Please wait while your multi-agent team works...*",
        parse_mode="Markdown"
    )
    
    try:
        # Create a specific task for this command
        task = Task(
            description=task_description,
            agent=active_crews[user_id].agents[0],
            expected_output="Task completion report",
        )
        
        # Add task to crew
        active_crews[user_id].tasks.append(task)
        
        # Run the crew
        result = active_crews[user_id].kickoff()
        
        # Send result (truncate if too long)
        result_str = str(result)[:4000]  # Telegram limit
        await update.message.reply_text(
            f"✅ *Task completed!*\n\n{result_str}",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ *Error:* {str(e)}",
            parse_mode="Markdown"
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle general messages"""
    await update.message.reply_text(
        "🤖 I'm a multi-agent CrewAI bot. Use /start to see available commands.",
        parse_mode="Markdown"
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
