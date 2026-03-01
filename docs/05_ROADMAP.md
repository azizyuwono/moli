# 📅 Implementation Roadmap

**Document ID:** ROADMAP-001  
**Version:** 2.0.0
**Status:** Active — Phase 1 In Progress
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## 1. Overview

This roadmap outlines the week-by-week implementation plan for building the AI Agent Workspace v2.0 using CrewAI. Total timeline: **10 weeks** to full production system.

**Scope v2.0:** 12 agents, 6 crews, income generation (freelance + trading + lead gen), browser automation framework, APScheduler (replaces n8n), $25-30/mo budget.

**Phase 1** (Week 1-2): Foundation — ✅ Architecture + all source files created
**Phase 2** (Week 3-5): Income generation — Freelance, Trading, Outreach
**Phase 3** (Week 6-7): Hardening — Anti-detection, token optimization, circuit breakers
**Phase 4** (Week 8-10): Production — Tests, VPS deploy, 48h burn-in, go-live

---

## 2. Timeline Summary

```
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 1: FOUNDATION (Week 1-2)                                 │
│  • Project setup                                                │
│  • Basic CrewAI agents                                          │
│  • Telegram bot interface                                       │
│  • Redis session management                                     │
│  • Security hardening (auth, rate limiting, input validation)   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 2: ADVANCED FEATURES (Week 3-4)                          │
│  • Qdrant RAG pipeline                                          │
│  • Playwright browser automation                                │
│  • Job scraping & auto-apply                                    │
│  • Daily briefing generator                                     │
│  • Context compression                                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 3: PRODUCTION (Week 5-6)                                 │
│  • Monitoring dashboard                                         │
│  • Circuit breaker pattern                                      │
│  • End-to-end testing                                           │
│  • Documentation                                                │
│  • Deployment guide                                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Week-by-Week Breakdown

### **WEEK 1: Project Setup & Core Infrastructure**

**Goal:** Working development environment with basic bot

#### Day 1: Project Initialization

**Tasks:**
- [x] Create workspace directory structure
- [x] Create documentation (PRD, Architecture, Security specs)
- [ ] Initialize Git repository
- [ ] Create `requirements.txt` with dependencies
- [ ] Create `.env.example` template
- [ ] Setup `docker-compose.yml` for Redis + Qdrant

**Deliverables:**
- Project structure created
- Documentation complete
- Git repo initialized

**Estimated Time:** 2-3 hours

---

#### Day 2: Docker Setup

**Tasks:**
- [ ] Configure Redis container (with persistence)
- [ ] Configure Qdrant container (with API key)
- [ ] Create Docker network
- [ ] Test Redis connection
- [ ] Test Qdrant connection
- [ ] Create startup scripts

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  redis:
    image: redis:7-alpine
    container_name: ai-agent-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    networks:
      - ai-agent-network
    restart: unless-stopped

  qdrant:
    image: qdrant/qdrant:latest
    container_name: ai-agent-qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage
    environment:
      - QDRANT_API_KEY=${QDRANT_API_KEY}
    networks:
      - ai-agent-network
    restart: unless-stopped

volumes:
  redis_data:
  qdrant_data:

networks:
  ai-agent-network:
    driver: bridge
```

**Deliverables:**
- Redis running on localhost:6379
- Qdrant running on localhost:6333
- Data persistence configured

**Estimated Time:** 2 hours

---

#### Day 3: CrewAI Installation & Hello World

**Tasks:**
- [ ] Install CrewAI (`pip install crewai`)
- [ ] Create first agent (Conversation Agent)
- [ ] Create first task
- [ ] Create first crew
- [ ] Test agent execution
- [ ] Verify Claude API integration

**Code:**
```python
# src/agents/hello_world.py
from crewai import Agent, Task, Crew
from dotenv import load_dotenv

load_dotenv()

# Create agent
agent = Agent(
    role='Friendly Assistant',
    goal='Help users with general questions',
    backstory='You are a helpful AI assistant.',
    verbose=True
)

# Create task
task = Task(
    description='Greet the user and offer help',
    agent=agent,
    expected_output='Friendly greeting message'
)

# Create crew
crew = Crew(
    agents=[agent],
    tasks=[task],
    verbose=True
)

# Execute
result = crew.kickoff()
print(result)
```

**Deliverables:**
- CrewAI installed and working
- First agent executes successfully
- Claude API connected

**Estimated Time:** 2 hours

---

#### Day 4-5: Telegram Bot Setup

**Tasks:**
- [ ] Create Telegram bot via @BotFather
- [ ] Install `python-telegram-bot`
- [ ] Create bot class
- [ ] Implement `/start` command
- [ ] Implement `/help` command
- [ ] Implement message handler
- [ ] Test bot in Telegram

