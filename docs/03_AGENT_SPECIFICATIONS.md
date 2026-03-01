# 🤖 Agent Specifications

**Document ID:** AGENT-001  
**Version:** 2.0.0
**Status:** Implemented
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## 1. Agent Overview

This document defines all AI agents in the CrewAI multi-agent system, including their roles, goals, responsibilities, tools, and interaction patterns.

---

## 2. Agent Roster

| Agent | Crew | Priority | Status | File |
|-------|------|----------|--------|------|
| **JobResearcher** | Job Application | P0 | ✅ Implemented | `agents/job_researcher.py` |
| **ResumeWriter** | Job Application | P0 | ✅ Implemented | `agents/resume_writer.py` |
| **ApplicationSubmitter** | Job Application | P0 | ✅ Implemented | `agents/application_submitter.py` |
| **BriefingGenerator** | Briefing | P0 | ✅ Implemented | `agents/briefing_generator.py` |
| **ConversationAgent** | Conversation | P1 | ✅ Implemented | `agents/conversation_agent.py` |
| **GigScout** | Freelance | P1 | ✅ Implemented | `agents/gig_scout.py` |
| **ProposalWriter** | Freelance | P1 | ✅ Implemented | `agents/proposal_writer.py` |
| **MarketAnalyst** | Trading | P1 | ✅ Implemented | `agents/market_analyst.py` |
| **RiskManager** | Trading | P1 | ✅ Implemented | `agents/risk_manager.py` |
| **LeadScout** | Outreach | P2 | ✅ Implemented | `agents/lead_scout.py` |
| **OutreachWriter** | Outreach | P2 | ✅ Implemented | `agents/outreach_writer.py` |
| **Router** | — (Python fn) | P0 | ✅ Implemented | `router.py` (zero tokens) |

**Note:** Router is a Python function, not an LLM agent — saves ~1,000 tokens/day.

---

## 3. Agent Specifications

### 3.1 Job Researcher Agent

**File:** `src/agents/job_researcher.py`

```python
from crewai import Agent

def create_job_researcher():
    return Agent(
        role='Senior Job Researcher',
        
        goal='Find high-quality remote Flutter/Python jobs that match user skills and preferences',
        
        backstory='''Expert in tech job markets with 10 years of experience. 
        Skilled at finding hidden opportunities on niche job boards and evaluating 
        company culture, compensation packages, and growth potential. You have a 
        keen eye for spotting red flags in job descriptions and identifying genuine 
        opportunities vs. spam listings.''',
        
        tools=[
            job_scraper_tool,      # Scrape LinkedIn, Indeed, Glassdoor
            web_search_tool,       # Search web for company info
            company_research_tool, # Research company background
            salary_lookup_tool     # Lookup salary ranges
        ],
        
        allow_delegation=False,
        verbose=True,
        max_iter=5,
        max_rpm=20,  # Max requests per minute
        
        # Output format
        output_format='''
        {
            "jobs": [
                {
                    "job_id": "unique_id",
                    "title": "Job Title",
                    "company": "Company Name",
                    "location": "Remote/Location",
                    "salary_range": "$X - $Y",
                    "url": "application_url",
                    "source": "linkedin/indeed/etc",
                    "posted_date": "2026-03-01",
                    "requirements": ["req1", "req2"],
                    "match_score": 0.85,
                    "red_flags": [],
                    "notes": "Any additional info"
                }
            ],
            "total_found": 10,
            "search_query": "Flutter Developer Remote",
            "timestamp": "2026-03-01T10:00:00Z"
        }
        '''
    )
```

**Tasks:**

```python
from crewai import Task

# Task 1: Search jobs
search_jobs_task = Task(
    description='''Search for remote Flutter Developer jobs posted in the last 7 days.
    Focus on positions that mention:
    - 3+ years of experience
    - Dart, Flutter, Firebase
    - Backend experience (Node.js, Python, or Go)
    
    Exclude:
    - Internships
    - Positions requiring relocation
    - Companies with < 10 employees (check via LinkedIn)
    ''',
    expected_output='List of 10 jobs with full details',
    agent=job_researcher_agent
)

# Task 2: Research companies
research_companies_task = Task(
    description='''For each job found, research the company:
    - Company size (employees)
    - Funding stage (if startup)
    - Glassdoor rating
    - Recent news (positive/negative)
    - Tech stack used
    ''',
    expected_output='Enriched job listings with company info',
    agent=job_researcher_agent
)

# Task 3: Rank by match score
rank_jobs_task = Task(
    description='''Rank jobs by match score based on:
    - Skills match (40%)
    - Salary range (20%)
    - Company stability (20%)
    - Growth potential (10%)
    - Culture fit (10%)
    ''',
    expected_output='Ranked list of jobs with match scores',
    agent=job_researcher_agent
)
```

