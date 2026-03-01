# Personal AI Employee - Project Context

## Directory Overview

This repository contains documentation and Qwen Code skills for building a **Personal AI Employee** - an autonomous AI agent system that manages personal and business affairs 24/7 using a local-first, agent-driven architecture.

The project is part of a hackathon initiative where participants build "Digital FTEs" (Full-Time Equivalents) - AI agents that function as autonomous employees.

## Key Files

| File | Purpose |
|------|---------|
| `Employee.md` | Comprehensive architectural blueprint (1081 lines) covering the full system design, including Watchers, MCP servers, Ralph Wiggum loops, and security architecture |
| `skills-lock.json` | Skills versioning manifest tracking installed Qwen Code skills |
| `.qwen/skills/` | Directory containing installed Qwen Code skill definitions |
| `QWEN.md` | This context file for Qwen Code interactions |

## Installed Skills

### browsing-with-playwright
Browser automation skill using Playwright MCP server:
- Navigate websites, fill forms, click elements
- Take screenshots and extract data
- Run via `npx @playwright/mcp@latest --port 8808 --shared-browser-context`
- See `.qwen/skills/browsing-with-playwright/SKILL.md` for usage details

## Architecture Overview (from Employee.md)

The AI Employee system follows a **Perception → Reasoning → Action** architecture:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Perception    │     │   Reasoning     │     │    Action       │
│   (Watchers)    │────▶│   (Qwen Code)   │────▶│   (MCP Servers) │
│ - Gmail         │     │ - File System   │     │ - Email         │
│ - WhatsApp      │     │ - Task Planning │     │ - Browser       │
│ - File System   │     │ - Ralph Loop    │     │ - Payments      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   Memory/GUI    │
                        │   (Obsidian)    │
                        │ - Dashboard.md  │
                        │ - Company_      │
                        │   Handbook.md   │
                        └─────────────────┘
```

### Core Components

1. **Watchers** - Lightweight Python scripts that monitor Gmail, WhatsApp, and file systems
2. **Qwen Code** - The reasoning engine that processes tasks and creates plans
3. **MCP Servers** - Model Context Protocol servers for external actions
4. **Obsidian Vault** - Local Markdown knowledge base serving as GUI and memory
5. **Ralph Wiggum Loop** - A stop hook pattern for autonomous multi-step task completion

## Hackathon Tiers

| Tier | Description | Time |
|------|-------------|------|
| **Bronze** | Foundation: Obsidian vault, one watcher, basic folder structure | 8-12 hours |
| **Silver** | Functional: Multiple watchers, MCP server, HITL workflow | 20-30 hours |
| **Gold** | Autonomous: Full integration, Odoo accounting, social media, audit logging | 40+ hours |
| **Platinum** | Production: Cloud deployment, vault sync, 24/7 operation | 60+ hours |

## Usage

### For Qwen Code Interactions

When working with this project:

1. **Reference Employee.md** for architectural guidance and implementation patterns
2. **Use installed skills** (e.g., `browsing-with-playwright`) for web automation tasks
3. **Follow the Watcher pattern** when creating new monitoring scripts
4. **Implement MCP servers** for external system integrations
5. **Use Obsidian vault structure** for task management:
   - `/Inbox` - New items
   - `/Needs_Action` - Pending tasks
   - `/Done` - Completed tasks
   - `/Pending_Approval` - Awaiting human approval

### Key Commands

```bash
# Verify Qwen Code setup
qwen --version

# Start Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify server
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py
```

## Security Notes

- Never store credentials in plain text or in Obsidian vault
- Use environment variables for API keys
- Implement dry-run mode for all action scripts
- Maintain audit logs for all AI actions
- Use separate sandbox accounts during development

## Resources

- **Research Meetings**: Wednesdays 10:00 PM on Zoom
- **YouTube**: https://www.youtube.com/@panaversity
- **Reference**: Ralph Wiggum pattern - https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
