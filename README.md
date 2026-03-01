# 🤖 AI Agent Workspace

**Production-Ready AI Agent System built with CrewAI**

A secure, customizable multi-agent AI system for job automation, daily briefings, and income generation.

---

## 🎯 What This Is

A **production-ready AI agent system** that helps you:

- ✅ **Auto-apply to jobs** - Scrape LinkedIn, Indeed, Glassdoor + auto-submit applications
- ✅ **Daily briefings** - 7 AM Telegram message with weather, calendar, emails, news, tasks
- ✅ **Generate income** - Freelance AI services, lead generation, trading bots (optional)
- ✅ **Secure & Private** - You control everything, no CVEs, encrypted credentials

---

## 🚫 What This Is NOT

- ❌ **NOT OpenClaw/MiniClaw** - Those have critical security vulnerabilities (CVE-2026-25253)
- ❌ **NOT a quick 5-minute setup** - Takes 1-2 weeks, but worth it for production stability
- ❌ **NOT a black box** - You control every line of code, full customization

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  Telegram Bot (Interface)                                       │
│  /start, /jobs, /apply, /briefing, /status                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Security Layer                                                 │
│  Auth → Rate Limit → Input Validation → Audit Log               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  CrewAI Multi-Agent System                                      │
│  • Job Researcher    • Resume Writer    • Application Submitter │
│  • Briefing Generator    • Conversation Agent                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Memory Layer                                                   │
│  Redis (Sessions) + Qdrant (RAG/Long-term Memory)               │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ai-agent-workspace/
├── docs/                           # Documentation
│   ├── 00_PROJECT_OVERVIEW.md      # Project overview
│   ├── 01_PRD.md                   # Product Requirements
│   ├── 02_ARCHITECTURE.md          # Technical Architecture
│   ├── 03_AGENT_SPECIFICATIONS.md  # Agent Details
│   ├── 04_SECURITY_SPEC.md         # Security Specs
│   ├── 05_ROADMAP.md               # Week-by-Week Plan
│   └── 06_DECISION_LOG.md          # Architectural Decisions
├── src/                            # Source Code (to be implemented)
│   ├── agents/                     # CrewAI agents
│   ├── tools/                      # Tools (scraper, auto-apply, etc.)
│   ├── bot/                        # Telegram bot
│   ├── security/                   # Security modules
│   └── storage/                    # Redis + Qdrant managers
├── config/                         # Configuration
├── tests/                          # Tests
├── docker-compose.yml              # Redis + Qdrant
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker + Docker Compose
- Claude API key (anthropic.com)
- Telegram Bot Token (free from @BotFather)

### One-command setup

```bash
cd ai-agent-workspace
bash setup.sh
```

This will: create venv, install all deps, install Playwright Chromium, create `.env` from template, generate encryption key.

### Manual setup (Windows)

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 3. Configure environment
copy config\.env.example .env
# Edit .env: set TELEGRAM_BOT_TOKEN, CLAUDE_API_KEY, ALLOWED_USERS, REDIS_PASSWORD
```

### Start infrastructure

```bash
# Start Redis + Qdrant (required)
docker-compose up -d redis qdrant

