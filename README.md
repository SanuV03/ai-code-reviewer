# AI Code Review Assistant

A production-ready, containerized Machine Learning microservice that automates code review by combining static analysis with Retrieval-Augmented Generation (RAG) and Large Language Models.

## Core Architecture
* **Static Analysis Engine:** Multi-language AST parser and Regex factory that calculates cyclomatic complexity and catches standard code smells.
* **RAG Vector Database:** Local FAISS database powered by HuggingFace Transformers for semantic search and retrieval of company coding policies.
* **LLM Context Pipeline:** Context-aware prompts that intelligently inject codebase metrics, static findings, and retrieved documentation into OpenAI's GPT models.
* **Heuristic Scoring:** Deterministic algorithm that calculates systemic confidence scores based on issue severity and RAG matches.

## Tech Stack
* **Backend:** Python 3.10, FastAPI, Uvicorn
* **AI & Machine Learning:** OpenAI API, FAISS, PyTorch (CPU-optimized), HuggingFace `sentence-transformers`
* **DevOps:** Docker, `pytest`

## Getting Started

### Prerequisites
* Docker Desktop running on your machine.
* An OpenAI API Key.

### Installation
1. Clone the repository:
   ```bash
   git clone [https://github.com/SanuV03/ai-code-reviewer.git](https://github.com/SanuV03/ai-code-reviewer.git)
   cd ai-code-reviewer