import time
from ..config import settings

class ConversationBufferWindowMemory:
    def __init__(self, k: int = 5, return_messages: bool = False):
        self.k = k
        self.history = []

    def save_context(self, inputs: dict, outputs: dict):
        self.history.append({"input": inputs["input"], "output": outputs["output"]})
        if len(self.history) > self.k:
            self.history = self.history[-self.k:]

    def load_memory_variables(self, inputs: dict) -> dict:
        history_str = ""
        for exchange in self.history:
            history_str += f"Human: {exchange['input']}\nAssistant: {exchange['output']}\n"
        return {"history": history_str}

class SessionMemory:
    def __init__(self, k: int):
        self.memory = ConversationBufferWindowMemory(k=k)
        self.last_active = time.time()

class ConversationMemory:
    """
    Per-session conversation history manager.
    """

    def __init__(self):
        self._sessions: dict[str, SessionMemory] = {}
        self.k = settings.MEMORY_WINDOW_K
        self.timeout = settings.SESSION_TIMEOUT_MINUTES * 60

    def get_or_create(self, session_id: str) -> ConversationBufferWindowMemory:
        """Returns existing session or creates new one."""
        self._cleanup_expired()
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionMemory(k=self.k)
        
        self._sessions[session_id].last_active = time.time()
        return self._sessions[session_id].memory

    def add_exchange(self, session_id: str, human: str, assistant: str) -> None:
        """Appends a Q/A pair to session history."""
        memory = self.get_or_create(session_id)
        memory.save_context({"input": human}, {"output": assistant})

    def get_history_string(self, session_id: str) -> str:
        """Returns formatted history string for prompt injection."""
        memory = self.get_or_create(session_id)
        return memory.load_memory_variables({})["history"]

    def clear_session(self, session_id: str) -> None:
        """Clears a session's history."""
        if session_id in self._sessions:
            del self._sessions[session_id]

    def list_sessions(self) -> list[str]:
        """Returns all active session IDs."""
        return list(self._sessions.keys())

    def _cleanup_expired(self):
        now = time.time()
        expired = [sid for sid, sm in self._sessions.items() if now - sm.last_active > self.timeout]
        for sid in expired:
            del self._sessions[sid]
