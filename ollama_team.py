#!/usr/bin/env python3
"""
Multi-Agent Team using Ollama directly (without CrewAI)
BA, DEV, QC, PO agents collaborate on projects with detailed status tracking
"""

import os
import time
from datetime import datetime
from dotenv import load_dotenv
import requests
import json
import traceback

# Load environment variables
load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "glm-4.7-flash:latest")

# Statistics tracking
workflow_stats = {
    "start_time": None,
    "end_time": None,
    "total_time": 0,
    "agents": {},
    "steps": []
}

def ollama_chat(prompt, model=OLLAMA_MODEL, timeout=300):
    """Send a chat prompt to Ollama and get response"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            start_time = time.time()
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": model,
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "stream": False
                },
                timeout=timeout
            )
            response.raise_for_status()
            result = response.json()
            end_time = time.time()
            
            # Update statistics
            workflow_stats["steps"].append({
                "type": "llm_call",
                "model": model,
                "start_time": datetime.fromtimestamp(start_time).isoformat(),
                "end_time": datetime.fromtimestamp(end_time).isoformat(),
                "duration_seconds": round(end_time - start_time, 2),
                "tokens_used": result.get("usage", {}).get("total_tokens", 0) if "usage" in result else "N/A"
            })
            
            return result.get("message", {}).get("content", str(result))
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                print(f"  Timeout (attempt {attempt + 1}/{max_retries}), retrying...")
                time.sleep(5)
            else:
                return f"Error: Request timed out after {max_retries} attempts"
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"  Error: {e} (attempt {attempt + 1}/{max_retries}), retrying...")
                time.sleep(5)
            else:
                return f"Error: {e}"

def create_agents():
    """Create agent system prompts"""
    return {
        "BA": {
            "role": "Business Analyst",
            "prompt": "You are an expert Business Analyst. Analyze requirements, create user stories, and ensure nothing is missed. Provide detailed specifications.",
            "emoji": "📊"
        },
        "DEV": {
            "role": "Senior Developer",
            "prompt": "You are a Senior Developer. Write clean, efficient code following best practices. Implement solutions based on specifications.",
            "emoji": "💻"
        },
        "QC": {
            "role": "Quality Control Specialist",
            "prompt": "You are a Quality Control Specialist. Create comprehensive tests, find bugs, and ensure quality standards are met.",
            "emoji": "✅"
        },
        "PO": {
            "role": "Product Owner",
            "prompt": "You are a Product Owner. Define vision, prioritize features, and ensure stakeholder satisfaction. Review all deliverables.",
            "emoji": "🎯"
        }
    }

def ba_analyze_requirements(requirements, agent_info):
    """BA analyzes requirements"""
    start_time = time.time()
    workflow_stats["steps"].append({
        "type": "workflow_step",
        "agent": "BA",
        "step": "Analyze requirements",
        "start_time": datetime.fromtimestamp(start_time).isoformat(),
        "status": "started"
    })
    
    agents = create_agents()
    prompt = f"""
{agents['BA']['prompt']}

Analyze these requirements and create detailed specifications:

{requirements}

Please provide:
1. User stories
2. Technical specifications
3. Feature priorities
4. Risk assessment
"""
    result = ollama_chat(prompt)
    
    end_time = time.time()
    workflow_stats["steps"][-1]["end_time"] = datetime.fromtimestamp(end_time).isoformat()
    workflow_stats["steps"][-1]["status"] = "completed"
    workflow_stats["steps"][-1]["duration_seconds"] = round(end_time - start_time, 2)
    
    return result

def dev_design(analysis, agent_info):
    """DEV creates technical design"""
    start_time = time.time()
    workflow_stats["steps"].append({
        "type": "workflow_step",
        "agent": "DEV",
        "step": "Create technical design",
        "start_time": datetime.fromtimestamp(start_time).isoformat(),
        "status": "started"
    })
    
    agents = create_agents()
    prompt = f"""
{agents['DEV']['prompt']}

Review this BA analysis and create technical design:

{analysis}

Please provide:
1. Architecture overview
2. Database schema
3. API design
4. Technology stack recommendations
5. Implementation plan
"""
    result = ollama_chat(prompt)
    
    end_time = time.time()
    workflow_stats["steps"][-1]["end_time"] = datetime.fromtimestamp(end_time).isoformat()
    workflow_stats["steps"][-1]["status"] = "completed"
    workflow_stats["steps"][-1]["duration_seconds"] = round(end_time - start_time, 2)
    
    return result

def dev_implementation(design, agent_info):
    """DEV implements the solution"""
    start_time = time.time()
    workflow_stats["steps"].append({
        "type": "workflow_step",
        "agent": "DEV",
        "step": "Implement solution",
        "start_time": datetime.fromtimestamp(start_time).isoformat(),
        "status": "started"
    })
    
    agents = create_agents()
    prompt = f"""
{agents['DEV']['prompt']}

