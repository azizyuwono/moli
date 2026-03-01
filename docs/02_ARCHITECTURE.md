# 🏗️ Architecture Blueprint

**Document ID:** ARCH-001  
**Version:** 0.1.0  
**Status:** Draft  
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## 1. System Overview

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE LAYER                            │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    Telegram Bot (python-telegram-bot)            │   │
│  │  Commands: /start, /jobs, /apply, /briefing, /status, /session   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         SECURITY MIDDLEWARE LAYER                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │   Auth       │  │   Rate       │  │   Input      │  │   Audit    │  │
│  │   (Allowlist)│  │   Limiter    │  │  Validator   │  │   Logger   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         AGENT ORCHESTRATION LAYER (CrewAI)              │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    CrewAI Multi-Agent System                      │   │
│  │                                                                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐    │   │
│  │  │   Job        │  │   Resume     │  │   Application        │    │   │
│  │  │   Researcher │  │   Writer     │  │   Submitter          │    │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘    │   │
│  │                                                                   │   │
│  │  ┌──────────────┐  ┌──────────────┐                               │   │
│  │  │   Briefing   │  │   Conversation│                              │   │
│  │  │   Generator  │  │   Agent      │                               │   │
│  │  └──────────────┘  └──────────────┘                               │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         TOOL LAYER                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │   Job        │  │   Resume     │  │   Browser    │  │   Web      │  │
│  │   Scraper    │  │   Generator  │  │   (Playwright)│  │   Search   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MEMORY LAYER                                    │
│  ┌─────────────────────────────────┐  ┌────────────────────────────┐   │
│  │      Redis (Short-term)         │  │   Qdrant (Long-term RAG)   │   │
│  │  • Session storage (24h TTL)    │  │  • Vector embeddings       │   │
│  │  • Context compression          │  │  • Semantic search         │   │
│  │  • Semantic cache               │  │  • Memory retrieval        │   │
│  └─────────────────────────────────┘  └────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         EXECUTION LAYER                                 │
│  ┌─────────────────────────────────┐  ┌────────────────────────────┐   │
│  │      n8n Workflows              │  │   External APIs            │   │
│  │  • Job scraping workflow        │  │  • Claude API              │   │
│  │  • Auto-apply workflow          │  │  • LinkedIn/Indeed API     │   │
│  │  • Google Sheets logging        │  │  • Weather API             │   │
│  └─────────────────────────────────┘  └────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Specifications

### 2.1 Telegram Bot Interface

**Technology:** `python-telegram-bot` v20+

**Responsibilities:**
- Handle user commands
- Authenticate users (Telegram ID allowlist)
- Rate limiting
- Input validation
- Response formatting

**Key Classes:**
```python
# src/bot/telegram_bot.py

class AIBot:
    def __init__(self, token: str, allowed_users: List[str]):
        self.application = Application.builder().token(token).build()
        self.allowed_users = allowed_users
        self.session_manager = RedisSessionManager()
        self.rate_limiter = RateLimiter()
        
    async def authenticate(self, user_id: str) -> bool:
        return user_id in self.allowed_users
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # 1. Authenticate
        # 2. Rate limit check
        # 3. Input validation
        # 4. Route to agent
        # 5. Store in session
        # 6. Send response
        pass
```

---

### 2.2 Security Middleware

#### Authentication (`src/security/auth.py`)

```python
class AuthenticationMiddleware:
    def __init__(self, allowed_users: List[str]):
        self.allowed_users = set(allowed_users)
    
    async def __call__(self, update: Update, handler: Callable):
        user_id = str(update.effective_user.id)
        if user_id not in self.allowed_users:
            await update.message.reply("❌ Unauthorized access")
            return
        await handler(update, None)
```

#### Rate Limiting (`src/security/rate_limiter.py`)

```python
class RateLimiter:
    def __init__(self, cooldown_ms: int = 5000):
        self.cooldown_ms = cooldown_ms
        self.last_request: Dict[str, float] = {}
    
    async def check_rate_limit(self, user_id: str) -> Tuple[bool, int]:
        now = time.time() * 1000
        last = self.last_request.get(user_id, 0)
        
        if now - last < self.cooldown_ms:
            remaining = int((self.cooldown_ms - (now - last)) / 1000)
            return False, remaining
        
        self.last_request[user_id] = now
        return True, 0
```

#### Input Validation (`src/security/input_validator.py`)

