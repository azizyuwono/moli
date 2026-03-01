# 📋 Architectural Decision Log (ADR)

**Document ID:** ADR-001  
**Version:** 0.1.0  
**Status:** Active  
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## Overview

This document records all significant architectural decisions made during the development of the AI Agent Workspace. Each decision includes context, options considered, rationale, and consequences.

---

## Decision Log

### ADR-001: Choose CrewAI over OpenClaw/MiniClaw

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need to build production-ready AI agent system for job automation, daily briefings, and income generation. Evaluating framework options.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **OpenClaw** | - 241k stars<br>- Ready-to-use Telegram bot | - CVE-2026-25253 (RCE vulnerability)<br>- ClawHavoc attack (824+ malicious skills)<br>- Plaintext credential storage<br>- Security fixes depend on developer |
| **MiniClaw** | - Lightweight (65 stars)<br>- Shares OpenClaw DNA | - Same CVE risk as OpenClaw<br>- Unproven (only 5 commits)<br>- Basic JSONL storage (not scalable)<br>- No built-in RAG |
| **CrewAI** | - 44.9k stars<br>- MIT license (100% free)<br>- Production-proven (enterprise users)<br>- Role-based architecture (intuitive)<br>- Active maintenance (140 releases)<br>- No known CVEs | - Learning curve (2-3 days)<br>- Setup time (1-2 weeks) |
| **LangGraph** | - 25.3k stars<br>- Enterprise-grade (Klarna, Uber)<br>- Advanced debugging<br>- v1.0 stable | - Steeper learning curve<br>- More verbose setup<br>- Overkill for initial use case |

#### Decision

**Selected: CrewAI**

#### Rationale

1. **Security:** No known CVEs vs. OpenClaw's critical vulnerabilities
2. **Production-ready:** Enterprise users, active maintenance
3. **Customization:** Full control over security implementation
4. **Cost:** MIT license (free for unlimited self-hosted use)
5. **Learning curve:** Acceptable trade-off for long-term stability

#### Consequences

**Positive:**
- ✅ Secure by design (we implement security controls)
- ✅ Scalable architecture (Redis, Qdrant integration)
- ✅ Production-proven framework

**Negative:**
- ⚠️ Longer initial setup (1-2 weeks vs. 5 minutes for MiniClaw)
- ⚠️ Need to build Telegram bot from scratch

**Trade-offs:**
- Chose security and long-term stability over quick setup

---

### ADR-002: Use Redis for Session Management

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need persistent session storage for user conversations. Evaluating storage options.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **JSONL Files** (MiniClaw approach) | - Simple<br>- No external dependencies | - Not scalable<br>- No TTL support<br>- Manual cleanup required<br>- Race conditions |
| **SQLite** | - Built into Python<br>- ACID compliance | - File-based (scaling limits)<br>- No native TTL<br>- More complex queries |
| **Redis** | - In-memory (fast)<br>- Native TTL support<br>- Pub/sub capabilities<br>- Persistence (AOF/RDB)<br>- Industry standard | - External dependency<br>- Requires Docker |
| **PostgreSQL** | - Full RDBMS<br>- ACID compliance<br>- Rich queries | - Overkill for sessions<br>- More resource-intensive |

#### Decision

**Selected: Redis**

#### Rationale

1. **TTL Support:** Native expiration for sessions (24h auto-cleanup)
2. **Performance:** In-memory storage for fast access
3. **Persistence:** AOF (Append-Only File) for durability
4. **Scalability:** Can scale to Redis Cluster if needed
5. **Industry Standard:** Widely used for session management

#### Consequences

**Positive:**
- ✅ Automatic session expiration
- ✅ Fast read/write (<10ms latency)
- ✅ Built-in persistence

**Negative:**
- ⚠️ Additional Docker container
- ⚠️ Need to manage Redis password

**Trade-offs:**
- Accepted operational complexity for better scalability

---

### ADR-003: Use Qdrant for Vector Storage (RAG)

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need vector database for RAG (Retrieval-Augmented Generation) to reduce hallucinations and provide long-term memory.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **Chroma** | - Simple API<br>- Embedded mode | - Limited scalability<br>- No hybrid retrieval |
| **Pinecone** | - Fully managed<br>- High performance | - Expensive at scale<br>- Vendor lock-in |
| **Weaviate** | - Hybrid retrieval<br>- GraphQL API | - More complex setup<br>- Heavier resource usage |
| **Qdrant** | - Open source<br>- Hybrid retrieval (dense + sparse)<br>- Re-ranking support<br>- Self-hosted<br>- Active development | - Newer (less mature)<br>- Requires Docker |

#### Decision

**Selected: Qdrant**

#### Rationale