**Code:**
```python
# src/bot/telegram_bot.py
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

class AIBot:
    def __init__(self, token: str):
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start(self, update: Update, context):
        await update.message.reply("🤖 Welcome! I'm your AI Assistant.")
    
    async def help(self, update: Update, context):
        await update.message.reply("""
Available commands:
/start - Start the bot
/help - Show this help
/status - System status
        """)
    
    async def handle_message(self, update: Update, context):
        # Will integrate with CrewAI later
        await update.message.reply("Processing your message...")
    
    def run(self):
        self.application.run_polling()

if __name__ == '__main__':
    bot = AIBot(token=os.environ['TELEGRAM_BOT_TOKEN'])
    bot.run()
```

**Deliverables:**
- Telegram bot responding to commands
- Bot running in polling mode

**Estimated Time:** 3-4 hours

---

#### Day 6-7: Security Hardening (Part 1)

**Tasks:**
- [ ] Implement authentication middleware (allowlist)
- [ ] Implement rate limiting
- [ ] Implement input validation
- [ ] Add audit logging
- [ ] Test security features

**Deliverables:**
- Only allowed users can access bot
- Rate limiting working (5s cooldown)
- Prompt injection blocked
- All actions logged

**Estimated Time:** 4-5 hours

---

### **WEEK 2: Core Agents & Session Management**

**Goal:** Working multi-agent system with persistent sessions

#### Day 8-9: Redis Session Management

**Tasks:**
- [ ] Create Redis session manager class
- [ ] Implement `get_session`, `save_session`
- [ ] Implement `append_message`
- [ ] Implement auto-compression (after 50 messages)
- [ ] Test session persistence
- [ ] Test session TTL (24 hours)

**Deliverables:**
- Sessions stored in Redis
- Auto-compression working
- Sessions expire after 24 hours

**Estimated Time:** 4 hours

---

#### Day 10-11: Job Researcher Agent

**Tasks:**
- [ ] Define Job Researcher agent
- [ ] Create job scraper tool (Playwright)
- [ ] Create web search tool (Brave/Serper API)
- [ ] Test agent with sample queries
- [ ] Optimize agent parameters

**Deliverables:**
- Job Researcher agent working
- Can scrape 10+ jobs from LinkedIn/Indeed
- Results formatted as JSON

**Estimated Time:** 6 hours

---

#### Day 12-13: Resume Writer Agent

**Tasks:**
- [ ] Define Resume Writer agent
- [ ] Create resume generator tool
- [ ] Create PDF generator tool
- [ ] Create ATS checker tool
- [ ] Test agent with sample job descriptions
- [ ] Optimize agent parameters

**Deliverables:**
- Resume Writer agent working
- Can generate tailored PDF resumes
- ATS score > 0.85

**Estimated Time:** 6 hours

---

#### Day 14: Application Submitter Agent

**Tasks:**
- [ ] Define Application Submitter agent
- [ ] Create auto-apply tool (Playwright)
- [ ] Create form filler tool
- [ ] Create screenshot tool
- [ ] Test agent with test job applications
- [ ] Add error handling

**Deliverables:**
- Application Submitter agent working
- Can submit applications on LinkedIn Easy Apply
- Screenshots saved for audit

**Estimated Time:** 4 hours

---

### **WEEK 3: RAG & Advanced Features**

**Goal:** RAG pipeline for grounded responses, daily briefing

#### Day 15-16: Qdrant RAG Setup

**Tasks:**
- [ ] Create Qdrant RAG manager class
- [ ] Implement `store_memory`
- [ ] Implement `retrieve_relevant`
- [ ] Integrate sentence-transformers for embeddings
- [ ] Test vector storage and retrieval
- [ ] Test RAG with sample queries

**Deliverables:**
- Memories stored in Qdrant
- Semantic search working
- RAG reduces hallucinations

**Estimated Time:** 6 hours

---

#### Day 17-18: Briefing Generator Agent

**Tasks:**
- [ ] Define Briefing Generator agent
- [ ] Create weather tool (OpenWeatherMap API)
- [ ] Create calendar tool (Google Calendar API)
- [ ] Create email tool (Gmail API)
- [ ] Create news tool (NewsAPI)
- [ ] Test daily briefing generation

**Deliverables:**
- Briefing Generator agent working
- Daily briefing formatted with emojis
- All sections populated

**Estimated Time:** 6 hours

---

#### Day 19-20: Context Compression