```python
class InputValidator:
    BLOCKED_PATTERNS = [
        r'ignore previous',
        r'system prompt',
        r'<<<INPUT',
        r'override security',
        r'you are now',
        r'forget all'
    ]
    
    @classmethod
    def validate(cls, text: str) -> Tuple[bool, str]:
        if len(text) > 2000:
            return False, "Message too long (max 2000 chars)"
        
        for pattern in cls.BLOCKED_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return False, "Invalid input detected"
        
        return True, ""
```

#### Audit Logging (`src/security/audit_logger.py`)

```python
class AuditLogger:
    def __init__(self, log_file: str = 'audit.log'):
        self.logger = logging.getLogger('audit')
        handler = logging.FileHandler(log_file)
        formatter = logging.Formatter('%(asctime)s | %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log(self, user_id: str, action: str, status: str, details: dict = None):
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'action': action,
            'status': status,
            'details': details
        }
        self.logger.info(json.dumps(log_entry))
```

---

### 2.3 CrewAI Agent System

#### Job Researcher Agent (`src/agents/job_researcher.py`)

```python
from crewai import Agent

def create_job_researcher():
    return Agent(
        role='Senior Job Researcher',
        goal='Find high-quality remote Flutter/Python jobs',
        backstory='Expert in tech job markets with 10 years experience. '
                  'Skilled at finding hidden opportunities and evaluating company culture.',
        tools=[job_scraper_tool, web_search_tool],
        allow_delegation=False,
        verbose=True,
        max_iter=5,
        max_rpm=20
    )
```

#### Resume Writer Agent (`src/agents/resume_writer.py`)

```python
from crewai import Agent

def create_resume_writer():
    return Agent(
        role='Professional Resume Writer',
        goal='Create tailored resumes that pass ATS and impress hiring managers',
        backstory='Certified professional resume writer (CPRW) with 15 years experience. '
                  'Expert in ATS optimization and highlighting relevant achievements.',
        tools=[resume_generator_tool, pdf_generator_tool],
        allow_delegation=False,
        verbose=True,
        max_iter=3,
        max_rpm=15
    )
```

#### Application Submitter Agent (`src/agents/application_submitter.py`)

```python
from crewai import Agent

def create_application_submitter():
    return Agent(
        role='Job Application Specialist',
        goal='Submit job applications accurately and efficiently',
        backstory='Detail-oriented application specialist who has submitted 10,000+ '
                  'job applications. Expert in navigating ATS systems and avoiding common errors.',
        tools=[auto_apply_tool, screenshot_tool],
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_rpm=10
    )
```

#### Briefing Generator Agent (`src/agents/briefing_generator.py`)

```python
from crewai import Agent

def create_briefing_generator():
    return Agent(
        role='Daily Briefing Curator',
        goal='Create comprehensive daily briefings with relevant information',
        backstory='Former executive assistant with expertise in information synthesis. '
                  'Skilled at filtering noise and highlighting what matters.',
        tools=[weather_tool, calendar_tool, email_tool, news_tool],
        allow_delegation=False,
        verbose=True,
        max_iter=5,
        max_rpm=20
    )
```

---

### 2.4 Tool Specifications

#### Job Scraper Tool (`src/tools/job_scraper.py`)

```python
from playwright.sync_api import sync_playwright

class JobScraperTool:
    def __init__(self):
        self.sources = [
            'linkedin.com/jobs',
            'indeed.com',
            'glassdoor.com',
            'remoteok.com',
            'weworkremotely.com'
        ]
    
    def scrape(self, query: str, limit: int = 10) -> List[dict]:
        jobs = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for source in self.sources:
                page.goto(f'https://{source}/search?q={query}')
                job_elements = page.locator('[data-job-id]').all()
                
                for el in job_elements[:limit]:
                    jobs.append({
                        'title': el.locator('.job-title').inner_text(),
                        'company': el.locator('.company-name').inner_text(),
                        'location': el.locator('.location').inner_text(),
                        'salary': el.locator('.salary').inner_text() or 'N/A',
                        'url': el.locator('a').get_attribute('href'),
                        'posted': el.locator('.posted-date').inner_text(),
                        'source': source
                    })
            
            browser.close()
        return jobs
```

#### Auto Apply Tool (`src/tools/auto_apply.py`)

