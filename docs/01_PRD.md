# 📋 Product Requirements Document (PRD)

**Project:** AI Agent Workspace (CrewAI-based)  
**Version:** 0.1.0  
**Status:** Draft  
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## 1. Executive Summary

### 1.1 Problem Statement

Current AI agent solutions for personal automation have critical issues:

| Problem | Impact | Current Solutions |
|---------|--------|-------------------|
| **Security Vulnerabilities** | CVE-2026-25253 (RCE), credential theft | OpenClaw, MiniClaw have known CVEs |
| **Token Drain** | 200K Claude tokens/month exhausted in 2 weeks | No context compression |
| **Hallucinations** | 15-20% error rate in production | No RAG grounding |
| **Limited Customization** | Fixed workflows, hard to extend | Closed-source or complex |
| **Poor Observability** | No monitoring, debugging difficult | Basic logging only |

### 1.2 Solution

Build a **production-ready AI agent system** using CrewAI framework with:

- ✅ **Enterprise Security** - Auth, encryption, audit logging, sandboxing
- ✅ **RAG Pipeline** - Qdrant vector DB for <3% hallucination rate
- ✅ **Context Compression** - Redis-backed sessions with auto-summarization
- ✅ **Full Customization** - Open source, modular architecture
- ✅ **Production Monitoring** - Token usage, failure rates, alerting

### 1.3 Success Criteria

| Metric | Target | Timeline |
|--------|--------|----------|
| Jobs applied/month | 100+ | Month 2 |
| Interview rate | 10%+ | Month 2 |
| System uptime | 90%+ | Month 1 |
| Hallucination rate | <3% | Month 1 |
| Token usage | <200K/month | Month 1 |
| Response time | <30s | Month 1 |

---

## 2. User Personas

### 2.1 Primary User: Aziz (Developer/Entrepreneur)

**Profile:**
- Technical background (Flutter/Dart, AI Applications, Full-stack)
- Goals: Automate job applications, generate income, daily briefings
- Pain points: Token drain, security concerns, limited customization

**Use Cases:**
1. Auto-apply to 100+ remote Flutter/Python jobs monthly
2. Receive daily briefing at 7 AM (weather, calendar, emails, news, tasks)
3. Generate freelance AI service proposals
4. Monitor trading bots (optional, high risk)

### 2.2 Secondary Users (Future)

**Profile:**
- Non-technical users seeking AI automation
- Goals: Personal productivity, business automation

**Use Cases:**
1. Customer support automation
2. Lead generation
3. Content creation

---

## 3. Functional Requirements

### 3.1 User Interface (Telegram Bot)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| UI-01 | User authentication via Telegram ID | P0 | Only allowed users can interact |
| UI-02 | `/start` command - Welcome & help | P0 | Shows available commands |
| UI-03 | `/jobs <query>` - Search jobs | P0 | Returns 10 relevant jobs |
| UI-04 | `/apply <job_id>` - Apply to job | P0 | Submits application, logs to Sheets |
| UI-05 | `/briefing` - Generate daily briefing | P0 | Returns formatted summary |
| UI-06 | `/status` - System status | P1 | Shows uptime, token usage, recent activity |
| UI-07 | `/session` - View current session | P1 | Shows conversation history |
| UI-08 | `/new` - Start new session | P1 | Clears context, fresh start |
| UI-09 | Rate limiting error message | P1 | Shows cooldown time remaining |
| UI-10 | Input validation error message | P1 | Shows "Invalid input detected" |

### 3.2 Agent System (CrewAI)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| AG-01 | Job Researcher Agent | P0 | Scrapes LinkedIn, Indeed, Glassdoor |
| AG-02 | Resume Writer Agent | P0 | Generates tailored PDF resumes |
| AG-03 | Application Submitter Agent | P0 | Auto-applies via browser automation |
| AG-04 | Briefing Generator Agent | P0 | Aggregates weather, calendar, emails, news |
| AG-05 | Conversation Agent | P1 | General chat, Q&A, task management |
| AG-06 | Code Reviewer Agent (future) | P2 | Reviews code, suggests improvements |
| AG-07 | Trading Analyst Agent (optional) | P3 | Monitors trading bots, alerts |

