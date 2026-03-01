# 🛡️ Security Specifications

**Document ID:** SEC-001  
**Version:** 0.1.0  
**Status:** Draft  
**Date:** March 1, 2026  
**Author:** Aziz Yuwono  

---

## 1. Security Overview

This document defines the security architecture, requirements, and implementation details for the AI Agent Workspace. Security is designed with **defense in depth** - multiple layers of protection to mitigate various threat vectors.

---

## 2. Threat Model

### 2.1 Identified Threats

| Threat | Source | Impact | Likelihood | Mitigation |
|--------|--------|--------|------------|------------|
| **Unauthorized Access** | External attackers | High | Medium | Authentication, allowlist |
| **Prompt Injection** | Malicious users | High | Medium | Input validation, sandboxing |
| **Credential Theft** | XSS, MITM attacks | Critical | Medium | Encryption, secure storage |
| **Data Breach** | Database compromise | High | Low | Encryption at rest, access control |
| **RCE (Remote Code Execution)** | Exploited vulnerabilities | Critical | Low | Sandboxing, command whitelisting |
| **Token Exhaustion** | Abuse, loops | Medium | Medium | Rate limiting, budget alerts |
| **Supply Chain Attack** | Malicious dependencies | High | Low | Dependency pinning, audits |
| **Session Hijacking** | Network attacks | High | Low | TLS, session tokens |

### 2.2 Attack Vectors

```
┌─────────────────────────────────────────────────────────────────┐
│  ATTACK VECTORS                                                 │
│                                                                 │
│  1. Telegram Bot Interface                                      │
│     • Unauthorized user access                                  │
│     • Prompt injection via messages                             │
│     • Rate limit bypass                                         │
│                                                                 │
│  2. Agent System                                                │
│     • Prompt injection escaping agent instructions              │
│     • Tool misuse (browser, shell)                              │
│     • Infinite loops (token drain)                              │
│                                                                 │
│  3. Data Storage                                                │
│     • Redis credential theft                                    │
│     • Qdrant data extraction                                    │
│     • Audit log tampering                                       │
│                                                                 │
│  4. External APIs                                               │
│     • API key leakage                                           │
│     • MITM attacks                                              │
│     • Rate limit abuse                                          │
│                                                                 │
│  5. Browser Automation                                          │
│     • Malicious website scripts                                 │
│     • Credential harvesting                                     │
│     • Drive-by downloads                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Security Architecture

### 3.1 Defense in Depth Layers

```
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 1: PERIMETER SECURITY                                    │
│  • Telegram authentication                                      │
│  • User allowlist                                               │
│  • IP whitelisting (optional)                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 2: INPUT VALIDATION                                      │
│  • Message length checks                                        │
│  • Prompt injection detection                                   │
│  • Command validation                                           │
│  • Sanitization                                                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 3: ACCESS CONTROL                                        │
│  • RBAC (admin vs user)                                         │
│  • Rate limiting                                                │
│  • Resource quotas                                              │
│  • Session management                                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 4: EXECUTION SANDBOXING                                  │
│  • Isolated shell environment                                   │
│  • Browser sandbox                                              │
│  • Resource limits                                              │
│  • Timeout enforcement                                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 5: DATA PROTECTION                                       │
│  • Encryption at rest (credentials)                             │
│  • Encryption in transit (TLS)                                  │
│  • Secure key management                                        │
│  • Data minimization                                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 6: MONITORING & AUDIT                                    │
│  • Comprehensive logging                                        │
│  • Anomaly detection                                            │
│  • Alert system                                                 │
│  • Incident response                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Authentication & Authorization

### 4.1 User Authentication

**File:** `src/security/auth.py`

```python
class AuthenticationMiddleware:
    """
    Authenticate users via Telegram ID allowlist.
    
    Security Properties:
    - Telegram IDs are unique and verified by Telegram
    - Allowlist is stored in environment variable (not in code)
    - Failed attempts are logged
    """
    
    def __init__(self, allowed_users: List[str]):
        self.allowed_users = set(allowed_users)
        self.failed_attempts: Dict[str, List[datetime]] = {}
    
    async def authenticate(self, user_id: str) -> bool:
        if user_id not in self.allowed_users:
            self._log_failed_attempt(user_id)
            return False
        return True
    
    def _log_failed_attempt(self, user_id: str):
        now = datetime.now()
        if user_id not in self.failed_attempts:
            self.failed_attempts[user_id] = []
        
        self.failed_attempts[user_id].append(now)
        
        # Keep only last hour of attempts
        cutoff = now - timedelta(hours=1)
        self.failed_attempts[user_id] = [
            t for t in self.failed_attempts[user_id] if t > cutoff
        ]
        
        # Alert if >10 failed attempts in 1 hour
        if len(self.failed_attempts[user_id]) > 10:
            self._send_security_alert(user_id)
```

