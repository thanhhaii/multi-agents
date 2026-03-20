# Multi-Agent CrewAI Team

This project demonstrates a multi-agent AI team with 4 specialized agents:
- **BA (Business Analyst)**: Analyzes requirements and creates specifications
- **DEV (Senior Developer)**: Implements solutions with clean code
- **QC (Quality Control)**: Tests and validates the solution
- **PO (Product Owner)**: Manages product vision and priorities

## Setup

### Prerequisites
- Python 3.8+
- Ollama running on your server
- Required Python packages

### Configuration

1. The `.env` file is already configured with your Ollama server details.

## Usage

### Run the Multi-Agent Workflow

```bash
cd /home/multi-agent
python3 ollama_team.py
```

### Start the Multi-Agent Team with a Custom Project

```bash
python3 -c "
from ollama_team import *
result = run_project_workflow('Your project description here')
print(result)
"
```

## Architecture

The team uses a sequential workflow:
1. **Requirement Analysis** (BA) → 2. **Design** (DEV) → 3. **Implementation** (DEV) → 4. **Testing** (QC) → 5. **Review** (PO)

## Available Ollama Models

Based on your server:
- `glm-4.7-flash:latest` (default, fast)
- `qwen3-coder-next:latest` (more capable, slower)

To switch models, update the `.env` file:
```env
OLLAMA_MODEL=qwen3-coder-next:latest
```

## Notes

- The agents work together in a coordinated workflow
- Each agent has a specific role and expertise
- Tasks are executed sequentially for clear workflow management
- The team provides comprehensive reviews with ratings and recommendations