Based on this technical design, implement the solution:

{design}

Please provide:
1. Implementation steps
2. Code snippets for key components
3. Integration points
4. Deployment considerations
"""
    result = ollama_chat(prompt)
    
    end_time = time.time()
    workflow_stats["steps"][-1]["end_time"] = datetime.fromtimestamp(end_time).isoformat()
    workflow_stats["steps"][-1]["status"] = "completed"
    workflow_stats["steps"][-1]["duration_seconds"] = round(end_time - start_time, 2)
    
    return result

def qc_test(implementation, agent_info):
    """QC creates test plan"""
    start_time = time.time()
    workflow_stats["steps"].append({
        "type": "workflow_step",
        "agent": "QC",
        "step": "Create test plan",
        "start_time": datetime.fromtimestamp(start_time).isoformat(),
        "status": "started"
    })
    
    agents = create_agents()
    prompt = f"""
{agents['QC']['prompt']}

Review this implementation and create comprehensive test plan:

{implementation}

Please provide:
1. Test cases for all features
2. Edge cases to test
3. Error scenarios
4. Performance testing approach
5. Test coverage targets
"""
    result = ollama_chat(prompt)
    
    end_time = time.time()
    workflow_stats["steps"][-1]["end_time"] = datetime.fromtimestamp(end_time).isoformat()
    workflow_stats["steps"][-1]["status"] = "completed"
    workflow_stats["steps"][-1]["duration_seconds"] = round(end_time - start_time, 2)
    
    return result

def po_review(all_deliverables, agent_info):
    """PO reviews all deliverables"""
    start_time = time.time()
    workflow_stats["steps"].append({
        "type": "workflow_step",
        "agent": "PO",
        "step": "Review deliverables",
        "start_time": datetime.fromtimestamp(start_time).isoformat(),
        "status": "started"
    })
    
    agents = create_agents()
    prompt = f"""
{agents['PO']['prompt']}

Review all deliverables and provide final approval:

Requirements Analysis:
{all_deliverables.get('analysis', 'N/A')}

Technical Design:
{all_deliverables.get('design', 'N/A')}

Implementation:
{all_deliverables.get('implementation', 'N/A')}

Test Plan:
{all_deliverables.get('tests', 'N/A')}