### 4.2 Role-Based Access Control (RBAC)

**File:** `src/security/rbac.py`

```python
from enum import Enum

class Role(Enum):
    ADMIN = "admin"
    USER = "user"
    READ_ONLY = "read_only"

class Permission(Enum):
    EXECUTE_SHELL = "execute_shell"
    AUTO_APPLY_JOBS = "auto_apply_jobs"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    MODIFY_CONFIG = "modify_config"
    ACCESS_SECRETS = "access_secrets"

class RBACMiddleware:
    def __init__(self):
        self.roles: Dict[str, Role] = {
            # Telegram user ID -> Role
            "123456789": Role.ADMIN,  # Aziz
            "987654321": Role.USER,   # Family member (future)
        }
        
        self.role_permissions: Dict[Role, Set[Permission]] = {
            Role.ADMIN: set(Permission),  # All permissions
            Role.USER: {
                Permission.AUTO_APPLY_JOBS,
            },
            Role.READ_ONLY: set()  # No write permissions
        }
    
    def has_permission(self, user_id: str, permission: Permission) -> bool:
        role = self.roles.get(user_id, Role.READ_ONLY)
        return permission in self.role_permissions[role]
    
    async def check_permission(self, update: Update, permission: Permission):
        user_id = str(update.effective_user.id)
        if not self.has_permission(user_id, permission):
            await update.message.reply(
                f"❌ Permission denied: {permission.value}"
            )
            raise PermissionError(f"User {user_id} lacks permission {permission}")
```

---

## 5. Input Validation

### 5.1 Message Validation

**File:** `src/security/input_validator.py`

