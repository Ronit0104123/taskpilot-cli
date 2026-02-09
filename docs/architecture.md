# Architecture

This document covers the technical implementation details of TaskPilot.

## System Overview

TaskPilot uses a pipeline of specialized agents coordinated by a central orchestrator. Each agent handles one phase of task completion, passing enriched context to the next.

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                             │
│         (Controls flow, manages state, handles errors)           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        TASK CONTEXT                              │
│   task_id, user_input, state, parsed_intent, entities,          │
│   gathered_data, plan, execution_results                         │
└─────────────────────────────────────────────────────────────────┘
                              │
       ┌──────────┬───────────┼───────────┬───────────┐
       ▼          ▼           ▼           ▼           ▼
   ┌────────┐ ┌────────┐ ┌──────────┐ ┌────────┐ ┌──────────┐
   │ Intent │ │Clarify │ │ Retrieve │ │  Plan  │ │ Execute  │
   │ Parser │ │ Agent  │ │  Agent   │ │ Agent  │ │  Agent   │
   └────────┘ └────────┘ └──────────┘ └────────┘ └──────────┘
```

## Context Lifecycle

1. **Creation** — User input received, new TaskContext created with unique task_id
2. **Enrichment** — Intent Parser adds task_type, entities, confidence
3. **Clarification** — Clarification Agent adds user answers, resolved entities
4. **Data Gathering** — Retrieval Agent adds external data
5. **Planning** — Planner Agent adds plan steps
6. **Execution** — Executor Agent adds results and simulations
7. **Completion** — Final state captured

## State Machine

```python
class TaskState(Enum):
    INTAKE = "intake"           # Initial user input received
    PARSING = "parsing"         # Understanding intent
    CLARIFYING = "clarifying"   # Gathering more info from user
    RETRIEVING = "retrieving"   # Fetching external data
    PLANNING = "planning"       # Creating action plan
    EXECUTING = "executing"     # Running/simulating actions
    COMPLETED = "completed"     # Task finished successfully
    FAILED = "failed"           # Task could not complete
    CANCELLED = "cancelled"     # User cancelled task

TRANSITIONS = {
    TaskState.INTAKE: [TaskState.PARSING],
    TaskState.PARSING: [TaskState.CLARIFYING, TaskState.RETRIEVING, TaskState.FAILED],
    TaskState.CLARIFYING: [TaskState.RETRIEVING, TaskState.CANCELLED],
    TaskState.RETRIEVING: [TaskState.PLANNING, TaskState.CLARIFYING, TaskState.FAILED],
    TaskState.PLANNING: [TaskState.EXECUTING],
    TaskState.EXECUTING: [TaskState.COMPLETED, TaskState.FAILED],
    TaskState.COMPLETED: [],
    TaskState.FAILED: [],
    TaskState.CANCELLED: [],
}
```

## Agent Interfaces

### Base Agent

All agents inherit from `BaseAgent`:

```python
class BaseAgent(ABC):
    def __init__(self, agent_id: str, config: Dict[str, Any]):
        self.agent_id = agent_id
        self.config = config
    
    @abstractmethod
    async def process(self, context: TaskContext) -> AgentResult:
        """Process the current context and return results."""
        pass
    
    @abstractmethod
    def can_handle(self, context: TaskContext) -> bool:
        """Check if this agent can handle the current context state."""
        pass
```

### Intent Parser Agent

Parses user input into structured intent using regex patterns.

```python
async def process(self, context: TaskContext) -> AgentResult:
    # 1. Classify task type using patterns
    task_type = self._classify_task(context.user_input)
    
    # 2. Extract entities (medicine name, location, dates, etc.)
    entities = self._extract_entities(context.user_input, task_type)
    
    # 3. Calculate confidence
    confidence = self._calculate_confidence(task_type, entities)
    
    # 4. Identify what's missing
    missing = self._identify_gaps(task_type, entities)
    
    return AgentResult.success_result(
        data={"parsed_intent": ParsedIntent(task_type, entities, confidence, missing)},
        next_state=TaskState.CLARIFYING if missing else TaskState.RETRIEVING
    )
```

### Clarification Agent

Generates follow-up questions based on missing information.

```python
async def process(self, context: TaskContext) -> AgentResult:
    missing = context.parsed_intent.missing_required
    templates = self.question_templates[context.parsed_intent.task_type]
    
    questions = []
    for field in missing[:3]:  # Max 3 questions at once
        if field in templates:
            questions.append(templates[field])
    
    return AgentResult.success_result(
        data={"questions": questions},
        next_state=TaskState.CLARIFYING
    )
