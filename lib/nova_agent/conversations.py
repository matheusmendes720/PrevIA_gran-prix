"""
Conversation Manager - Thread-based chat history
Simple in-memory storage for conversation threads
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class Message:
    """A single message in a conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Thread:
    """A conversation thread."""
    id: str
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_message(self, role: str, content: str) -> Message:
        msg = Message(role=role, content=content)
        self.messages.append(msg)
        return msg
    
    def get_context(self, max_messages: int = 10) -> List[Dict]:
        """Get recent messages for LLM context."""
        recent = self.messages[-max_messages:]
        return [{"role": m.role, "content": m.content} for m in recent]
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "message_count": len(self.messages),
            "created_at": self.created_at.isoformat(),
        }


class ConversationManager:
    """
    Simple in-memory conversation manager.
    For production, replace with Redis or database.
    """
    
    def __init__(self, max_threads: int = 100):
        self._threads: Dict[str, Thread] = {}
        self.max_threads = max_threads
    
    def create_thread(self) -> Thread:
        """Create a new conversation thread."""
        thread_id = str(uuid.uuid4())[:8]
        thread = Thread(id=thread_id)
        
        # Evict oldest if at capacity
        if len(self._threads) >= self.max_threads:
            oldest_id = min(self._threads, key=lambda k: self._threads[k].created_at)
            del self._threads[oldest_id]
        
        self._threads[thread_id] = thread
        return thread
    
    def get_thread(self, thread_id: str) -> Optional[Thread]:
        """Get a thread by ID."""
        return self._threads.get(thread_id)
    
    def get_or_create(self, thread_id: Optional[str] = None) -> Thread:
        """Get existing thread or create new one."""
        if thread_id and thread_id in self._threads:
            return self._threads[thread_id]
        return self.create_thread()
    
    def list_threads(self) -> List[Dict]:
        """List all active threads."""
        return [t.to_dict() for t in self._threads.values()]


# Global instance
conversations = ConversationManager()