1. **Self-hosted:** No vendor lock-in, full control
2. **Hybrid Retrieval:** Better accuracy with dense + sparse vectors
3. **Open Source:** Free for unlimited use
4. **Performance:** Optimized for similarity search
5. **Features:** Filtering, payload support, snapshots

#### Consequences

**Positive:**
- ✅ <3% hallucination rate (with RAG)
- ✅ Long-term memory persistence
- ✅ Semantic search capabilities

**Negative:**
- ⚠️ Additional Docker container
- ⚠️ Need to manage vector embeddings

**Trade-offs:**
- Accepted operational complexity for better RAG quality

---

### ADR-004: Use Playwright for Browser Automation

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need browser automation for job scraping and auto-apply. Evaluating tools.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **Selenium** | - Mature<br>- Large community | - Slower<br>- Less reliable<br>- 60-70% success rate |
| **Playwright** | - Modern (Microsoft)<br>- Accessibility selectors (95%+ success)<br>- Auto-wait<br>- Better error handling<br>- Multiple browsers | - Newer (less documentation)<br>- Larger bundle size |
| **Puppeteer** | - Fast<br>- Chrome-only (simpler) | - Chrome-only<br>- Less flexible |

#### Decision

**Selected: Playwright**

#### Rationale

1. **Reliability:** 95%+ success rate vs. 60-70% for Selenium
2. **Accessibility Selectors:** More robust than CSS selectors
3. **Auto-wait:** Built-in waits for elements
4. **Multi-browser:** Can test on Chrome, Firefox, WebKit

#### Consequences

**Positive:**
- ✅ Reliable job scraping
- ✅ Robust auto-apply automation
- ✅ Better error handling

**Negative:**
- ⚠️ Larger browser bundle (~200MB)

**Trade-offs:**
- Accepted larger bundle size for much better reliability

---

### ADR-005: Use Telegram Bot for Interface

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need user interface for interacting with AI agents. Evaluating interface options.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **Telegram Bot** | - Free API<br>- Easy to use<br>- Push notifications<br>- Cross-platform<br>- Built-in authentication | - Limited UI customization<br>- Third-party dependency |
| **Web Dashboard** | - Full customization<br>- Rich UI | - More development time<br>- Need to handle auth<br>- Hosting costs |
| **CLI** | - Simple<br>- No dependencies | - Not user-friendly<br>- No push notifications |
| **Mobile App** | - Best UX<br>- Native features | - High development cost<br>- App store approval |

#### Decision

**Selected: Telegram Bot**

#### Rationale

1. **Speed:** Can build in hours, not weeks
2. **Cost:** Free API, no hosting for UI
3. **Features:** Push notifications, file sharing, built-in auth
4. **Cross-platform:** Works on all devices

#### Consequences

**Positive:**
- ✅ Quick to implement
- ✅ Free, reliable infrastructure
- ✅ Push notifications for daily briefings

**Negative:**
- ⚠️ Limited UI customization
- ⚠️ Dependent on Telegram API

**Trade-offs:**
- Accepted Telegram dependency for speed and cost benefits

---

### ADR-006: Implement Defense in Depth Security

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Security is critical for production system. Need comprehensive security strategy.

#### Options Considered

| Strategy | Pros | Cons |
|----------|------|------|
| **Perimeter Security Only** | - Simple<br>- Low overhead | - Single point of failure<br>- No defense if breached |
| **Defense in Depth** | - Multiple layers<br>- Resilient to breaches<br>- Comprehensive protection | - More complex<br>- Higher overhead |
| **Zero Trust** | - Most secure<br>- Assume breach | - Complex implementation<br>- High overhead |

#### Decision

**Selected: Defense in Depth**

#### Rationale

1. **Multiple Layers:** Auth → Validation → Sandboxing → Encryption → Audit
2. **Resilience:** Breach in one layer doesn't compromise system
3. **Practical:** Balance between security and usability

#### Layers Implemented

```
Layer 1: Authentication (Telegram ID allowlist)
Layer 2: Input Validation (prompt injection detection)
Layer 3: Access Control (RBAC, rate limiting)
Layer 4: Execution Sandboxing (isolated shell, browser)
Layer 5: Data Protection (encryption at rest/in transit)
Layer 6: Monitoring & Audit (comprehensive logging)
```

#### Consequences

**Positive:**
- ✅ Resilient to single-point failures
- ✅ Comprehensive protection
- ✅ Audit trail for all actions

**Negative:**
- ⚠️ More code to maintain
- ⚠️ Slight performance overhead

**Trade-offs:**
- Accepted complexity for much better security posture

---

### ADR-007: Use Claude API (Not Local LLM)

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need LLM for agent reasoning. Evaluating cloud API vs. local models.

#### Options Considered