### 3.3 Memory & Storage

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| MEM-01 | Redis session storage | P0 | 24h TTL, auto-cleanup |
| MEM-02 | Qdrant vector storage | P0 | Semantic search, RAG grounding |
| MEM-03 | Context compression | P0 | Auto-summarize after 50 messages |
| MEM-04 | Session persistence across restarts | P0 | Redis AOF enabled |
| MEM-05 | Vector embeddings for all messages | P1 | all-MiniLM-L6-v2 model |
| MEM-06 | Semantic cache | P1 | Cache similar queries (1h TTL) |

### 3.4 Security

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| SEC-01 | User allowlist | P0 | Only ALLOWED_USERS can access |
| SEC-02 | Rate limiting | P0 | 5s cooldown between commands |
| SEC-03 | Input validation | P0 | Block prompt injection patterns |
| SEC-04 | Command whitelisting | P0 | Only safe shell commands allowed |
| SEC-05 | Sandboxed execution | P0 | Shell runs in ~/sandbox directory |
| SEC-06 | Encrypted credentials | P0 | Fernet encryption, key in env var |
| SEC-07 | Audit logging | P0 | All actions logged with user ID, timestamp |
| SEC-08 | Human-in-the-loop approval | P1 | Sensitive actions require approval |
| SEC-09 | Prompt injection detection | P1 | Block "ignore previous", "system prompt", etc. |
| SEC-10 | Credential rotation support | P2 | Rotate encryption key, re-encrypt all |

### 3.5 Execution & Automation

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| EX-01 | Job scraping (Playwright) | P0 | Scrape LinkedIn, Indeed, Glassdoor |
| EX-02 | Auto-apply (Playwright) | P0 | Fill forms, upload resume, submit |
| EX-03 | Google Sheets logging | P0 | Log all applications (date, company, role, status) |
| EX-04 | Email sending (SMTP) | P1 | Send cover letters via Gmail |
| EX-05 | n8n workflow integration | P1 | Trigger workflows from agents |
| EX-06 | PDF resume generation | P0 | Generate tailored PDF per job |
| EX-07 | Web search (Brave/Serper API) | P1 | Search web for research tasks |

### 3.6 Monitoring & Observability

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| MON-01 | Token usage tracking | P0 | Track tokens per session, per day |
| MON-02 | Failure rate monitoring | P0 | Track agent task failures |
| MON-03 | Latency monitoring | P1 | Track response time per command |
| MON-04 | Error logging | P0 | All errors logged with stack trace |
| MON-05 | Alert system (Telegram) | P1 | Alert on high failure rate (>10%) |
| MON-06 | Dashboard (web UI, future) | P2 | Grafana dashboard for metrics |

---

## 4. Non-Functional Requirements

### 4.1 Performance

| Metric | Target | Measurement |
|--------|--------|-------------|
| Response time (simple commands) | <5s | `/start`, `/status`, `/help` |
| Response time (agent tasks) | <30s | `/jobs`, `/briefing` |
| Response time (complex workflows) | <2min | `/apply` (auto-submit) |
| Concurrent users | 1-5 (initial) | Telegram chat sessions |
| Throughput | 100 jobs/day | Auto-apply capacity |

### 4.2 Reliability

| Metric | Target | Measurement |
|--------|--------|-------------|
| System uptime | 90%+ | Monitoring dashboard |
| Agent task success rate | 95%+ | Task completion tracking |
| RAG hallucination rate | <3% | Validation layer |
| Session persistence | 99%+ | Redis AOF, no data loss |

### 4.3 Security

| Requirement | Implementation |
|-------------|----------------|
| Authentication | Telegram user ID allowlist |
| Authorization | RBAC (admin vs user roles) |
| Encryption | Fernet for credentials, TLS for API calls |
| Audit | All actions logged to file + database |
| Sandboxing | Shell commands in ~/sandbox, no sudo |

### 4.4 Scalability

