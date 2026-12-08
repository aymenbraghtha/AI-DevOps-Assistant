# AI DevOps Assistant – V2.0

## Intelligent AIOps Platform

**Author:** Aymen Braghtha

### Project Overview

AI DevOps Assistant is an intelligent AIOps platform designed to automate infrastructure incident detection, AI-assisted root cause analysis, alert management and operational monitoring.

The platform combines DevOps automation, local artificial intelligence and Retrieval-Augmented Generation (RAG).

### Key Features

- Automated infrastructure log analysis
- Incremental log processing
- AI-powered root cause analysis
- RAG-based technical recommendations
- Individual incident deduplication
- SHA-256 incident fingerprinting
- Incident lifecycle management
- Persistent alert storage
- Automated n8n workflows
- Interactive monitoring dashboard
- MTTA and MTTR performance metrics
- Log checkpoint management
- Database backup and persistence

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| Streamlit | Monitoring dashboard |
| Ollama | Local artificial intelligence |
| Llama 3.2 | Language model |
| RAG | Knowledge retrieval |
| n8n | Workflow automation |
| SQLite | Persistent storage |
| Docker | Containerization |
| Docker Compose | Service orchestration |

### System Architecture

```mermaid
flowchart TD
    A[Infrastructure Logs] --> B[FastAPI Backend]
    B --> C[Incident Detection]
    C --> D[n8n Automation]
    D --> E[Incident Deduplication]
    E --> F[RAG Engine]
    G[Knowledge Base] --> F
    F --> H[Ollama LLM]
    H --> I[Incident Report]
    I --> J[SQLite Database]
    J --> B
    B --> K[Streamlit Dashboard]
```

### Main Project Structure

```text
AI-DevOps-Assistant/
├── api_devops.py
├── alert_manager.py
├── dashboard_pro.py
├── rag_engine.py
├── rag_assistant.py
├── knowledge_base/
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── linux.log
├── test_api.py
├── test_ollama.py
└── README.md
```

### Incident Lifecycle

```mermaid
flowchart LR
    A[OPEN] --> B[ACKNOWLEDGED]
    B --> C[IN_PROGRESS]
    C --> D[RESOLVED]
    A --> D
    B --> D
```

### Installation

Prerequisites:

- Docker Desktop
- Docker Compose
- Ollama
- Llama 3.2 model

Download the AI model:

```bash
ollama pull llama3.2:3b
```

Start the platform:

```bash
docker compose up -d --build
```

Verify the services:

```bash
docker compose ps
```

### Application Access

| Service | URL |
|---|---|
| Dashboard | http://localhost:8502 |
| FastAPI Swagger | http://localhost:8004/docs |
| n8n | http://localhost:5678 |

### Performance Monitoring

The platform provides operational indicators including:

- Total alerts
- Active alerts
- Resolved alerts
- Mean Time to Acknowledge (MTTA)
- Mean Time to Resolve (MTTR)

### Validation

Functional tests have covered:

- Docker service availability
- Database persistence
- Incident detection
- Incident deduplication
- Incremental log processing
- Checkpoint persistence
- Automated alert generation
- Recovery after log file size reduction
- Duplicate prevention after log rotation

### Known Limitations

- File identity change detection during log rotation requires further validation under Docker Desktop on Windows.
- AI-generated recommendations require human verification.
- Production security, scalability and load testing remain outside the current prototype scope.
- Reproducing the automation on a new installation requires the n8n workflow configuration.

### Project Status

**Version:** 2.0

**Status:** Functional prototype validated in a local containerized environment.

### Author

Aymen Braghtha

DevOps / SRE – AI & Infrastructure Automation