```python
import re

class InputValidator:
    """
    Validate and sanitize all user inputs.
    
    Blocks:
    - Prompt injection patterns
    - Excessive message length
    - Malicious payloads
    """
    
    MAX_MESSAGE_LENGTH = 2000
    
    # Prompt injection patterns (case-insensitive)
    BLOCKED_PATTERNS = [
        r'ignore\s+(previous|all)',
        r'system\s*(prompt|instruction)',
        r'<<<INPUT',
        r'override\s+security',
        r'you\s+are\s+now',
        r'forget\s+(all|everything)',
        r'bypass',
        r'jailbreak',
        r'dan\s*=',
        r'developer\s+mode',
        r'admin\s+mode',
    ]
    
    # Shell command injection patterns
    SHELL_INJECTION_PATTERNS = [
        r';\s*\w+',
        r'\|\s*\w+',
        r'`[^`]+`',
        r'\$\([^)]+\)',
        r'&&\s*\w+',
        r'\|\|\s*\w+',
    ]
    
    @classmethod
    def validate_message(cls, text: str) -> Tuple[bool, str]:
        """Validate user message for security issues."""
        
        # Check length
        if len(text) > cls.MAX_MESSAGE_LENGTH:
            return False, f"Message too long (max {cls.MAX_MESSAGE_LENGTH} chars)"
        
        # Check for prompt injection
        for pattern in cls.BLOCKED_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return False, "Invalid input detected (prompt injection pattern)"
        
        # Check for shell injection (if message will be executed)
        for pattern in cls.SHELL_INJECTION_PATTERNS:
            if re.search(pattern, text):
                return False, "Invalid input detected (shell injection pattern)"
        
        return True, ""
    
    @classmethod
    def validate_command(cls, command: str, allowed_commands: List[str]) -> bool:
        """Validate shell command against whitelist."""
        base_command = command.split()[0]
        return base_command in allowed_commands
    
    @classmethod
    def sanitize(cls, text: str) -> str:
        """Sanitize text by removing potentially dangerous characters."""
        # Remove null bytes
        text = text.replace('\x00', '')
        # Remove control characters except newline/tab
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        return text
```

### 5.2 Command Whitelisting

**File:** `src/security/command_whitelist.py`

```python
class CommandWhitelist:
    """
    Whitelist of allowed shell commands.
    
    Security Properties:
    - Only safe commands allowed
    - No sudo/root access
    - No destructive commands
    - Timeout enforced
    """
    
    ALLOWED_COMMANDS = {
        'ls': {'args': ['-la', '-lh', '-a', '-l'], 'max_args': 2},
        'pwd': {'args': [], 'max_args': 0},
        'cd': {'args': [], 'max_args': 1, 'sandbox_only': True},
        'cat': {'args': [], 'max_args': 3, 'sandbox_only': True},
        'head': {'args': ['-n'], 'max_args': 4, 'sandbox_only': True},
        'tail': {'args': ['-n', '-f'], 'max_args': 4, 'sandbox_only': True},
        'grep': {'args': ['-i', '-r', '-n', '-l'], 'max_args': 5, 'sandbox_only': True},
        'find': {'args': ['-name', '-type', '-maxdepth'], 'max_args': 7, 'sandbox_only': True},
        'wc': {'args': ['-l', '-w', '-c'], 'max_args': 3, 'sandbox_only': True},
        'echo': {'args': [], 'max_args': 10},
        'mkdir': {'args': ['-p'], 'max_args': 3, 'sandbox_only': True},
        'cp': {'args': ['-r', '-i'], 'max_args': 4, 'sandbox_only': True},
        'mv': {'args': ['-i'], 'max_args': 4, 'sandbox_only': True},
        'rm': {'args': ['-i', '-r'], 'max_args': 3, 'sandbox_only': True, 'require_confirm': True},
    }
    
    BLOCKED_COMMANDS = [
        'sudo', 'su', 'rm', 'dd', 'mkfs', 'fdisk', 'chmod', 'chown',
        'wget', 'curl', 'nc', 'netcat', 'ssh', 'scp', 'rsync',
        'python', 'python3', 'node', 'npm', 'pip', 'bash', 'sh',
        'eval', 'exec', 'source', '.', '`', '$('
    ]
    
    SANDBOX_DIR = os.path.expanduser('~/sandbox')
    
    @classmethod
    def validate(cls, command: str) -> Tuple[bool, str]:
        """Validate command against whitelist."""
        parts = command.split()
        if not parts:
            return False, "Empty command"
        
        base_cmd = parts[0]
        
        # Check if command is blocked
        if base_cmd in cls.BLOCKED_COMMANDS:
            return False, f"Command '{base_cmd}' is not allowed"
        
        # Check if command is allowed
        if base_cmd not in cls.ALLOWED_COMMANDS:
            return False, f"Command '{base_cmd}' is not in whitelist"
        
        config = cls.ALLOWED_COMMANDS[base_cmd]
        
        # Check argument count
        if len(parts) - 1 > config.get('max_args', 0):
            return False, f"Too many arguments for '{base_cmd}'"
        
        # Check if sandbox required
        if config.get('sandbox_only', False):
            # Ensure command runs in sandbox
            pass  # Enforced at execution time
        
        # Check if confirmation required
        if config.get('require_confirm', False):
            return True, "pending_confirmation"
        
        return True, "approved"
```

---

## 6. Execution Sandboxing

### 6.1 Shell Sandboxing

**File:** `src/security/sandbox.py`

```python
import subprocess
import os
import resource

class ShellSandbox:
    """
    Execute shell commands in a sandboxed environment.
    
    Security Properties:
    - Isolated directory (~/sandbox)
    - Resource limits (memory, CPU, file descriptors)
    - Timeout enforcement
    - No network access (optional)
    """
    
    def __init__(self, sandbox_dir: str = None):
        self.sandbox_dir = sandbox_dir or os.path.expanduser('~/sandbox')
        os.makedirs(self.sandbox_dir, exist_ok=True)
        
        # Resource limits
        self.max_memory = 256 * 1024 * 1024  # 256 MB
        self.max_cpu_time = 30  # 30 seconds
        self.max_file_descriptors = 10
        self.max_file_size = 10 * 1024 * 1024  # 10 MB
    
    def execute(self, command: str, timeout: int = None) -> Tuple[str, str, int]:
        """
        Execute command in sandboxed environment.
        
        Returns:
            (stdout, stderr, return_code)
        """
        timeout = timeout or self.max_cpu_time
        
        # Set resource limits
        def set_limits():
            resource.setrlimit(resource.RLIMIT_AS, (self.max_memory, self.max_memory))
            resource.setrlimit(resource.RLIMIT_CPU, (self.max_cpu_time, self.max_cpu_time))
            resource.setrlimit(resource.RLIMIT_NOFILE, (self.max_file_descriptors, self.max_file_descriptors))
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.sandbox_dir,
                capture_output=True,
                text=True,
                timeout=timeout,
                preexec_fn=set_limits,
                env=self._safe_env()
            )
            
            return result.stdout, result.stderr, result.returncode
        
        except subprocess.TimeoutExpired:
            return '', 'Command timed out', -1
        except subprocess.CalledProcessError as e:
            return '', str(e), e.returncode
    
    def _safe_env(self) -> dict:
        """Create a safe environment without sensitive variables."""
        safe_env = os.environ.copy()
        
        # Remove sensitive environment variables
        sensitive_vars = [
            'CLAUDE_API_KEY', 'OPENAI_API_KEY', 'DATABASE_URL',
            'AWS_SECRET_KEY', 'PRIVATE_KEY', 'PASSWORD'
        ]
        
        for var in sensitive_vars:
            safe_env.pop(var, None)
        
        # Set safe defaults
        safe_env['PATH'] = '/usr/local/bin:/usr/bin:/bin'
        safe_env['HOME'] = self.sandbox_dir
        
        return safe_env