| Component | Initial | Target (Month 6) |
|-----------|---------|------------------|
| Users | 1 (Aziz) | 5-10 (family/friends) |
| Jobs/month | 100 | 500+ |
| Token usage | <200K/month | <500K/month (with compression) |
| Storage | 1GB Redis, 10GB Qdrant | 5GB Redis, 50GB Qdrant |

### 4.5 Maintainability

| Requirement | Implementation |
|-------------|----------------|
| Code coverage | 80%+ unit tests |
| Documentation | README, inline docs, ADR |
| CI/CD | GitHub Actions (lint, test) |
| Logging | Structured JSON logs |
| Monitoring | Prometheus + Grafana (future) |

---

## 5. Technical Constraints

### 5.1 Budget

| Component | Monthly Cost |
|-----------|--------------|
| VPS Hosting | $5-10 |
| Claude API | ~$20 (Pro subscription) |
| Domain (optional) | $1-2 |
| **Total** | **~$25-30** |

### 5.2 Technology Stack

| Layer | Technology | Rationale |
|-------|------------|-----------|
| Framework | CrewAI | Rapid prototyping, role-based |
| Language | Python 3.10+ | CrewAI native, large ecosystem |
| Bot | python-telegram-bot | Mature, async support |
| Session Store | Redis 7+ | Fast, TTL support, persistence |
| Vector DB | Qdrant 1.7+ | Open source, hybrid retrieval |
| Browser | Playwright | Reliable, accessibility selectors |
| Workflow | n8n (self-hosted) | Open source, Git version control |
| Hosting | DigitalOcean/Linode | Cheap, reliable, Docker support |

### 5.3 Dependencies

| Dependency | Version | Criticality |
|------------|---------|-------------|
| CrewAI | Latest (0.177+) | Critical |
| python-telegram-bot | Latest (20+) | Critical |
| Redis | 7+ | Critical |
| Qdrant | 1.7+ | Critical |
| Playwright | Latest | High |
| LangChain | Latest (for integrations) | Medium |

---

## 6. Assumptions & Dependencies

### 6.1 Assumptions

1. User has Claude Pro subscription ($20/mo, 200K tokens/month)
2. User has Telegram account (free)
3. User has basic Python knowledge (for customization)
4. VPS with Docker support available ($5-10/mo)
5. Stable internet connection for API calls

### 6.2 External Dependencies

| Dependency | Risk | Mitigation |
|------------|------|------------|
| Claude API | API changes, rate limits | Fallback to local LLM (Ollama) |
| LinkedIn/Indeed | Anti-scraping measures | Use official APIs, rotate user agents |
| Telegram Bot API | API changes | Monitor deprecation notices |
| CrewAI | Framework changes | Pin versions, test before upgrade |

---

## 7. Out of Scope (Future Phases)

| Feature | Phase | Notes |
|---------|-------|-------|
| Multi-user support (beyond allowlist) | Phase 3 | RBAC, user management UI |
| Web dashboard | Phase 3 | React + FastAPI backend |
| Voice interface | Phase 4 | Whisper STT, TTS integration |
| Mobile app | Phase 4 | Flutter app for iOS/Android |
| Trading bot integration | Optional | High risk, separate module |
| Advanced analytics | Phase 3 | ML-based insights, trends |

---

## 8. Risks & Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Token budget exceeded** | Medium | High | Context compression, semantic cache |
| **Job sites block scraping** | Medium | High | Use official APIs, rotate proxies |
| **Security vulnerability discovered** | Low | Critical | Regular audits, dependency updates |
| **CrewAI breaking changes** | Low | Medium | Pin versions, test in staging |
| **Redis/Qdrant data loss** | Low | High | AOF enabled, regular backups |
| **Claude API downtime** | Medium | Medium | Fallback to Ollama (local LLM) |

---

## 9. Approval & Sign-off

| Role | Name | Status | Date |
|------|------|--------|------|
| Product Owner | Aziz Yuwono | ✅ Approved | March 1, 2026 |
| Tech Lead | TBA | Pending | - |
| Security Review | TBA | Pending | - |

---

## 10. Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 0.1.0 | March 1, 2026 | Aziz Yuwono | Initial draft |
| - | - | - | - |

---

**Next Document:** [Architecture Blueprint](02_ARCHITECTURE.md)
