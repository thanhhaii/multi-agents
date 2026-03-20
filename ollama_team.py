#!/usr/bin/env python3
"""
Multi-Agent Team using Ollama directly (without CrewAI)
BA, DEV, QC, PO agents collaborate on projects
"""

import os
import time
from dotenv import load_dotenv
import requests
import json

# Load environment variables
load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "glm-4.7-flash:latest")

def ollama_chat(prompt, model=OLLAMA_MODEL, timeout=300):
    """Send a chat prompt to Ollama and get response"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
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
            "prompt": "You are an expert Business Analyst. Analyze requirements, create user stories, and ensure nothing is missed. Provide detailed specifications."
        },
        "DEV": {
            "role": "Senior Developer",
            "prompt": "You are a Senior Developer. Write clean, efficient code following best practices. Implement solutions based on specifications."
        },
        "QC": {
            "role": "Quality Control Specialist",
            "prompt": "You are a Quality Control Specialist. Create comprehensive tests, find bugs, and ensure quality standards are met."
        },
        "PO": {
            "role": "Product Owner",
            "prompt": "You are a Product Owner. Define vision, prioritize features, and ensure stakeholder satisfaction. Review all deliverables."
        }
    }

def ba_analyze_requirements(requirements):
    """BA analyzes requirements"""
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
    return ollama_chat(prompt)

def dev_design(analysis):
    """DEV creates technical design"""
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
    return ollama_chat(prompt)

def dev_implementation(design):
    """DEV implements the solution"""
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
    return ollama_chat(prompt)

def qc_test(implementation):
    """QC creates test plan"""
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
    return ollama_chat(prompt)

def po_review(all_deliverables):
    """PO reviews all deliverables"""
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
    return ollama_chat(prompt)

def run_project_workflow(requirements):
    """Run complete project workflow through all agents"""
    print("=" * 60)
    print("Multi-Agent Project Workflow")
    print("=" * 60)
    
    # Step 1: BA analyzes requirements
    print("\n[BA] Analyzing requirements...")
    analysis = ba_analyze_requirements(requirements)
    print("Analysis complete!")
    
    # Step 2: DEV creates design
    print("\n[DEV] Creating technical design...")
    design = dev_design(analysis)
    print("Design complete!")
    
    # Step 3: DEV implements
    print("\n[DEV] Implementing solution...")
    implementation = dev_implementation(design)
    print("Implementation complete!")
    
    # Step 4: QC creates test plan
    print("\n[QC] Creating test plan...")
    tests = qc_test(implementation)
    print("Test plan complete!")
    
    # Step 5: PO reviews
    print("\n[PO] Reviewing deliverables...")
    final_review = po_review({
        'analysis': analysis,
        'design': design,
        'implementation': implementation,
        'tests': tests
    })
    print("Review complete!")
    
    print("\n" + "=" * 60)
    print("Project Workflow Complete!")
    print("=" * 60)
    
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
    print("Multi-Agent Ollama Team")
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
    main()