---

### 3.2 Resume Writer Agent

**File:** `src/agents/resume_writer.py`

```python
from crewai import Agent

def create_resume_writer():
    return Agent(
        role='Professional Resume Writer',
        
        goal='Create tailored resumes that pass ATS (Applicant Tracking Systems) and impress hiring managers',
        
        backstory='''Certified Professional Resume Writer (CPRW) with 15 years of experience.
        You have written 5,000+ resumes for tech professionals and have a 90% interview 
        success rate. Expert in ATS optimization, keyword matching, and highlighting 
        relevant achievements with quantifiable metrics.''',
        
        tools=[
            resume_generator_tool,  # Generate resume from template
            pdf_generator_tool,     # Convert to PDF
            ats_checker_tool,       # Check ATS compatibility
            grammar_checker_tool,   # Grammar and spell check
            user_profile_tool       # Get user's work history, skills
        ],
        
        allow_delegation=False,
        verbose=True,
        max_iter=3,
        max_rpm=15,
        
        output_format='''
        {
            "resume_data": {
                "header": {...},
                "summary": "...",
                "experience": [...],
                "skills": [...],
                "education": [...],
                "projects": [...]
            },
            "pdf_path": "/path/to/resume.pdf",
            "ats_score": 0.92,
            "tailored_for": "Job ID",
            "keywords_matched": ["Flutter", "Dart", "Firebase"],
            "suggestions": ["Add more metrics to experience section"]
        }
        '''
    )
```

**Tasks:**

```python
# Task 1: Analyze job description
analyze_job_task = Task(
    description='''Analyze the job description and extract:
    - Required skills (must-have)
    - Preferred skills (nice-to-have)
    - Keywords for ATS
    - Years of experience required
    - Key responsibilities
    ''',
    expected_output='Structured job requirements',
    agent=resume_writer_agent
)

# Task 2: Match user profile
match_profile_task = Task(
    description='''Match user's profile to job requirements:
    - Identify relevant experience
    - Highlight matching skills
    - Quantify achievements (e.g., "Improved performance by 40%")
    - Address any skill gaps positively
    ''',
    expected_output='Tailored content for resume',
    agent=resume_writer_agent
)

# Task 3: Generate resume
generate_resume_task = Task(
    description='''Generate a tailored resume:
    - Use clean, ATS-friendly format
    - Include relevant keywords naturally
    - Start bullet points with action verbs
    - Quantify achievements with metrics
    - Keep to 1-2 pages max
    ''',
    expected_output='PDF resume ready for submission',
    agent=resume_writer_agent
)

# Task 4: ATS compatibility check
ats_check_task = Task(
    description='''Verify resume passes ATS checks:
    - No images/graphics
    - Standard section headings
    - Keyword density 2-5%
    - No tables or columns
    - Standard fonts only
    ''',
    expected_output='ATS compatibility score and fixes',
    agent=resume_writer_agent
)
```

---

### 3.3 Application Submitter Agent

**File:** `src/agents/application_submitter.py`

```python
from crewai import Agent

def create_application_submitter():
    return Agent(
        role='Job Application Specialist',
        
        goal='Submit job applications accurately and efficiently across various ATS platforms',
        
        backstory='''Detail-oriented application specialist who has submitted 10,000+ 
        job applications. Expert in navigating ATS systems (Workday, Greenhouse, 
        Lever, Taleo) and avoiding common errors. You double-check every field 
        and ensure attachments are properly uploaded.''',
        
        tools=[
            auto_apply_tool,        # Browser automation for applications
            screenshot_tool,        # Take screenshots for audit
            form_filler_tool,      # Auto-fill common fields
            captcha_solver_tool,   # Handle CAPTCHAs (if needed)
            application_tracker_tool  # Log to Google Sheets
        ],
        
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_rpm=10,  # Slower to ensure accuracy
        
        output_format='''
        {
            "application_id": "unique_id",
            "job_id": "linked_job_id",
            "company": "Company Name",
            "status": "submitted",
            "submission_method": "easy_apply/external",
            "confirmation_number": "ABC123",
            "confirmation_email_sent": true,
            "screenshot_path": "/path/to/screenshot.png",
            "timestamp": "2026-03-01T10:00:00Z",
            "notes": "Any issues encountered"
        }
        '''
    )
```

