# Career Studio

A production-ready Streamlit app for career planning, role coaching, and project decomposition using the Anthropic API.

## Features

- 3 career-focused chains: Career, Roadmap, Project
- Suggested prompts and career templates
- Session history export as JSON
- Production-ready request retry handling
- Environment variable support for API key
- Docker container ready for deployment

## Requirements

- Python 3.11+
- Anthropic API key

## Setup

```bash
python -m pip install -r requirements.txt
```

## Run locally

```bash
streamlit run app.py
```

## Environment

Set your Anthropic API key with:

```bash
set ANTHROPIC_API_KEY=sk-ant-...
```

or enter the key in the sidebar.

## Docker

```bash
docker build -t career-studio .
docker run -p 8501:8501 career-studio
```
