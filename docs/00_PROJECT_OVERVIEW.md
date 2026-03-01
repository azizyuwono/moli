# 🤖 AI Agent Workspace - Project Overview

## 📋 Project Identity

**Project Name:** AI Agent Workspace
**Version:** 2.0.0
**Status:** Implementation — Phase 1 Complete
**Created:** March 1, 2026
**Last Updated:** March 1, 2026

---

## 🎯 Project Vision

Build a **production-ready, secure, customizable AI agent system** using CrewAI framework that serves as:

1. **Personal AI Assistant** - Daily tasks, job applications, briefings
2. **Income-Generating Automation** - Job scraping, auto-apply, trading bots, lead generation
3. **Production-Grade System** - 90%+ stability, <3% hallucination rate, enterprise security

---

## 🎯 Core Goals

### Primary Objectives

| Goal | Target | Success Metric |
|------|--------|----------------|
| **Job Application Automation** | Auto-apply 100+ jobs/month | 10+ interviews/month |
| **Daily Briefing** | 7 AM Telegram message | Weather, calendar, emails, news, tasks |
| **Income Automation** | $2K-5K/month (freelance AI services) | Revenue tracked in dashboard |
| **Stability** | 90%+ uptime | <10% failure rate |
| **Security** | Zero vulnerabilities | No CVE, encrypted credentials |
| **Token Budget** | <200K Claude tokens/month | 60% reduction via compression |

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  INTERFACE LAYER                                                │
│  Telegram Bot (python-telegram-bot)                             │
│  • Custom commands: /start, /jobs, /apply, /briefing, /status   │
│  • User authentication & RBAC                                   │
│  • Rate limiting & input validation                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  INTELLIGENCE LAYER (CrewAI)                                    │
│  Multi-Agent System:                                            │
│  • Job Researcher Agent - Scrape LinkedIn, Indeed, Glassdoor    │
│  • Resume Writer Agent - Tailor resumes per job                 │
│  • Application Submitter Agent - Auto-apply with Playwright     │
│  • Briefing Generator Agent - Daily summary                     │
│  • Conversation Agent - General chat & Q&A                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  MEMORY LAYER                                                   │
│  Redis (Short-term) + Qdrant (Long-term RAG)                    │
│  • Session management (24h TTL)                                 │
│  • Vector embeddings for semantic search                        │
│  • Context compression & summarization                          │
│  • Semantic cache (reduce API calls)                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  EXECUTION LAYER                                                │
│  n8n (Workflows) + Playwright (Browser Automation)              │
│  • Job scraping workflows                                       │
│  • Auto-apply browser automation                                │
│  • Google Sheets logging                                        │
│  • Email sending                                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  SECURITY LAYER                                                 │
│  • Input validation & sanitization                              │
│  • Command whitelisting                                         │
│  • Sandboxed shell execution                                    │
│  • Encrypted credentials (cryptography.Fernet)                  │
│  • Audit logging                                                │
│  • Human-in-the-loop approval for sensitive actions             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ai-agent-workspace/
├── docs/                           # Documentation (PRD, blueprint, decisions)
│   ├── 00_PROJECT_OVERVIEW.md      # This file
│   ├── 01_PRD.md                   # Product Requirements Document
│   ├── 02_ARCHITECTURE.md          # Technical architecture blueprint
│   ├── 03_AGENT_SPECIFICATIONS.md  # Agent roles & responsibilities
│   ├── 04_SECURITY_SPEC.md         # Security requirements
│   ├── 05_ROADMAP.md               # Week-by-week implementation plan
│   └── 06_DECISION_LOG.md          # Architectural decisions (ADR)
├── src/                            # Source code
│   ├── agents/                     # CrewAI agent definitions
│   │   ├── job_researcher.py
│   │   ├── resume_writer.py
│   │   ├── application_submitter.py
│   │   ├── briefing_generator.py
│   │   └── conversation_agent.py
│   ├── tools/                      # Custom tools
│   │   ├── job_scraper.py
│   │   ├── resume_generator.py
│   │   ├── auto_apply.py
│   │   ├── web_search.py
│   │   └── playwright_tool.py
│   ├── bot/                        # Telegram bot
│   │   ├── telegram_bot.py
│   │   └── handlers.py
│   ├── security/                   # Security modules
│   │   ├── auth.py
│   │   ├── rate_limiter.py
│   │   ├── input_validator.py
│   │   └── audit_logger.py
│   ├── storage/                    # Data persistence
│   │   ├── redis_session.py
│   │   └── qdrant_rag.py
│   └── main.py                     # Entry point
├── config/                         # Configuration
│   ├── .env.example
│   └── settings.py
├── tests/                          # Test suite
│   ├── test_agents.py
│   ├── test_security.py
│   └── test_tools.py
├── docker-compose.yml              # Redis + Qdrant containers
├── requirements.txt                # Python dependencies
└── README.md                       # Quick start guide
```

---

## 🚀 Key Features (Planned)

### Phase 1: Foundation (Week 1-2)

- [ ] Telegram bot interface
- [ ] Basic CrewAI agents (Job Researcher, Resume Writer)
- [ ] Redis session management
- [ ] Security hardening (auth, rate limiting, input validation)

### Phase 2: Advanced Features (Week 3-4)

- [ ] Qdrant RAG pipeline
- [ ] Playwright browser automation (auto-apply)
- [ ] Daily briefing generator
- [ ] Context compression

### Phase 3: Production (Week 5-6)

- [ ] Monitoring dashboard (token usage, failure rates)
- [ ] Circuit breaker pattern
- [ ] End-to-end testing
- [ ] Documentation & deployment guide

---

## 📊 Success Metrics

| Metric | Baseline | Target | Measurement |
|--------|----------|--------|-------------|
| **Jobs Applied/Month** | 0 | 100+ | Tracked in Google Sheets |
| **Interview Rate** | 0% | 10%+ | User-reported |
| **Daily Briefing Accuracy** | N/A | 90%+ | User feedback |
| **System Uptime** | N/A | 90%+ | Monitoring dashboard |
| **Hallucination Rate** | N/A | <3% | RAG validation |
| **Token Usage/Month** | N/A | <200K | Claude API dashboard |
| **Response Time** | N/A | <30s | Latency monitoring |

---

## 🛡️ Security Principles

1. **Zero Trust** - All inputs validated, all commands whitelisted
2. **Least Privilege** - Agents have minimal required permissions
3. **Defense in Depth** - Multiple security layers (auth, validation, sandboxing, encryption)
4. **Audit Everything** - All actions logged with user ID, timestamp, details
5. **Human-in-the-Loop** - Sensitive actions require approval

---

## 💰 Budget & Costs

| Component | Cost | Notes |
|-----------|------|-------|
| **CrewAI Framework** | $0 | MIT license, self-hosted |
| **VPS Hosting** | $5-10/mo | DigitalOcean/Linode |
| **Redis** | $0 | Self-hosted |
| **Qdrant** | $0 | Self-hosted |
| **Telegram Bot** | $0 | Free API |
| **Claude API** | ~$20/mo | Claude Pro subscription |
| **n8n** | $0 | Self-hosted |
| **Playwright** | $0 | Open source |
| **Total** | **~$25-30/mo** | Same as OpenClaw, but secure |

---

## 📚 Documentation Index

1. **[PRD](01_PRD.md)** - Product Requirements Document
2. **[Architecture](02_ARCHITECTURE.md)** - Technical blueprint
3. **[Agent Specifications](03_AGENT_SPECIFICATIONS.md)** - Agent roles & tasks
4. **[Security Specifications](04_SECURITY_SPEC.md)** - Security requirements
5. **[Roadmap](05_ROADMAP.md)** - Week-by-week plan
6. **[Decision Log](06_DECISION_LOG.md)** - Architectural decisions

---

## 🤖 AI Agent Context

**For AI agents reading this document:**

This project aims to build a **production-ready AI agent system** using CrewAI framework. The system is designed for:

1. **Job application automation** - Scrape, tailor resume, auto-apply
2. **Daily briefings** - Weather, calendar, emails, news, tasks
3. **Income generation** - Freelance AI services, trading bots, lead gen

**Key Design Decisions:**
- CrewAI over OpenClaw/MiniClaw due to security concerns (CVE-2026-25253)
- Redis + Qdrant for memory/RAG (not JSONL files)
- Telegram bot interface (custom, not MiniClaw)
- Enterprise security from day 1 (auth, encryption, audit logging)

**Current Status:** Planning/Design Phase  
**Next Step:** Read [PRD](01_PRD.md) for detailed requirements

---

**Last Updated:** March 1, 2026  
**Maintained By:** Aziz Yuwono