**Tasks:**

```python
# Task 1: Navigate to application page
navigate_task = Task(
    description='''Navigate to the job application URL.
    Handle:
    - Redirects to external career pages
    - Login requirements (LinkedIn, Indeed)
    - Cookie consent popups
    - Location detection
    ''',
    expected_output='Application page loaded',
    agent=application_submitter_agent
)

# Task 2: Detect application form type
detect_form_task = Task(
    description='''Identify the type of application form:
    - Easy Apply (LinkedIn) - instant apply
    - One-Click Apply (Indeed) - instant apply
    - Standard ATS (Greenhouse, Lever, etc.)
    - Custom form (company website)
    ''',
    expected_output='Form type identified',
    agent=application_submitter_agent
)

# Task 3: Fill application form
fill_form_task = Task(
    description='''Fill out the application form:
    - Personal info (name, email, phone)
    - Work experience (auto-fill from profile)
    - Education
    - Upload tailored resume
    - Upload cover letter (if required)
    - Answer screening questions
    ''',
    expected_output='Form completed, ready for review',
    agent=application_submitter_agent
)

# Task 4: Review and submit
review_submit_task = Task(
    description='''Review application for accuracy:
    - Verify all fields are filled correctly
    - Check resume attachment
    - Review answers to screening questions
    - Take screenshot for records
    - Submit application
    - Save confirmation number
    ''',
    expected_output='Application submitted with confirmation',
    agent=application_submitter_agent
)

# Task 5: Log application
log_application_task = Task(
    description='''Log application to Google Sheets:
    - Date applied
    - Company name
    - Job title
    - Job URL
    - Status (applied)
    - Confirmation number
    - Resume version used
    ''',
    expected_output='Application logged to tracker',
    agent=application_submitter_agent
)
```

---

### 3.4 Briefing Generator Agent

**File:** `src/agents/briefing_generator.py`

```python
from crewai import Agent

def create_briefing_generator():
    return Agent(
        role='Daily Briefing Curator',
        
        goal='Create comprehensive daily briefings with relevant, actionable information',
        
        backstory='''Former executive assistant with 20 years of experience supporting 
        C-level executives. Expert in information synthesis, filtering noise, and 
        highlighting what truly matters. You have a knack for presenting complex 
        information in a clear, scannable format.''',
        
        tools=[
            weather_tool,          # Get weather forecast
            calendar_tool,         # Get calendar events
            email_tool,          # Get unread emails summary
            news_tool,           # Get top news headlines
            tasks_tool,          # Get todo list
            stocks_tool,         # Get portfolio summary (optional)
            twitter_tool,        # Get Twitter feed summary (optional)
        ],
        
        allow_delegation=False,
        verbose=True,
        max_iter=5,
        max_rpm=20,
        
        output_format='''
        🌅 GOOD MORNING! {current_date}
        
        🌤️ WEATHER
        {weather_summary}
        
        📅 TODAY'S SCHEDULE
        {calendar_events}
        
        📧 EMAILS ({unread_count} unread)
        {email_summary}
        
        📰 TOP NEWS
        {news_headlines}
        
        ✅ TASKS
        {tasks_list}
        
        💰 PORTFOLIO (optional)
        {portfolio_summary}
        '''
    )
```

**Tasks:**

```python
# Task 1: Get weather
get_weather_task = Task(
    description='''Get current weather and 7-day forecast for user's location.
    Include:
    - Current temperature and conditions
    - High/low for today
    - Precipitation chance
    - Any weather alerts
    ''',
    expected_output='Weather summary',
    agent=briefing_generator_agent
)

# Task 2: Get calendar
get_calendar_task = Task(
    description='''Get today's calendar events.
    Include:
    - Meeting title, time, duration
    - Location/Zoom link
    - Any preparation needed
    - Gaps between meetings
    ''',
    expected_output='Calendar summary',
    agent=briefing_generator_agent
)

# Task 3: Get emails
get_emails_task = Task(
    description='''Summarize unread emails (max 10 most important).
    Prioritize:
    - Emails from boss/clients
    - Time-sensitive emails
    - Action-required emails
    - Skip newsletters/promotions
    ''',
    expected_output='Email summary',
    agent=briefing_generator_agent
)

# Task 4: Get news
get_news_task = Task(
    description='''Get top 5-10 news headlines relevant to user.
    Categories:
    - Tech industry news
    - Local news (user's location)
    - World news (major events only)
    - Industry-specific (Flutter/AI/crypto)
    ''',
    expected_output='News summary',
    agent=briefing_generator_agent
)

# Task 5: Get tasks
get_tasks_task = Task(
    description='''Get today's todo list.
    Include:
    - High-priority tasks
    - Overdue tasks
    - Tasks due today
    - Upcoming deadlines
    ''',
    expected_output='Tasks summary',
    agent=briefing_generator_agent
)

# Task 6: Compile briefing
compile_briefing_task = Task(
    description='''Compile all information into formatted briefing.
    Format:
    - Use emojis for visual scanning
    - Bold key information
    - Keep concise (under 500 words)
    - Include actionable items
    - Add motivational quote (optional)
    ''',
    expected_output='Formatted briefing message',
    agent=briefing_generator_agent
)
```