```python
class AutoApplyTool:
    def __init__(self):
        self.resume_path = '/path/to/base/resume.pdf'
    
    def apply(self, job_url: str, tailored_resume: str) -> dict:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)  # Visible for debugging
            page = browser.new_page()
            page.goto(job_url)
            
            # Detect application form type
            form_type = self.detect_form_type(page)
            
            if form_type == 'easy_apply':
                result = self.easy_apply(page, tailored_resume)
            elif form_type == 'external':
                result = self.external_apply(page, tailored_resume)
            else:
                result = {'status': 'unsupported', 'reason': 'Unknown form type'}
            
            browser.close()
            return result
    
    def detect_form_type(self, page) -> str:
        if page.locator('[data-easy-apply]').count() > 0:
            return 'easy_apply'
        elif page.locator('form#apply-form').count() > 0:
            return 'external'
        return 'unknown'
```

---

### 2.5 Memory Layer

#### Redis Session Manager (`src/storage/redis_session.py`)

```python
import redis
import json
from datetime import datetime

class RedisSessionManager:
    def __init__(self, host='localhost', port=6379, db=0):
        self.redis = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.ttl = 86400  # 24 hours
    
    async def get_session(self, user_id: str) -> dict:
        data = self.redis.get(f'session:{user_id}')
        return json.loads(data) if data else None
    
    async def save_session(self, user_id: str, session: dict):
        session['last_access'] = datetime.now().isoformat()
        self.redis.setex(
            f'session:{user_id}',
            self.ttl,
            json.dumps(session)
        )
    
    async def append_message(self, user_id: str, role: str, content: str):
        session = await self.get_session(user_id)
        if not session:
            session = {'messages': [], 'variables': {}, 'created_at': datetime.now().isoformat()}
        
        session['messages'].append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
        
        # Auto-compress if > 50 messages
        if len(session['messages']) > 50:
            session = await self.compress_session(session)
        
        await self.save_session(user_id, session)
    
    async def compress_session(self, session: dict) -> dict:
        # Keep last 20 messages, summarize older ones
        recent = session['messages'][-20:]
        old = session['messages'][:-20]
        
        if old:
            # Call LLM for summarization
            summary = await self.summarize_with_claude(old)
            session['messages'] = [
                {
                    'role': 'assistant',
                    'content': f'Summary of earlier conversation: {summary}',
                    'timestamp': datetime.now().isoformat(),
                    'is_summary': True
                }
            ] + recent
        
        return session
```

#### Qdrant RAG Manager (`src/storage/qdrant_rag.py`)

```python
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformers

class QdrantRAGManager:
    def __init__(self, host='localhost', port=6333, collection_name='memories'):
        self.client = QdrantClient(host=host, port=port)
        self.embeddings = SentenceTransformers('all-MiniLM-L6-v2')
        self.collection_name = collection_name
        self._ensure_collection()
    
    def _ensure_collection(self):
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE)
            )
    
    def store_memory(self, user_id: str, content: str, metadata: dict = None):
        embedding = self.embeddings.encode(content).tolist()
        
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=int(datetime.now().timestamp() * 1000),
                    vector=embedding,
                    payload={
                        'user_id': user_id,
                        'content': content,
                        'timestamp': datetime.now().isoformat(),
                        **(metadata or {})
                    }
                )
            ]
        )
    
    def retrieve_relevant(self, user_id: str, query: str, top_k: int = 5) -> List[str]:
        query_embedding = self.embeddings.encode(query).tolist()
        
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key='user_id',
                        match=models.MatchValue(value=user_id)
                    )
                ]
            )
        )
        
        return [r.payload['content'] for r in results]
```

---

## 3. Data Flow

### 3.1 User Command Flow

```
User (Telegram)
    │
    ▼
Telegram Bot receives message
    │
    ▼
Authentication Check (allowlist)
    │
    ▼
Rate Limit Check (5s cooldown)
    │
    ▼
Input Validation (prompt injection detection)
    │
    ▼
Route to appropriate CrewAI Agent
    │
    ▼
Agent executes task with Tools
    │
    ▼
Store in Redis Session + Qdrant Memory
    │
    ▼
Format response and send to Telegram
    │
    ▼
Log to Audit Logger
```

### 3.2 RAG Flow

```
User Query
    │
    ▼
Generate query embedding
    │
    ▼
Search Qdrant for relevant memories
    │
    ▼
Retrieve top-k relevant contexts
    │
    ▼
Inject into agent prompt
    │
    ▼
Agent generates grounded response
    │
    ▼
Store new memory in Qdrant
```

---