| Option | Pros | Cons |
|--------|------|------|
| **Claude API (Pro)** | - Best reasoning<br>- $20/mo (200K tokens)<br>- No setup | - Token budget limit<br>- API dependency |
| **Claude API (Max)** | - Best performance<br>- Larger context | - $200/mo (expensive) |
| **Local LLM (Ollama)** | - No token limits<br>- Full control<br>- Privacy | - Weaker reasoning<br>- Hardware requirements<br>- Setup complexity |
| **GPT-4 API** | - Good performance<br>- Large ecosystem | - More expensive<br>- Similar limitations to Claude |

#### Decision

**Selected: Claude API (Pro) with Local Fallback**

#### Rationale

1. **Performance:** Claude has best reasoning for complex tasks
2. **Cost:** $20/mo fits budget
3. **Token Budget:** 200K/month manageable with compression
4. **Fallback:** Can use Ollama if API unavailable

#### Consequences

**Positive:**
- ✅ Best-in-class reasoning
- ✅ Predictable cost ($20/mo)
- ✅ Fallback option available

**Negative:**
- ⚠️ Token budget management required
- ⚠️ API dependency

**Trade-offs:**
- Accepted token budget constraint for best reasoning

---

### ADR-008: Implement Context Compression

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Token drain is major issue (40-50% from context accumulation). Need to reduce token usage.

#### Options Considered

| Strategy | Pros | Cons |
|----------|------|------|
| **No Compression** | - Simple<br>- Full context | - Token drain (200K exhausted in 2 weeks)<br>- Expensive |
| **Fixed Window** | - Simple<br>- Predictable | - Loses old context<br>- May lose important info |
| **Summarization** | - Preserves key info<br>- 60%+ reduction | - Requires LLM calls<br>- Some detail loss |
| **Hybrid** | - Best of both<br>- Flexible | - More complex |

#### Decision

**Selected: Hybrid (Fixed Window + Summarization)**

#### Implementation:
- Keep last 20 messages uncompressed
- Summarize older messages with Claude
- Store summaries in session
- Target: 60% token reduction

#### Consequences

**Positive:**
- ✅ 60%+ token reduction
- ✅ Stay within 200K/month budget
- ✅ Preserve important context

**Negative:**
- ⚠️ Some detail loss in summaries
- ⚠️ Extra LLM calls for summarization

**Trade-offs:**
- Accepted minor detail loss for major token savings

---

### ADR-009: Self-Host All Infrastructure

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Need to minimize costs while maintaining control and security.

#### Options Considered

| Component | Self-Hosted | Managed |
|-----------|-------------|---------|
| **Redis** | $0 (VPS) | $15-50/mo (Redis Cloud) |
| **Qdrant** | $0 (VPS) | $25-100/mo (Qdrant Cloud) |
| **n8n** | $0 (VPS) | $20-50/mo (n8n Cloud) |
| **VPS** | $5-10/mo | N/A |

#### Decision

**Selected: Self-Host All**

#### Rationale

1. **Cost:** $5-10/mo vs. $60-200/mo for managed
2. **Control:** Full control over configuration
3. **Learning:** Better understanding of system
4. **Budget:** Fits $25-30/mo total budget

#### Consequences

**Positive:**
- ✅ Minimal cost ($25-30/mo total)
- ✅ Full control over security
- ✅ No vendor lock-in

**Negative:**
- ⚠️ More operational overhead
- ⚠️ Responsible for backups, updates

**Trade-offs:**
- Accepted operational overhead for cost savings

---

### ADR-010: Start with CrewAI, Migrate to Hybrid Later

**Date:** March 1, 2026  
**Status:** ✅ Accepted  

#### Context

Evaluating whether to start with CrewAI only or hybrid (CrewAI + LangGraph) from the beginning.

#### Options Considered

| Approach | Pros | Cons |
|----------|------|------|
| **CrewAI Only** | - Faster start<br>- Simpler architecture<br>- Easier to learn | - May need migration later<br>- Limited workflow patterns |
| **Hybrid (CrewAI + LangGraph)** | - Best of both<br>- Future-proof | - 2x complexity<br>- 2x learning curve<br>- Overkill for initial use case |
| **LangGraph Only** | - Most flexible<br>- Production-ready | - Steep learning curve<br>- Overkill for simple workflows |

#### Decision

**Selected: Start with CrewAI, Migrate to Hybrid Later**

#### Rationale

1. **Speed:** Get working system in 2 weeks, not 4
2. **Learning:** Master CrewAI first, add LangGraph when needed
3. **Sufficiency:** CrewAI handles 90% of use cases
4. **Migration Path:** Can embed CrewAI crews in LangGraph nodes later

#### Migration Criteria:
- Need complex branching/cyclical workflows
- Need advanced debugging (time-travel, replay)
- Need conditional routing based on intermediate results

#### Consequences

**Positive:**
- ✅ Working system in 2 weeks
- ✅ Easier learning curve
- ✅ Clear migration path