**Tasks:**
- [ ] Implement context compression logic
- [ ] Summarize old messages with Claude
- [ ] Keep last 20 messages uncompressed
- [ ] Store summaries in session
- [ ] Test compression with long conversations
- [ ] Measure token savings

**Deliverables:**
- Auto-compression after 50 messages
- 60% token reduction achieved
- Summaries preserve context

**Estimated Time:** 4 hours

---

#### Day 21: Integration Testing

**Tasks:**
- [ ] Test end-to-end job application flow
- [ ] Test daily briefing flow
- [ ] Test RAG-enhanced conversations
- [ ] Fix bugs
- [ ] Optimize performance

**Deliverables:**
- All flows working end-to-end
- Performance acceptable (<30s response)

**Estimated Time:** 4 hours

---

### **WEEK 4: Browser Automation & n8n Integration**

**Goal:** Robust browser automation, workflow orchestration

#### Day 22-23: Advanced Playwright Tools

**Tasks:**
- [ ] Improve job scraper (handle anti-bot)
- [ ] Add rotating user agents
- [ ] Add proxy support (optional)
- [ ] Improve auto-apply (handle multiple form types)
- [ ] Add error recovery

**Deliverables:**
- Job scraper bypasses basic anti-bot
- Auto-apply works on Greenhouse, Lever, Workday

**Estimated Time:** 6 hours

---

#### Day 24-25: n8n Workflow Setup

**Tasks:**
- [ ] Install n8n (self-hosted via Docker)
- [ ] Create job scraping workflow
- [ ] Create auto-apply workflow
- [ ] Create Google Sheets logging workflow
- [ ] Test workflows from CrewAI

**Deliverables:**
- n8n running on localhost:5678
- Workflows triggered from agents
- Applications logged to Sheets

**Estimated Time:** 6 hours

---

#### Day 26-27: Conversation Agent with RAG

**Tasks:**
- [ ] Define Conversation Agent
- [ ] Integrate RAG retrieval
- [ ] Add web search fallback
- [ ] Add delegation to specialized agents
- [ ] Test general conversations

**Deliverables:**
- Conversation Agent working
- Uses RAG for grounded responses
- Can delegate to Job Researcher, etc.

**Estimated Time:** 4 hours

---

#### Day 28: Buffer Week

**Tasks:**
- [ ] Catch up on delayed tasks
- [ ] Fix accumulated bugs
- [ ] Refactor code
- [ ] Write unit tests
- [ ] Update documentation

**Deliverables:**
- All Week 1-4 tasks complete
- Code quality improved

**Estimated Time:** Flexible

---

### **WEEK 5: Monitoring & Production Prep**

**Goal:** Observability, reliability, production readiness

#### Day 29-30: Token Usage Tracking

**Tasks:**
- [ ] Implement token counter (Claude API headers)
- [ ] Store token usage per session
- [ ] Store token usage per day
- [ ] Create budget alerts (>80% of 200K)
- [ ] Create token usage dashboard (simple web UI or Telegram command)

**Deliverables:**
- Token usage tracked
- Alerts at 80% budget
- `/usage` command shows stats

**Estimated Time:** 4 hours

---

#### Day 31-32: Failure Rate Monitoring

**Tasks:**
- [ ] Implement task failure tracking
- [ ] Calculate failure rate (rolling 24h)
- [ ] Alert on high failure rate (>10%)
- [ ] Implement retry logic with exponential backoff
- [ ] Add circuit breaker pattern

**Deliverables:**
- Failure rate monitored
- Circuit breaker prevents cascade failures
- Auto-retry on transient errors

**Estimated Time:** 4 hours

---

#### Day 33-34: Enhanced Logging

**Tasks:**
- [ ] Implement structured JSON logging
- [ ] Add log levels (DEBUG, INFO, WARNING, ERROR)
- [ ] Implement log rotation (weekly)
- [ ] Add correlation IDs for tracing
- [ ] Create log viewer (simple CLI tool)

**Deliverables:**
- Structured logs for all events
- Logs rotated weekly
- Easy to search logs

**Estimated Time:** 4 hours

---

#### Day 35: Performance Optimization

**Tasks:**
- [ ] Profile agent execution time
- [ ] Optimize slow queries
- [ ] Add caching for repeated queries
- [ ] Optimize Redis queries
- [ ] Optimize Qdrant queries

**Deliverables:**
- Response time <30s for all commands
- Cache hit rate >50% for repeated queries

**Estimated Time:** 4 hours

---

### **WEEK 6: Testing & Deployment**

**Goal:** Production-ready, well-documented system

#### Day 36-37: Unit Testing

