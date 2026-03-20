#!/bin/bash
# Quickstart script for the Multi-Agent CrewAI Team

echo "=========================================="
echo "Multi-Agent CrewAI Team Quickstart"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

echo ""
echo "=========================================="
echo "Starting CrewAI Team..."
echo "=========================================="
echo ""

python3 crewai_demo.py