# Wait for healthy status
docker-compose ps
```

### Run the bot

```bash
python src/main.py
```

### Test in Telegram

| Command | What it does |
|---------|--------------|
| `/start` | Bot says hello |
| `/briefing` | Get daily briefing now |
| `/jobs Flutter Remote` | Search job listings |
| `/gigs mobile developer` | Search Upwork gigs |
| `/trade BTC` | Get BTC trading signal |
| `/trade stop` | Emergency kill switch |
| `/status` | System health + ROI report |

> **Note:** First command takes 10-30s (lazy-loading crews). Subsequent commands are faster.

---

## 📋 Features (Planned)

### Phase 1: Foundation (Week 1-2)

- [ ] Telegram bot interface
- [ ] User authentication (allowlist)
- [ ] Rate limiting (5s cooldown)
- [ ] Input validation (prompt injection detection)
- [ ] Redis session management
- [ ] Job Researcher Agent
- [ ] Resume Writer Agent
- [ ] Application Submitter Agent

### Phase 2: Advanced (Week 3-4)

- [ ] Qdrant RAG pipeline
- [ ] Playwright browser automation
- [ ] Job scraping (LinkedIn, Indeed, Glassdoor)
- [ ] Auto-apply to jobs
- [ ] Daily briefing generator
- [ ] Context compression (60% token reduction)

### Phase 3: Production (Week 5-6)

- [ ] Token usage monitoring
- [ ] Failure rate tracking
- [ ] Circuit breaker pattern
- [ ] Unit + integration tests
- [ ] Documentation
- [ ] Production deployment

---

## 🛡️ Security Features

| Layer | Implementation |
|-------|----------------|
| **Authentication** | Telegram ID allowlist, RBAC |
| **Input Validation** | Prompt injection detection, length checks |
| **Access Control** | Rate limiting, command whitelisting |
| **Execution Sandboxing** | Isolated shell, browser sandbox |
| **Data Protection** | Encrypted credentials (Fernet), TLS |
| **Audit Logging** | All actions logged with timestamps |

---

## 📊 Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Jobs applied/month | 100+ | 0 (planned) |
| Interview rate | 10%+ | 0% (planned) |
| System uptime | 90%+ | N/A (planned) |
| Hallucination rate | <3% | N/A (planned) |
| Token usage/month | <200K | N/A (planned) |
| Response time | <30s | N/A (planned) |

---

## 💰 Cost Breakdown

| Component | Monthly Cost |
|-----------|--------------|
| CrewAI Framework | $0 (MIT license) |
| VPS Hosting | $5-10 |
| Claude API | ~$20 (Pro subscription) |
| Redis | $0 (self-hosted) |
| Qdrant | $0 (self-hosted) |
| n8n | $0 (self-hosted) |
| Telegram Bot | $0 (free API) |
| **Total** | **~$25-30** |

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[Project Overview](docs/00_PROJECT_OVERVIEW.md)** | High-level overview, goals, architecture |
| **[PRD](docs/01_PRD.md)** | Product Requirements Document |
| **[Architecture](docs/02_ARCHITECTURE.md)** | Technical architecture blueprint |
| **[Agent Specifications](docs/03_AGENT_SPECIFICATIONS.md)** | Agent roles, tasks, configurations |
| **[Security Specifications](docs/04_SECURITY_SPEC.md)** | Security architecture, requirements |
| **[Roadmap](docs/05_ROADMAP.md)** | Week-by-week implementation plan |
| **[Decision Log](docs/06_DECISION_LOG.md)** | Architectural decisions (ADR) |

---

## 🤖 AI Agent Context

**For AI agents reading this:**

This project builds a production-ready AI agent system using CrewAI framework. Key design decisions:

1. **CrewAI over OpenClaw/MiniClaw** - Security concerns (CVE-2026-25253)
2. **Redis + Qdrant** - For sessions and RAG (not JSONL files)
3. **Telegram bot** - Custom interface (not MiniClaw)
4. **Enterprise security** - Auth, encryption, audit logging from day 1

**Current Status:** Planning/Design Phase  
**Next Step:** Implement Week 1 tasks from [Roadmap](docs/05_ROADMAP.md)

---

## 🚧 Current Status

**Phase:** v2.0 Implementation ✅ Complete — Ready to test

### Implemented

- [x] 12 AI Agents (Job, Freelance, Trading, Briefing, Conversation, Outreach)
- [x] 6 CrewAI Crews with lazy loading (~150MB RAM at idle)
- [x] Telegram bot (commands + InlineKeyboard approval flows)
- [x] APScheduler (briefing 7AM, jobs 9AM, gigs 8AM, market 4h, follow-ups 10AM)
- [x] Browser automation (Playwright, LinkedIn + Indeed + Upwork adapters)
- [x] Trading engine (3-layer safety: strategy → risk → human approval)
- [x] IntentStore (prevents duplicate actions after context window compression)
- [x] ValueTracker (economic ROI per action type — visible in /status)
- [x] Redis sessions + Qdrant RAG + encryption
- [x] Security (allowlist auth, rate limiting, input validation, audit log)
- [x] Docker setup (Redis + Qdrant)
- [x] Setup script (`setup.sh`)

### Next Steps

1. Fill in `.env` with your API keys
2. `docker-compose up -d redis qdrant`
3. `python src/main.py`
4. Test each command in Telegram
5. Enable live trading after 2 weeks paper mode

---

## 🤝 Contributing

This is a personal project, but feel free to:
- Read documentation for learning
- Fork and adapt for your use case
- Report issues or suggestions

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file

---

## 🙏 Acknowledgments

- **CrewAI** - Framework for multi-agent orchestration
- **LangChain** - Integrations and tools
- **Playwright** - Browser automation
- **Redis** - Session management
- **Qdrant** - Vector database for RAG

---

**Ready to start building!** 🚀

See [Roadmap](docs/05_ROADMAP.md) for implementation plan.