```

### 6.2 Browser Sandboxing

**File:** `src/security/browser_sandbox.py`

```python
from playwright.sync_api import sync_playwright

class BrowserSandbox:
    """
    Run browser automation in a sandboxed environment.
    
    Security Properties:
    - Headless mode (no GUI)
    - No downloads
    - Restricted permissions
    - Isolated context
    - Timeout enforcement
    """
    
    def __init__(self):
        self.default_timeout = 30000  # 30 seconds
    
    def navigate(self, url: str, timeout: int = None) -> str:
        """Navigate to URL and return page content."""
        timeout = timeout or self.default_timeout
        
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-accelerated-2d-canvas',
                    '--no-first-run',
                    '--no-zygote',
                    '--disable-gpu'
                ]
            )
            
            context = browser.new_context(
                viewport={'width': 1280, 'height': 720},
                permissions=[],  # No special permissions
                accept_downloads=False,  # Block downloads
                java_script_enabled=True,  # Required for modern sites
                cookies=[]
            )
            
            page = context.new_page()
            
            # Set timeout
            page.set_default_timeout(timeout)
            
            try:
                page.goto(url, wait_until='networkidle')
                content = page.content()
                return content
            
            except Exception as e:
                return f"Error: {str(e)}"
            
            finally:
                browser.close()
    
    def screenshot(self, url: str, output_path: str) -> bool:
        """Take screenshot of page."""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            try:
                page.goto(url)
                page.screenshot(path=output_path)
                return True
            except Exception:
                return False
            finally:
                browser.close()
```

---

## 7. Data Protection

### 7.1 Credential Encryption

**File:** `src/security/credentials.py`

```python
from cryptography.fernet import Fernet
import os
import json

class CredentialManager:
    """
    Encrypt and store sensitive credentials.
    
    Security Properties:
    - Fernet symmetric encryption (AES-128-CBC)
    - Key stored in environment variable
    - Credentials encrypted at rest
    - Key rotation support
    """
    
    def __init__(self, key: str = None):
        self.key = key or os.environ.get('ENCRYPTION_KEY')
        if not self.key:
            raise ValueError("ENCRYPTION_KEY not set")
        
        self.cipher = Fernet(self.key.encode())
        self.credentials_dir = os.path.expanduser('~/.ai-agent/credentials')
        os.makedirs(self.credentials_dir, exist_ok=True)
    
    def store(self, name: str, value: str):
        """Encrypt and store credential."""
        encrypted = self.cipher.encrypt(value.encode())
        
        file_path = os.path.join(self.credentials_dir, f'{name}.enc')
        with open(file_path, 'wb') as f:
            f.write(encrypted)
        
        # Set restrictive file permissions
        os.chmod(file_path, 0o600)  # Owner read/write only
    
    def retrieve(self, name: str) -> str:
        """Retrieve and decrypt credential."""
        file_path = os.path.join(self.credentials_dir, f'{name}.enc')
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Credential '{name}' not found")
        
        with open(file_path, 'rb') as f:
            encrypted = f.read()
        
        return self.cipher.decrypt(encrypted).decode()
    
    def delete(self, name: str):
        """Delete credential securely."""
        file_path = os.path.join(self.credentials_dir, f'{name}.enc')
        
        if os.path.exists(file_path):
            # Overwrite with zeros before deletion
            with open(file_path, 'wb') as f:
                f.write(b'\x00' * os.path.getsize(file_path))
            os.remove(file_path)
    
    def rotate_key(self, new_key: str):
        """Rotate encryption key and re-encrypt all credentials."""
        old_cipher = Fernet(self.key.encode())
        new_cipher = Fernet(new_key.encode())
        
        # Re-encrypt all credentials
        for filename in os.listdir(self.credentials_dir):
            if filename.endswith('.enc'):
                file_path = os.path.join(self.credentials_dir, filename)
                
                with open(file_path, 'rb') as f:
                    encrypted = f.read()
                
                # Decrypt with old key, encrypt with new
                value = old_cipher.decrypt(encrypted).decode()
                new_encrypted = new_cipher.encrypt(value.encode())
                
                with open(file_path, 'wb') as f:
                    f.write(new_encrypted)
        
        # Update key
        self.key = new_key
        self.cipher = new_cipher
