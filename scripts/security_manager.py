"""
Security Manager
Data encryption, access control, and audit logging
"""

import logging
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import base64

logger = logging.getLogger(__name__)

# Optional crypto imports
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    logger.warning("cryptography not available - encryption features will be limited")


class SecurityManager:
    """Security manager for data protection"""
    
    def __init__(self, key_file: Optional[Path] = None):
        self.key_file = key_file or Path("data/.security_key")
        self.cipher = None
        self.audit_log = []
        
        if CRYPTO_AVAILABLE:
            self._initialize_encryption()
    
    def _initialize_encryption(self):
        """Initialize encryption"""
        if self.key_file.exists():
            with open(self.key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            self.key_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.key_file, 'wb') as f:
                f.write(key)
            logger.info("Generated new encryption key")
        
        self.cipher = Fernet(key)
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt data"""
        if not CRYPTO_AVAILABLE or not self.cipher:
            logger.warning("Encryption not available - returning hashed data")
            return hashlib.sha256(data.encode()).hexdigest()
        
        encrypted = self.cipher.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt data"""
        if not CRYPTO_AVAILABLE or not self.cipher:
            logger.warning("Decryption not available")
            return encrypted_data
        
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}")
            raise
    
    def hash_sensitive_data(self, data: str) -> str:
        """Hash sensitive data (one-way)"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def log_access(self, user: str, action: str, resource: str, success: bool = True):
        """Log access for audit trail"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user': user,
            'action': action,
            'resource': resource,
            'success': success,
        }
        
        self.audit_log.append(log_entry)
        logger.info(f"Access logged: {user} - {action} - {resource} - {'SUCCESS' if success else 'FAILED'}")
    
    def get_audit_log(self, limit: Optional[int] = None) -> List[Dict]:
        """Get audit log"""
        log = self.audit_log
        if limit:
            log = log[-limit:]
        return log
    
    def save_audit_log(self, filepath: Path):
        """Save audit log to file"""
        with open(filepath, 'w') as f:
            json.dump(self.audit_log, f, indent=2)
        logger.info(f"Audit log saved: {filepath}")


class AccessControl:
    """Access control for system resources"""
    
    def __init__(self):
        self.permissions = {}
        self.users = {}
    
    def add_user(self, username: str, role: str = 'user'):
        """Add user with role"""
        self.users[username] = {
            'role': role,
            'permissions': self._get_role_permissions(role),
        }
        logger.info(f"User added: {username} ({role})")
    
    def _get_role_permissions(self, role: str) -> List[str]:
        """Get permissions for role"""
        role_permissions = {
            'admin': ['read', 'write', 'delete', 'execute', 'export'],
            'user': ['read', 'export'],
            'viewer': ['read'],
        }
        return role_permissions.get(role, [])
    
    def check_permission(self, username: str, permission: str) -> bool:
        """Check if user has permission"""
        if username not in self.users:
            return False
        
        user_permissions = self.users[username]['permissions']
        return permission in user_permissions
    
    def require_permission(self, permission: str):
        """Decorator to require permission"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                # In real implementation, get username from context
                username = kwargs.get('username', 'anonymous')
                if not self.check_permission(username, permission):
                    raise PermissionError(f"User {username} does not have {permission} permission")
                return func(*args, **kwargs)
            return wrapper
        return decorator