**Tasks:**
- [ ] Write unit tests for agents
- [ ] Write unit tests for tools
- [ ] Write unit tests for security modules
- [ ] Write unit tests for storage modules
- [ ] Achieve 80%+ code coverage

**Deliverables:**
- All critical modules tested
- 80%+ code coverage
- Tests pass consistently

**Estimated Time:** 6 hours

---

#### Day 38-39: Integration Testing

**Tasks:**
- [ ] Test job application flow end-to-end
- [ ] Test daily briefing flow end-to-end
- [ ] Test RAG conversation flow
- [ ] Test error scenarios
- [ ] Test recovery procedures

**Deliverables:**
- All flows tested end-to-end
- Error scenarios handled gracefully

**Estimated Time:** 6 hours

---

#### Day 40-41: Documentation

**Tasks:**
- [ ] Write README.md (quick start guide)
- [ ] Write deployment guide
- [ ] Write troubleshooting guide
- [ ] Write API documentation
- [ ] Write user guide (Telegram commands)

**Deliverables:**
- Complete documentation
- Easy for new users to get started

**Estimated Time:** 6 hours

---

#### Day 42: Production Deployment

**Tasks:**
- [ ] Deploy to VPS (DigitalOcean/Linode)
- [ ] Configure systemd services
- [ ] Setup log rotation
- [ ] Setup monitoring
- [ ] Final security audit
- [ ] Go live!

**Deliverables:**
- System running in production
- Monitoring active
- Ready for daily use

**Estimated Time:** 4 hours

---

## 4. Milestone Checklist

### Milestone 1: Foundation Complete (End of Week 2)

- [ ] Docker containers running (Redis + Qdrant)
- [ ] Telegram bot responding
- [ ] Authentication working
- [ ] Rate limiting working
- [ ] Session management working
- [ ] Job Researcher agent working
- [ ] Resume Writer agent working
- [ ] Application Submitter agent working

**Go/No-Go Decision:** All agents can execute basic tasks

---

### Milestone 2: Advanced Features Complete (End of Week 4)

- [ ] RAG pipeline working
- [ ] Daily briefing generating
- [ ] Context compression working
- [ ] Browser automation robust
- [ ] n8n workflows integrated
- [ ] End-to-end job application flow working

**Go/No-Go Decision:** Can auto-apply to 10+ jobs successfully

---

### Milestone 3: Production Ready (End of Week 6)

- [ ] All tests passing (80%+ coverage)
- [ ] Monitoring dashboard complete
- [ ] Documentation complete
- [ ] Deployed to VPS
- [ ] Security audit passed
- [ ] Token usage <200K/month

**Go/No-Go Decision:** System stable for 7 days, ready for daily use

---

## 5. Risk Management

### Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Claude API rate limits | Medium | High | Implement caching, retry logic |
| Job sites block scraping | Medium | High | Use official APIs, rotate proxies |
| Redis/Qdrant data loss | Low | High | Enable persistence, regular backups |
| CrewAI breaking changes | Low | Medium | Pin versions, test before upgrade |

### Schedule Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Scope creep | High | Medium | Stick to MVP, defer nice-to-haves |
| Underestimated complexity | Medium | Medium | Buffer week (Day 28) |
| External dependencies | Medium | Low | Have fallback options (Ollama for Claude) |

---

## 6. Success Metrics

### Week 2 Metrics

- [ ] 3 agents working (Job Researcher, Resume Writer, Application Submitter)
- [ ] Bot response time <5s for simple commands
- [ ] Session persistence working (24h TTL)

### Week 4 Metrics

- [ ] Can apply to 20+ jobs/day
- [ ] Daily briefing accuracy >90%
- [ ] Token usage <10K/day (with compression)

### Week 6 Metrics

- [ ] System uptime >90%
- [ ] Job application success rate >95%
- [ ] Hallucination rate <3% (with RAG)
- [ ] Token usage <200K/month

---

## 7. Post-Launch Roadmap (Month 2+)

### Month 2: Optimization

- [ ] Fine-tune agent parameters
- [ ] Add more job sources
- [ ] Improve auto-apply success rate
- [ ] Add A/B testing for resumes

### Month 3: Advanced Features

- [ ] Add Code Reviewer Agent
- [ ] Add Trading Analyst Agent (optional)
- [ ] Add web dashboard
- [ ] Add multi-user support

### Month 4+: Scale

- [ ] Horizontal scaling (multiple agent instances)
- [ ] Advanced analytics (ML-based insights)
- [ ] Mobile app (Flutter)
- [ ] Voice interface (Whisper + TTS)

---

**Next Document:** [Decision Log](06_DECISION_LOG.md)