**Negative:**
- ⚠️ May need to refactor later
- ⚠️ Limited to CrewAI workflow patterns initially

**Trade-offs:**
- Accepted potential refactoring for faster time-to-value

---

## Summary of Key Decisions

| Decision ID | Decision | Status |
|-------------|----------|--------|
| ADR-001 | Use CrewAI (not OpenClaw/MiniClaw) | ✅ Accepted |
| ADR-002 | Redis for session management | ✅ Accepted |
| ADR-003 | Qdrant for vector storage (RAG) | ✅ Accepted |
| ADR-004 | Playwright for browser automation | ✅ Accepted |
| ADR-005 | Telegram bot for interface | ✅ Accepted |
| ADR-006 | Defense in depth security | ✅ Accepted |
| ADR-007 | Claude API (Pro) with local fallback | ✅ Accepted |
| ADR-008 | Context compression (hybrid) | ✅ Accepted |
| ADR-009 | Self-host all infrastructure | ✅ Accepted |
| ADR-010 | Start with CrewAI, migrate to hybrid later | ✅ Accepted |

---

## Future Decisions (TBD)

- [ ] Database choice for application tracking (PostgreSQL vs. MongoDB)
- [ ] CI/CD pipeline (GitHub Actions vs. GitLab CI)
- [ ] Monitoring stack (Prometheus + Grafana vs. alternatives)
- [ ] Web dashboard framework (React vs. Vue vs. Svelte)

---

---

### ADR-007: Drop n8n, Use APScheduler

**Date:** March 1, 2026
**Status:** ✅ Accepted

#### Context

Original architecture included n8n for workflow scheduling. On a 2GB VPS, n8n consumes 300-500MB RAM, leaving insufficient headroom for Playwright + Redis + Qdrant.

#### Decision

Replace n8n with APScheduler running in-process.

#### Consequences

- **RAM savings**: ~400MB freed (300-500MB n8n → <10MB APScheduler)
- **Simpler ops**: No separate n8n container, no webhook URL config, no n8n UI to maintain
- **Trade-off**: Less visual workflow builder. Mitigated: schedules are defined in code (`scheduler/jobs.py`), fully version-controlled

---

### ADR-008: Python Router Instead of LLM Router

**Date:** March 1, 2026
**Status:** ✅ Accepted

#### Context

Commands like `/jobs`, `/trade`, `/briefing` are deterministic — they always route to the same crew. Using an LLM to route them wastes ~1,000 tokens/day (~30,000/month, ~13% of budget).

#### Decision

`router.py` is a plain Python class, not a CrewAI agent. Only free-text messages (non-commands) go to ConversationCrew.

#### Consequences

- **Token savings**: ~30,000 tokens/month
- **Latency**: Command routing is instant (no LLM call) vs ~1-2s with LLM routing
- **Trade-off**: Slightly less flexible routing. Acceptable since commands are predictable

---

### ADR-009: Browser Automation as Pluggable Framework

**Date:** March 1, 2026
**Status:** ✅ Accepted

#### Context

Original plan: one-off scripts per site. This creates maintenance hell — every site change breaks everything.

#### Decision

Three-layer browser framework:
1. `BrowserPool` — manages single browser instance (RAM constraint)
2. `BaseAdapter` — ABC that all site adapters inherit from
3. `ActionRegistry` — reusable actions (click, fill, screenshot, etc.)

Site adapters (LinkedIn, Indeed, Upwork) only implement `login()` and `search()`.

#### Consequences

- Adding new sites requires only implementing 2 methods
- `AntiDetection` is applied uniformly across all adapters
- Single Playwright instance keeps RAM at ~150MB

---

### ADR-010: Trading Safety — 3-Layer Architecture + Paper-First

**Date:** March 1, 2026
**Status:** ✅ Accepted

#### Context

Automated trading carries significant financial risk. A single bug could wipe the portfolio.

#### Decision

Three mandatory safety layers:
1. **Strategy Layer** (pure Python, no LLM): RSI, MACD, Bollinger Bands signal generation
2. **Risk Layer** (pure Python, no LLM): Position sizing, exposure limits, frequency limits, daily loss limit
3. **Approval Layer** (human-in-loop): Telegram InlineKeyboard with 15-min timeout

Hard limits (cannot be overridden):
- Max position: 5% portfolio per trade
- Max exposure: 20% total
- Max daily loss: 3% → auto-stop 24h
- Max 5 trades/day, min 30min between trades
- Paper trading default (TRADING_MODE=paper)
- Kill switch: `/trade stop`

#### Consequences

- No trade executes without explicit button press
- Python-based signals save ~600 tokens/day vs LLM-generated signals
- Paper trading for minimum 2 weeks before live mode

---

**Next Document:** [README.md](../README.md)