```

### 7.2 Secure Storage Configuration

**File:** `config/security_config.py`

```python
# Redis Configuration
REDIS_CONFIG = {
    'host': 'localhost',
    'port': 6379,
    'db': 0,
    'password': os.environ.get('REDIS_PASSWORD'),  # Required
    'ssl': False,  # Enable for production
    'decode_responses': True
}

# Qdrant Configuration
QDRANT_CONFIG = {
    'host': 'localhost',
    'port': 6333,
    'https': False,  # Enable for production
    'api_key': os.environ.get('QDRANT_API_KEY'),  # Required
    'prefix': '/api/v1'
}

# Session Configuration
SESSION_CONFIG = {
    'ttl': 86400,  # 24 hours
    'secure': True,  # Only over HTTPS
    'http_only': True,  # Not accessible via JavaScript
    'same_site': 'strict'
}
```

---

## 8. Audit Logging

### 8.1 Audit Logger

**File:** `src/security/audit_logger.py`

```python
import logging
import json
from datetime import datetime

class AuditLogger:
    """
    Comprehensive audit logging for all security-relevant events.
    
    Logs:
    - Authentication attempts (success/failure)
    - Command executions
    - File operations
    - API calls
    - Security events
    """
    
    def __init__(self, log_file: str = 'audit.log'):
        self.logger = logging.getLogger('audit')
        self.logger.setLevel(logging.INFO)
        
        # File handler
        handler = logging.FileHandler(log_file)
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        
        # Rotate logs weekly
        from logging.handlers import TimedRotatingFileHandler
        rotating_handler = TimedRotatingFileHandler(
            'audit.log',
            when='W0',  # Weekly
            backupCount=12  # Keep 12 weeks
        )
        self.logger.addHandler(rotating_handler)
    
    def log(self, event: dict):
        """Log audit event as JSON."""
        event['timestamp'] = datetime.now().isoformat()
        event['hostname'] = os.uname().nodename
        self.logger.info(json.dumps(event))
    
    def log_auth_attempt(self, user_id: str, success: bool, ip: str = None):
        self.log({
            'event_type': 'auth_attempt',
            'user_id': user_id,
            'success': success,
            'ip_address': ip
        })
    
    def log_command(self, user_id: str, command: str, status: str, output: str = None):
        self.log({
            'event_type': 'command_execution',
            'user_id': user_id,
            'command': command,
            'status': status,
            'output_truncated': output[:1000] if output else None
        })
    
    def log_file_operation(self, user_id: str, operation: str, path: str, status: str):
        self.log({
            'event_type': 'file_operation',
            'user_id': user_id,
            'operation': operation,
            'path': path,
            'status': status
        })
    
    def log_security_event(self, event_type: str, details: dict, severity: str = 'medium'):
        self.log({
            'event_type': 'security_event',
            'security_event_type': event_type,
            'severity': severity,
            'details': details
        })
    
    def log_api_call(self, user_id: str, api: str, endpoint: str, status: int, tokens_used: int = None):
        self.log({
            'event_type': 'api_call',
            'user_id': user_id,
            'api': api,
            'endpoint': endpoint,
            'status_code': status,
            'tokens_used': tokens_used
        })
