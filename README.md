# CMPE-297 Assignment 4: A2UI, AGUI, MCP & GenUX

Seven demo applications showcasing next-generation UI paradigms where AI drives the interface.

## Demos

| # | Demo | Technology | Port | Description |
|---|------|-----------|------|-------------|
| 1 | A2UI Static | A2UI | 9001 | AI returns structured JSON mapped to predefined UI components |
| 2 | A2UI Declarative | A2UI | 9002 | AI declares layout constraints, frontend interprets them |
| 3 | A2UI Open-Ended | A2UI | 9003 | AI generates raw HTML/CSS on the fly for arbitrary UIs |
| 4 | AGUI Demo | AGUI | 9004 | Agent GUI with streaming tool calls and real-time status |
| 5 | MCP App | MCP | 9005 | Model Context Protocol server + client for tool integration |
| 6 | JSON Auto-Render | GenUX | 9006 | Paste any JSON and get automatic visualization |
| 7 | Harness Integration | GenUX | 9007 | AI coding harness with live preview and iterative refinement |

## Quick Start

```bash
pip install -r requirements.txt

# Run any demo (each is self-contained with inline HTML frontend)
cd 01_a2ui_static && python app.py      # http://localhost:9001
cd 02_a2ui_declarative && python app.py  # http://localhost:9002
cd 03_a2ui_openended && python app.py    # http://localhost:9003
cd 04_agui_demo && python app.py         # http://localhost:9004
cd 05_mcp_app && python server.py        # MCP server
cd 06_json_render && python app.py       # http://localhost:9006
cd 07_harness_integration && python app.py # http://localhost:9007
```

## Technology Overview

### A2UI (AI-to-UI)
Three modes of AI-driven interface generation:
- **Static**: AI outputs structured JSON schemas mapped to a fixed component library
- **Declarative**: AI declares layout intent and constraints, frontend renders
- **Open-Ended**: AI generates arbitrary HTML/CSS for maximum flexibility

### AGUI (Agent GUI)
Real-time agent execution with streaming tool calls, thought traces, and interactive status panels.

### MCP (Model Context Protocol)
Standardised protocol for connecting AI models to external tools and data sources.

### GenUX (Generative UX)
AI-native interfaces: JSON auto-render for instant data visualization and harness integration for iterative code generation with live preview.

## Video Walkthrough

[Video Walkthrough](https://drive.google.com/file/d/15o4eS_ykj5T11UfawDGIvQnD-aYpegcU/view?usp=sharing)

## Author

Nikita Memane — CMPE-297 Special Topics, Fall 2026
