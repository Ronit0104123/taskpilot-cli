"""Core types for TaskPilot."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class TaskState(Enum):
    """Task lifecycle states."""
    INTAKE = "intake"
    PARSING = "parsing"
    CLARIFYING = "clarifying"
    RETRIEVING = "retrieving"
    PLANNING = "planning"
    REVIEWING = "reviewing"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskType(Enum):
    """Supported task types."""
    MEDICINE_FINDER = "medicine_finder"
    TRAVEL_PLANNER = "travel_planner"
    UNKNOWN = "unknown"


class MessageType(Enum):
    """Message types."""
    USER_INPUT = "user_input"
    PROGRESS_UPDATE = "progress_update"


@dataclass
class Entity:
    name: str
    value: Any
    confidence: float = 1.0
    source: str = "user"


@dataclass
class ParsedIntent:
    task_type: TaskType
    entities: Dict[str, Entity]
    confidence: float
    missing_required: List[str]
    missing_optional: List[str] = field(default_factory=list)
    raw_input: str = ""
    
    def has_missing_required(self) -> bool:
        return len(self.missing_required) > 0
    
    def get_entity_value(self, name: str, default: Any = None) -> Any:
        return self.entities[name].value if name in self.entities else default


@dataclass
class ClarificationQuestion:
    field_name: str
    question: str
    question_type: str
    options: List[str] = field(default_factory=list)
    default: Optional[str] = None
    required: bool = True


@dataclass
class ClarificationAnswer:
    field_name: str
    value: Any
    raw_input: str = ""


@dataclass
class PlanStep:
    step_id: str
    description: str
    action_type: str
    parameters: Dict[str, Any]
    requires_simulation: bool = True
    continue_on_failure: bool = False
    can_execute_real: bool = False
    estimated_duration_seconds: int = 30


@dataclass
class Plan:
    task_type: TaskType
    steps: List[PlanStep]
    summary: str
    requires_review: bool = False
    estimated_total_duration: int = 0
    confidence: float = 0.9
    
    def to_display_string(self) -> str:
        lines = [f"📋 Plan: {self.summary}", ""]
        for i, step in enumerate(self.steps, 1):
            lines.append(f"  {i}. {step.description}")
        return "\n".join(lines)


@dataclass
class ExecutionResult:
    step_id: str
    success: bool
    simulated: bool
    output: str
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Simulation:
    action_type: str
    content: str
    success: bool
    data: Dict[str, Any]
    disclaimer: str = "⚠️ THIS IS A SIMULATED RESULT - NO ACTUAL ACTION WAS TAKEN"
    
    def to_display_string(self) -> str:
        return f"{self.content}\n\n{self.disclaimer}"


@dataclass
class TaskResult:
    task_id: str
    task_type: TaskType
    success: bool
    state: TaskState
    summary: str
    details: Dict[str, Any] = field(default_factory=dict)
    simulations: List[Simulation] = field(default_factory=list)
    error: Optional[str] = None
    duration_seconds: float = 0
    
    @classmethod
    def failure_result(cls, task_id: str, task_type: TaskType, error: str) -> 'TaskResult':
        return cls(task_id=task_id, task_type=task_type, success=False, 
                   state=TaskState.FAILED, summary=f"Failed: {error}", error=error)


@dataclass
class TaskContext:
    task_id: str
    user_input: str
    state: TaskState
    parsed_intent: Optional[ParsedIntent] = None
    clarifications: List[ClarificationAnswer] = field(default_factory=list)
    gathered_data: Dict[str, Any] = field(default_factory=dict)
    plan: Optional[Plan] = None
    execution_results: List[ExecutionResult] = field(default_factory=list)
    
    def get_entity_value(self, name: str, default: Any = None) -> Any:
        if self.parsed_intent:
            val = self.parsed_intent.get_entity_value(name)
            if val is not None:
                return val
        for c in self.clarifications:
            if c.field_name == name:
                return c.value
        return default
    
    def update_entity(self, name: str, value: Any):
        if self.parsed_intent:
            self.parsed_intent.entities[name] = Entity(name=name, value=value)
            if name in self.parsed_intent.missing_required:
                self.parsed_intent.missing_required.remove(name)
