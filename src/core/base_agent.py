"""Base agent class."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .types import TaskState, TaskContext


@dataclass
class AgentResult:
    success: bool
    data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    message: str = ""
    next_state: Optional['TaskState'] = None
    
    @classmethod
    def success_result(cls, data: Dict[str, Any] = None, message: str = "",
                      next_state: 'TaskState' = None) -> 'AgentResult':
        return cls(success=True, data=data or {}, message=message, next_state=next_state)
    
    @classmethod
    def failure_result(cls, error: str, next_state: 'TaskState' = None) -> 'AgentResult':
        return cls(success=False, error=error, next_state=next_state)


class BaseAgent(ABC):
    def __init__(self, agent_id: str, config: Dict[str, Any] = None):
        self.agent_id = agent_id
        self.config = config or {}
    
    @abstractmethod
    async def process(self, context: 'TaskContext') -> AgentResult:
        pass