## 4. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  VPS (DigitalOcean/Linode, $5-10/mo)                            │
│  Ubuntu 22.04, 2GB RAM, 1 CPU                                   │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  Docker Containers                                         │ │
│  │                                                            │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │ │
│  │  │   AI Agent   │  │    Redis     │  │    Qdrant    │    │ │
│  │  │   (Python)   │  │  (Session)   │  │  (Vector DB) │    │ │
│  │  │   Port: N/A  │  │  Port: 6379  │  │  Port: 6333  │    │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘    │ │
│  │                                                            │ │
│  │  ┌──────────────┐  ┌──────────────┐                       │ │
│  │  │     n8n      │  │   Telegram   │                       │ │
│  │  │  (Workflow)  │  │   Bot API    │                       │ │
│  │  │  Port: 5678  │  │  (External)  │                       │ │
│  │  └──────────────┘  └──────────────┘                       │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Security Architecture

### 5.1 Defense in Depth

```
Layer 1: Authentication
├── Telegram ID allowlist
└── RBAC (admin vs user roles)

Layer 2: Input Validation
├── Message length check (max 2000 chars)
├── Prompt injection pattern detection
└── Command whitelist validation

Layer 3: Execution Sandboxing
├── Shell commands in ~/sandbox directory
├── No sudo/root access
├── Command timeout (30s)
└── Resource limits (memory, CPU)

Layer 4: Data Protection
├── Encrypted credentials (Fernet)
├── TLS for API calls
├── Redis password authentication
└── Qdrant access control

Layer 5: Audit & Monitoring
├── All actions logged
├── Alert on suspicious activity
└── Regular security audits
```

---

## 6. Scalability Considerations

### 6.1 Horizontal Scaling (Future)

```
┌─────────────────────────────────────────────────────────┐
│  Load Balancer (nginx)                                   │
└─────────────────────────────────────────────────────────┘
         │              │              │
         ▼              ▼              ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  Agent 1    │ │  Agent 2    │ │  Agent 3    │
│  (Docker)   │ │  (Docker)   │ │  (Docker)   │
└─────────────┘ └─────────────┘ └─────────────┘
         │              │              │
         └──────────────┴──────────────┘
                        │
                        ▼
              ┌─────────────────┐
              │  Redis Cluster  │
              │  Qdrant Cluster │
              └─────────────────┘
```

### 6.2 Vertical Scaling

| Component | Initial | Scale Up |
|-----------|---------|----------|
| VPS RAM | 2GB | 4GB → 8GB → 16GB |
| VPS CPU | 1 core | 2 → 4 → 8 cores |
| Redis | Single instance | Redis Cluster |
| Qdrant | Single node | Qdrant Cluster |

---

## 7. Monitoring & Observability

### 7.1 Metrics to Track

| Metric | Collection Method | Alert Threshold |
|--------|-------------------|-----------------|
| Token usage | Claude API response headers | >200K/month |
| Response time | Timestamp diff (request → response) | >30s |
| Failure rate | Agent task error tracking | >10% |
| Redis memory | Redis INFO command | >80% capacity |
| Qdrant storage | Qdrant API | >80% capacity |
| Active sessions | Redis key count | N/A |

### 7.2 Logging Strategy

```python
# Structured JSON logging
{
  "timestamp": "2026-03-01T10:00:00Z",
  "level": "INFO",
  "service": "ai-agent",
  "user_id": "123456789",
  "action": "job_search",
  "status": "success",
  "duration_ms": 2500,
  "tokens_used": 1500,
  "details": {
    "query": "Flutter Developer Remote",
    "results_count": 10
  }
}
```

---

## 8. Disaster Recovery

### 8.1 Backup Strategy

| Component | Backup Method | Frequency | Retention |
|-----------|---------------|-----------|-----------|
| Redis | RDB snapshot + AOF | Continuous | 7 days |
| Qdrant | Snapshot API | Daily | 30 days |
| Audit logs | File rotation | Weekly | 90 days |
| Code | Git (GitHub) | Per commit | Forever |

### 8.2 Recovery Procedures

**Redis Data Loss:**
1. Stop application
2. Restore from latest RDB snapshot
3. Replay AOF if available
4. Restart application

**Qdrant Data Loss:**
1. Stop Qdrant container
2. Restore from latest snapshot
3. Restart Qdrant container
4. Re-index recent memories if needed

---

## 9. References

- [CrewAI Documentation](https://docs.crewai.com/)
- [Redis Documentation](https://redis.io/docs/)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [Playwright Documentation](https://playwright.dev/python/)
- [python-telegram-bot Documentation](https://docs.python-telegram-bot.org/)

---

**Next Document:** [Agent Specifications](03_AGENT_SPECIFICATIONS.md)