```

### Retrieval Agent

Gathers data needed for task completion. Contains simulated data for pharmacies and travel destinations.

```python
async def process(self, context: TaskContext) -> AgentResult:
    task_type = context.parsed_intent.task_type
    
    if task_type == TaskType.MEDICINE_FINDER:
        data = await self._retrieve_pharmacy_data(context)
    elif task_type == TaskType.TRAVEL_PLANNER:
        data = await self._retrieve_travel_data(context)
    
    return AgentResult.success_result(
        data={"data": data},
        next_state=TaskState.PLANNING
    )
```

### Planner Agent

Creates step-by-step execution plans.

```python
async def process(self, context: TaskContext) -> AgentResult:
    task_type = context.parsed_intent.task_type
    gathered_data = context.gathered_data
    
    if task_type == TaskType.MEDICINE_FINDER:
        steps = self._create_medicine_plan(gathered_data)
    elif task_type == TaskType.TRAVEL_PLANNER:
        steps = self._create_travel_plan(gathered_data)
    
    plan = Plan(steps=steps)
    
    return AgentResult.success_result(
        data={"plan": plan},
        next_state=TaskState.EXECUTING
    )
```

### Executor Agent

Executes plan steps or generates simulations.

```python
async def process(self, context: TaskContext) -> AgentResult:
    results = []
    
    for step in context.plan.steps:
        # All actions are simulated with clear disclaimers
        result = await self._simulate_step(step, context)
        results.append(result)
    
    return AgentResult.success_result(
        data={"execution_results": results},
        next_state=TaskState.COMPLETED
    )
```

## Orchestrator

The orchestrator controls the entire flow:

```python
class Orchestrator:
    def __init__(self):
        self.agents = {
            "intent_parser": IntentParserAgent(),
            "clarification": ClarificationAgent(),
            "retrieval": RetrievalAgent(),
            "planner": PlannerAgent(),
            "executor": ExecutorAgent(),
        }
    
    async def run(self, user_input: str, ui_callback) -> TaskResult:
        context = TaskContext(user_input=user_input, state=TaskState.INTAKE)
        
        while context.state not in [TaskState.COMPLETED, TaskState.FAILED, TaskState.CANCELLED]:
            agent = self._get_agent_for_state(context.state)
            
            if agent:
                result = await agent.process(context)
                context = self._apply_result(context, result)
            
            # Handle UI interactions (clarification, progress updates)
            if context.state == TaskState.CLARIFYING:
                answers = await ui_callback("clarification", context.questions, context)
                context = self._apply_answers(context, answers)
        
        return TaskResult(context)
```

## Data Models

```python
@dataclass
class TaskContext:
    task_id: str
    user_input: str
    state: TaskState
    parsed_intent: Optional[ParsedIntent] = None
    gathered_data: Dict[str, Any] = field(default_factory=dict)
    plan: Optional[Plan] = None
    execution_results: List[Dict] = field(default_factory=list)

@dataclass
class ParsedIntent:
    task_type: TaskType
    entities: List[Entity]
    confidence: float
    missing_required: List[str]
    missing_optional: List[str]

@dataclass  
class Plan:
    steps: List[PlanStep]
    
@dataclass
class PlanStep:
    step_id: str
    action: str
    description: str
    parameters: Dict[str, Any]

@dataclass
class AgentResult:
    success: bool
    data: Dict[str, Any]
    message: str
    next_state: Optional[TaskState]
```

## Task Handlers

Task-specific configuration lives in `src/tasks/`:

```python
class MedicineFinderTask:
    task_type = TaskType.MEDICINE_FINDER
    
    @staticmethod
    def get_required_entities() -> List[str]:
        return ["medicine", "location"]
    
    @staticmethod
    def get_optional_entities() -> List[str]:
        return ["quantity", "urgency", "brand_preference"]
    
    @staticmethod
    def format_result_summary(result: Dict) -> str:
        # Format the final output for display
        ...
```

## Error Handling

Errors are caught at each agent level and in the orchestrator:

- Parse failures return clear error messages
- Missing data falls back to defaults where possible
- Unknown task types return helpful error
- No exceptions bubble up to user

```python
try:
    result = await agent.process(context)
except Exception as e:
    context.state = TaskState.FAILED
    context.error = str(e)
```

## File Structure

```
src/
├── core/
│   ├── orchestrator.py   # Main controller
│   ├── base_agent.py     # Agent base class
│   └── types.py          # Data models
├── agents/
│   ├── intent_parser.py  # Parse user input
│   ├── clarification.py  # Generate questions
│   ├── retrieval.py      # Gather data
│   ├── planner.py        # Create plans
│   └── executor.py       # Execute/simulate
├── tasks/
│   ├── medicine_finder.py
│   └── travel_planner.py
└── ui/
    └── cli.py            # Terminal interface
```

## Configuration

Key configurable values:

- `max_clarification_rounds: 3` — Prevent infinite question loops
- `max_pharmacies: 5` — Limit pharmacy results
- `max_plan_steps: 20` — Limit plan complexity

These are currently hardcoded but could be externalized to a config file.