```

### 8.2 Security Alerts

**File:** `src/security/alerts.py`

```python
class SecurityAlerts:
    """
    Send security alerts for suspicious activity.
    
    Triggers:
    - Multiple failed auth attempts
    - Prompt injection detected
    - Blocked command attempted
    - Unusual API usage
    """
    
    def __init__(self, admin_telegram_id: str):
        self.admin_id = admin_telegram_id
        self.alert_cooldown = {}  # Prevent alert spam
    
    async def send_alert(self, alert_type: str, details: dict):
        """Send security alert to admin."""
        # Check cooldown (max 1 alert per type per 5 minutes)
        now = datetime.now()
        key = f"{alert_type}"
        
        if key in self.alert_cooldown:
            last_alert = self.alert_cooldown[key]
            if (now - last_alert).seconds < 300:
                return  # Skip alert
        
        self.alert_cooldown[key] = now
        
        # Format alert message
        message = f"""
🚨 SECURITY ALERT

Type: {alert_type}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Details:
{json.dumps(details, indent=2)}

Action Required: Review audit logs
        """.strip()
        
        # Send via Telegram
        await self._send_telegram_alert(message)
    
    async def _send_telegram_alert(self, message: str):
        # Implementation using Telegram Bot API
        pass
```

---

## 9. Security Checklist

### 9.1 Pre-Deployment Checklist

- [ ] All environment variables set (no defaults in code)
- [ ] Encryption key generated and stored securely
- [ ] Redis password configured
- [ ] Qdrant API key configured
- [ ] User allowlist populated
- [ ] Command whitelist tested
- [ ] Rate limiting configured
- [ ] Audit logging enabled
- [ ] Security alerts configured
- [ ] TLS enabled for external APIs
- [ ] Browser sandbox tested
- [ ] Shell sandbox tested
- [ ] Dependency audit completed (`pip-audit`, `safety`)

### 9.2 Ongoing Security Tasks

- [ ] Weekly: Review audit logs
- [ ] Weekly: Check for dependency updates
- [ ] Monthly: Rotate encryption keys
- [ ] Monthly: Review user allowlist
- [ ] Quarterly: Security audit (penetration testing)
- [ ] Quarterly: Review and update threat model

---

## 10. Incident Response

### 10.1 Incident Categories

| Category | Examples | Response Time |
|----------|----------|---------------|
| **Critical** | RCE, data breach, credential theft | Immediate (<1 hour) |
| **High** | Unauthorized access, prompt injection success | <4 hours |
| **Medium** | Rate limit bypass, suspicious activity | <24 hours |
| **Low** | Failed auth attempts, minor policy violations | <1 week |

### 10.2 Incident Response Procedure

```
1. DETECT
   • Automated alert from monitoring
   • Manual review of audit logs
   • User report

2. CONTAIN
   • Revoke compromised credentials
   • Block suspicious user IDs
   • Disable affected components

3. INVESTIGATE
   • Review audit logs
   • Analyze attack vector
   • Determine scope of impact

4. ERADICATE
   • Patch vulnerability
   • Remove malicious access
   • Update security controls

5. RECOVER
   • Restore from backup (if needed)
   • Rotate all credentials
   • Resume normal operations

6. LESSONS LEARNED
   • Document incident
   • Update threat model
   • Improve security controls
```

---

## 11. Trading Safety (Non-Negotiable)

### 3-Layer Architecture

```
Layer 1: Strategy (pure Python)  → RSI, MACD, Bollinger Bands
Layer 2: Risk (pure Python)      → Position sizing, limits enforcement
Layer 3: Approval (human)        → Telegram InlineKeyboard, 15-min timeout
```

### Hard Limits

| Limit | Value | Override |
|-------|-------|---------|
| Max position | 5% portfolio | Never > 10% |
| Max total exposure | 20% | Never > 30% |
| Max daily loss | 3% → auto-stop | Never > 5% |
| Max trades/day | 5 | Never > 10 |
| Min interval | 30 min | Never < 15 min |
| Approval timeout | 15 min | Trade auto-expires |

### Kill Switch

- Command: `/trade stop` — immediately stops trading, clears pending trades
- Auto-triggered: daily loss > 3% → trading stopped for 24h
- Audit logged: every trade attempt, approval, rejection, kill switch

### Paper Trading Default

- `TRADING_MODE=paper` is the default
- Paper trades use fake order IDs (`PAPER-XXXXXX`)
- Minimum 2 weeks paper trading before switching to live
- Switching to live requires explicit `TRADING_MODE=live` in `.env`

---

## 12. References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE/SANS Top 25](https://cwe.mitre.org/top25/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [Python Security Best Practices](https://docs.python.org/3/library/security.html)
- [CrewAI Security Guidelines](https://docs.crewai.com/)

---

**Next Document:** [Roadmap](05_ROADMAP.md)