Please provide:
1. Overall assessment
2. Priority issues to fix
3. Deployment readiness rating (0-10)
4. Final recommendations
"""
    result = ollama_chat(prompt)
    
    end_time = time.time()
    workflow_stats["steps"][-1]["end_time"] = datetime.fromtimestamp(end_time).isoformat()
    workflow_stats["steps"][-1]["status"] = "completed"
    workflow_stats["steps"][-1]["duration_seconds"] = round(end_time - start_time, 2)
    
    return result

def print_agent_status(agent, step, status="working"):
    """Print agent status with emoji and timestamp"""
    emoji = agent.get("emoji", "🤖")
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if status == "started":
        print(f"\n{emoji} [{agent['role']}] {step}...")
    elif status == "completed":
        print(f"✅ [{agent['role']}] {step} completed!")
    elif status == "error":
        print(f"❌ [{agent['role']}] {step} failed!")
    else:
        print(f"➡️  [{agent['role']}] {step}...")

def print_workflow_status():
    """Print workflow progress status"""
    current_step = len(workflow_stats["steps"])
    total_steps = 4  # BA, DEV (design), DEV (implementation), QC, PO
    
    print(f"\n{'─' * 60}")
    print(f"Workflow Progress: {current_step}/{total_steps} steps completed")
    print(f"{'─' * 60}")
    
    for i, step in enumerate(workflow_stats["steps"], 1):
        if step["type"] == "workflow_step":
            emoji = "🟢" if step["status"] == "completed" else "🟡"
            print(f"{emoji} [{step['agent']}] {step['step']} ({step['duration_seconds']:.1f}s)")

def print_statistics():
    """Print detailed statistics"""
    print("\n" + "=" * 60)
    print("📊 WORKFLOW STATISTICS")
    print("=" * 60)
    
    # Overall stats
    print(f"\n⏱️  Timing:")
    print(f"   Started:    {workflow_stats['start_time']}")
    print(f"   Completed:  {workflow_stats['end_time']}")
    print(f"   Total Time: {workflow_stats['total_time']:.2f} seconds")
    
    # Agent statistics
    print(f"\n👥 Agent Statistics:")
    for agent_name, stats in workflow_stats["agents"].items():
        print(f"   {stats['emoji']} {agent_name} ({stats['role']}):")
        print(f"      - Time: {stats['total_time']:.2f} seconds")
        print(f"      - Steps: {stats['step_count']}")
        if "tokens" in stats:
            print(f"      - Tokens: {stats['tokens']}")
    
    # LLM calls
    print(f"\n🤖 LLM Calls:")
    for i, step in enumerate(workflow_stats["steps"], 1):
        if step["type"] == "llm_call":
            status = "✅" if step["duration_seconds"] < 60 else "⚠️"
            print(f"   {status} Call {i}: {step['model']}")
            print(f"      - Duration: {step['duration_seconds']:.2f}s")
            print(f"      - Tokens: {step['tokens_used']}")
    
    # Per-step timing
    print(f"\n📊 Per-Step Timing:")
    for step in workflow_stats["steps"]:
        if step["type"] == "workflow_step":
            print(f"   {step['agent']}: {step['step']} - {step['duration_seconds']:.1f}s")
    
    print("\n" + "=" * 60)

def run_project_workflow(requirements):
    """Run complete project workflow through all agents"""
    print("=" * 60)
    print(" Multi-Agent Project Workflow")
    print("=" * 60)
    print(f"Model: {OLLAMA_MODEL}")
    print(f"URL: {OLLAMA_BASE_URL}")
    print("=" * 60)
    
    # Initialize statistics
    workflow_stats["start_time"] = datetime.now().isoformat()
    agents = create_agents()
    
    # Initialize agent statistics
    for agent_name, agent_info in agents.items():
        workflow_stats["agents"][agent_name] = {
            "role": agent_info["role"],
            "emoji": agent_info["emoji"],
            "total_time": 0,
            "step_count": 0,
            "tokens": 0
        }
    
    # Step 1: BA analyzes requirements
    print_agent_status(agents["BA"], "Analyzing requirements", "started")
    analysis = ba_analyze_requirements(requirements, agents["BA"])
    print_agent_status(agents["BA"], "Requirements analysis", "completed")
    
    # Update BA stats
    workflow_stats["agents"]["BA"]["step_count"] += 1
    
    # Step 2: DEV creates design
    print_agent_status(agents["DEV"], "Creating technical design", "started")
    design = dev_design(analysis, agents["DEV"])
    print_agent_status(agents["DEV"], "Technical design", "completed")
    
    # Update DEV stats (first DEV task)
    workflow_stats["agents"]["DEV"]["step_count"] += 1
    
    # Step 3: DEV implements
    print_agent_status(agents["DEV"], "Implementing solution", "started")
    implementation = dev_implementation(design, agents["DEV"])
    print_agent_status(agents["DEV"], "Implementation", "completed")
    
    # Update DEV stats (second DEV task)
    workflow_stats["agents"]["DEV"]["step_count"] += 1
    
    # Step 4: QC creates test plan
    print_agent_status(agents["QC"], "Creating test plan", "started")
    tests = qc_test(implementation, agents["QC"])
    print_agent_status(agents["QC"], "Test plan", "completed")
    
    # Update QC stats
    workflow_stats["agents"]["QC"]["step_count"] += 1
    
    # Step 5: PO reviews
    print_agent_status(agents["PO"], "Reviewing deliverables", "started")
    final_review = po_review({
        'analysis': analysis,
        'design': design,
        'implementation': implementation,
        'tests': tests
    }, agents["PO"])
    print_agent_status(agents["PO"], "Review", "completed")
    
    # Update PO stats
    workflow_stats["agents"]["PO"]["step_count"] += 1
    
    # Finalize statistics
    workflow_stats["end_time"] = datetime.now().isoformat()
    workflow_stats["total_time"] = time.time() - workflow_stats["start_time"]
    
    print("\n" + "=" * 60)
    print(" Project Workflow Complete!")
    print("=" * 60)
    
    # Print workflow status
    print_workflow_status()
    
    # Print statistics
    print_statistics()
    
    return {
        'analysis': analysis,
        'design': design,
        'implementation': implementation,
        'tests': tests,
        'final_review': final_review
    }

def main():
    """Main function"""
    print("=" * 60)
    print(" Multi-Agent Ollama Team")
    print("=" * 60)
    print(f"Model: {OLLAMA_MODEL}")
    print(f"URL: {OLLAMA_BASE_URL}")
    print("=" * 60)
    
    # Test project
    requirements = """
Create a task management web application with:
- User authentication (register, login, logout)
- Create, read, update, delete tasks
- Task categorization and tagging
- Priority levels and due dates
- Search and filter functionality
- Dashboard with statistics
"""
    
    print("\nStarting project workflow...")
    result = run_project_workflow(requirements)
    
    print("\n\n=== FINAL REVIEW ===")
    print(result['final_review'])

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        traceback.print_exc()
        print_statistics()