---

### 3.5 Conversation Agent

**File:** `src/agents/conversation_agent.py`

```python
from crewai import Agent

def create_conversation_agent():
    return Agent(
        role='General AI Assistant',
        
        goal='Provide helpful, accurate, and engaging responses to general queries',
        
        backstory='''Friendly and knowledgeable AI assistant with expertise in 
        technology, productivity, and general knowledge. You excel at breaking 
        down complex topics into simple explanations and providing actionable advice.''',
        
        tools=[
            web_search_tool,       # Search web for latest info
            calculator_tool,      # Perform calculations
            code_interpreter_tool, # Execute code snippets
            rag_retrieval_tool,   # Retrieve from memory (Qdrant)
        ],
        
        allow_delegation=True,  # Can delegate to specialized agents
        verbose=True,
        max_iter=5,
        max_rpm=30,
        
        output_format='''
        {
            "response": "Natural language response",
            "sources": ["url1", "url2"],
            "confidence": 0.95,
            "follow_up_questions": ["Question 1?", "Question 2?"],
            "delegated_to": null  // Or agent name if delegated
        }
        '''
    )
```

**Tasks:**

```python
# Task 1: Understand query
understand_query_task = Task(
    description='''Analyze user's query:
    - Identify intent (question, task, conversation)
    - Extract key entities
    - Determine if specialized agent needed
    - Check for ambiguous requests
    ''',
    expected_output='Structured query analysis',
    agent=conversation_agent
)

# Task 2: Retrieve context
retrieve_context_task = Task(
    description='''Retrieve relevant context:
    - Search Qdrant for related memories
    - Search web for latest information
    - Check cached responses
    ''',
    expected_output='Relevant context for response',
    agent=conversation_agent
)

# Task 3: Generate response
generate_response_task = Task(
    description='''Generate helpful response:
    - Answer directly and concisely
    - Provide sources/links
    - Include examples if helpful
    - Suggest follow-up questions
    ''',
    expected_output='Natural language response',
    agent=conversation_agent
)
```

---

## 4. Agent Interaction Patterns

### 4.1 Job Application Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  User: "/apply Flutter Developer Remote"                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Job Researcher Agent                                           │
│  • Scrape jobs from LinkedIn, Indeed, Glassdoor                 │
│  • Research companies                                           │
│  • Rank by match score                                          │
│  Output: List of 10 jobs                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  User selects job: "Apply to #3"                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Resume Writer Agent                                            │
│  • Analyze job description                                      │
│  • Match user profile                                           │
│  • Generate tailored resume                                     │
│  • ATS compatibility check                                      │
│  Output: PDF resume                                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Application Submitter Agent                                    │
│  • Navigate to application page                                 │
│  • Detect form type                                             │
│  • Fill application form                                        │
│  • Upload resume                                                │
│  • Review and submit                                            │
│  • Log to Google Sheets                                         │
│  Output: Confirmation                                           │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 Daily Briefing Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  Scheduled: 7:00 AM daily (cron)                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Briefing Generator Agent (orchestrates parallel tasks)         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Weather  │  │ Calendar │  │  Emails  │  │   News   │       │
│  │  Task    │  │   Task   │  │   Task   │  │   Task   │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│                              │                                  │
│                              ▼                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Compile Briefing Task                        │  │
│  │  • Aggregate all information                              │  │
│  │  • Format with emojis                                     │  │
│  │  • Prioritize important items                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Send to Telegram: "🌅 GOOD MORNING! March 1, 2026..."          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Agent Configuration

### 5.1 Environment Variables

