#!/usr/bin/env python3
"""
Multi-Agent CrewAI Team: BA, DEV, QC, PO
Uses Ollama for LLM processing
"""

import os
import sys
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process

# Load environment variables
load_dotenv()

# Set OpenAI API key (required by CrewAI even for Ollama)
os.environ.setdefault("OPENAI_API_KEY", "not-needed-for-ollama")
os.environ.setdefault("OPENAI_API_BASE", "http://165.245.130.66:11434/v1")

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://165.245.130.66:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "glm-4.7-flash:latest")

def create_ba_agent():
    """Business Analyst Agent - Analyzes requirements and creates specifications"""
    return Agent(
        role="Business Analyst",
        goal="Analyze business requirements and create detailed specifications",
        backstory="""You are an experienced Business Analyst with 10+ years of experience.
        You excel at gathering requirements, creating user stories, and translating business needs
        into technical specifications. You're meticulous and ensure nothing is missed.""",
        llm=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        verbose=True,
        allow_delegation=False,
    )

def create_dev_agent():
    """Developer Agent - Implements the solution"""
    return Agent(
        role="Senior Developer",
        goal="Write clean, efficient, and well-documented code",
        backstory="""You are a Senior Developer with expertise in Python, JavaScript, and modern
        frameworks. You write maintainable code, follow best practices, and love solving
        complex technical challenges. You also mentor junior developers.""",
        llm=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        verbose=True,
        allow_delegation=False,
    )

def create_qc_agent():
    """Quality Control Agent - Tests and validates the solution"""
    return Agent(
        role="Quality Control Specialist",
        goal="Ensure the highest quality of deliverables through thorough testing",
        backstory="""You are a meticulous QC Specialist who never misses bugs. You create
        comprehensive test plans, perform thorough testing, and ensure all requirements
        are met before deployment. You're the gatekeeper of quality.""",
        llm=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        verbose=True,
        allow_delegation=False,
    )

def create_po_agent():
    """Product Owner Agent - Manages the product vision and priorities"""
    return Agent(
        role="Product Owner",
        goal="Define product vision, prioritize features, and ensure stakeholder satisfaction",
        backstory="""You are a visionary Product Owner who understands both business and
        technology. You prioritize features based on value, manage the backlog, and ensure
        the team delivers what truly matters to stakeholders. You're the voice of the customer.""",
        llm=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        verbose=True,
        allow_delegation=True,
    )

def create_project_workflow():
    """Create a sample project workflow for a web application"""
    
    # Create agents
    ba = create_ba_agent()
    dev = create_dev_agent()
    qc = create_qc_agent()
    po = create_po_agent()
    
    # Define tasks
    task1_requirement_analysis = Task(
        description="""
        Analyze the project requirements for a task management web application.
        Create detailed user stories, use cases, and technical specifications.
        
        Requirements:
        - User authentication (register, login, logout)
        - Create, read, update, delete tasks
        - Task categorization and tagging
        - Priority levels and due dates
        - Search and filter functionality
        - Dashboard with statistics
        """,
        agent=ba,
        expected_output="Detailed requirements document with user stories, use cases, and technical specifications",
    )
    
    task2_design_review = Task(
        description="""
        Review the technical specifications and create a technical design document.
        Include architecture overview, database schema, API endpoints, and technology stack.
        """,
        agent=dev,
        expected_output="Technical design document with architecture, database schema, and API documentation",
    )
    
    task3_implementation = Task(
        description="""
        Implement the task management application based on the technical design.
        Use React for frontend and Node.js for backend. Follow best practices and write clean code.
        """,
        agent=dev,
        expected_output="Working React and Node.js application with all features implemented",
    )
    
    task4_testing = Task(
        description="""
        Create comprehensive test cases for the application. Test all user stories, edge cases,
        and error scenarios. Ensure 80%+ code coverage.
        """,
        agent=qc,
        expected_output="Test suite with 80%+ coverage and detailed test report",
    )
    
    task5_review = Task(
        description="""
        Review the implementation and test results. Ensure all requirements are met and
        the quality is acceptable for deployment. Prioritize any remaining issues.
        """,
        agent=po,
        expected_output="Final review report with deployment readiness assessment",
    )
    
    task6_deployment = Task(
        description="""
        Prepare the application for deployment. Create deployment documentation, setup scripts,
        and ensure everything is ready for production.
        """,
        agent=dev,
        expected_output="Deployment-ready application with documentation and setup scripts",
    )
    
    # Create the crew
    crew = Crew(
        agents=[po, ba, dev, qc],
        tasks=[task1_requirement_analysis, task2_design_review, task3_implementation, task4_testing, task5_review, task6_deployment],
        process=Process.sequential,
        verbose=True,
        memory=False,  # Disable memory to avoid OpenAI dependencies
    )
    
    return crew

def main():
    """Main function to run the crew"""
    print("=" * 60)
    print("Multi-Agent CrewAI Team: BA, DEV, QC, PO")
    print("=" * 60)
    print(f"Using Ollama model: {OLLAMA_MODEL}")
    print(f"Ollama URL: {OLLAMA_BASE_URL}")
    print("=" * 60)
    print()
    
    try:
        crew = create_project_workflow()
        
        # Run the crew
        result = crew.kickoff()
        
        print()
        print("=" * 60)
        print("Crew execution completed!")
        print("=" * 60)
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