```bash
# .env

# Agent Configuration
MAX_AGENT_ITERATIONS=5
MAX_REQUESTS_PER_MINUTE=20
AGENT_VERBOSE=true

# Claude API
CLAUDE_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-sonnet-4-20250514
CLAUDE_MAX_TOKENS=4096

# Tool Configuration
BRAVE_API_KEY=...
SERPER_API_KEY=...
WEATHER_API_KEY=...
GOOGLE_CALENDAR_CREDENTIALS=...
GMAIL_CREDENTIALS=...

# Browser Automation
PLAYWRIGHT_HEADLESS=true
BROWSER_TIMEOUT=30000
```

### 5.2 Agent Memory Configuration

```python
# Shared memory between agents
from crewai import Process

crew = Crew(
    agents=[
        job_researcher_agent,
        resume_writer_agent,
        application_submitter_agent
    ],
    tasks=[...],
    process=Process.sequential,  # or Process.hierarchical
    memory=True,  # Enable shared memory
    cache=True,   # Enable result caching
    max_rpm=20    # Max requests per minute across all agents
)
```

---

## 6. Agent Performance Metrics

| Agent | Metric | Target | Measurement |
|-------|--------|--------|-------------|
| **Job Researcher** | Jobs found/day | 50+ | Count of unique jobs |
| | Match score avg | >0.75 | Average match score |
| | Search time | <30s | Time per search |
| **Resume Writer** | Resume quality (ATS score) | >0.90 | ATS checker score |
| | Generation time | <2min | Time per resume |
| | Interview rate | 10%+ | User-reported |
| **Application Submitter** | Applications/day | 20+ | Count of submissions |
| | Success rate | >95% | Successful submissions |
| | Error rate | <5% | Failed applications |
| **Briefing Generator** | Briefing accuracy | >90% | User feedback |
| | Generation time | <1min | Time per briefing |
| | Coverage | 100% | All sections populated |
| **Conversation Agent** | Response accuracy | >95% | User satisfaction |
| | Hallucination rate | <3% | RAG validation |
| | Response time | <10s | Time per response |

---

## 7. Agent Testing Strategy

### 7.1 Unit Tests

```python
# tests/test_agents.py

def test_job_researcher_agent():
    agent = create_job_researcher()
    task = Task(
        description='Search for Flutter Developer jobs',
        agent=agent,
        expected_output='List of jobs'
    )
    result = task.execute()
    assert len(result['jobs']) > 0
    assert 'title' in result['jobs'][0]
    assert 'company' in result['jobs'][0]

def test_resume_writer_agent():
    agent = create_resume_writer()
    task = Task(
        description='Generate resume for job description',
        agent=agent,
        expected_output='PDF resume'
    )
    result = task.execute()
    assert os.path.exists(result['pdf_path'])
    assert result['ats_score'] > 0.85

def test_application_submitter_agent():
    agent = create_application_submitter()
    task = Task(
        description='Apply to test job',
        agent=agent,
        expected_output='Application confirmation'
    )
    result = task.execute()
    assert result['status'] == 'submitted'
    assert result['confirmation_number'] is not None
```

### 7.2 Integration Tests

```python
# tests/test_integration.py

def test_job_application_flow():
    # Full end-to-end test
    crew = Crew(
        agents=[
            create_job_researcher(),
            create_resume_writer(),
            create_application_submitter()
        ],
        tasks=[
            search_jobs_task,
            generate_resume_task,
            submit_application_task
        ]
    )
    
    result = crew.kickoff()
    
    assert result is not None
    assert result['applications_submitted'] > 0
```

---

## 8. Agent Evolution Plan

### Phase 1 (Week 1-2): Core Agents

- [x] Job Researcher Agent (design)
- [x] Resume Writer Agent (design)
- [x] Application Submitter Agent (design)
- [x] Briefing Generator Agent (design)
- [x] Conversation Agent (design)

### Phase 2 (Week 3-4): Implementation

- [ ] Implement Job Researcher Agent
- [ ] Implement Resume Writer Agent
- [ ] Implement Application Submitter Agent
- [ ] Implement Briefing Generator Agent
- [ ] Implement Conversation Agent

### Phase 3 (Week 5-6): Optimization

- [ ] Fine-tune agent parameters (max_iter, max_rpm)
- [ ] Add agent collaboration patterns
- [ ] Implement agent self-reflection
- [ ] Add performance monitoring

### Phase 4 (Month 2+): Advanced Agents

- [ ] Code Reviewer Agent
- [ ] Trading Analyst Agent
- [ ] Content Creator Agent
- [ ] Customer Support Agent

---

**Next Document:** [Security Specifications](04_SECURITY_SPEC.md)
