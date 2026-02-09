"""Main orchestrator for TaskPilot."""

from datetime import datetime
from typing import Any, Callable, Dict

from .types import TaskContext, TaskState, TaskType, TaskResult


class Orchestrator:
    def __init__(self, ui_callback: Callable = None):
        self.agents: Dict[str, Any] = {}
        self.ui_callback = ui_callback or self._default_ui_callback
    
    def register_agent(self, agent) -> None:
        self.agents[agent.agent_id] = agent
    
    async def run(self, user_input: str) -> TaskResult:
        start_time = datetime.now()
        
        # Create context (shared state between agents)
        context = TaskContext(
            task_id=f"task_{datetime.now().strftime('%H%M%S')}",
            user_input=user_input,
            state=TaskState.INTAKE
        )
        
        try:
            # STEP 1: Parse intent - "What does the user want?"
            result = await self.agents["intent_parser"].process(context)
            if not result.success:
                return TaskResult.failure_result(context.task_id, TaskType.UNKNOWN, "Failed to parse")
            context.parsed_intent = result.data["parsed_intent"]
            
            # STEP 2: Clarify - "Do we need more info?"
            if context.parsed_intent.has_missing_required():
                clarify_result = await self.agents["clarification"].process(context)
                if clarify_result.success and clarify_result.data.get("questions"):
                    answers = await self.ui_callback("clarification", clarify_result.data["questions"], context)
                    if answers:
                        for answer in answers:
                            context.update_entity(answer.field_name, answer.value)
            
            # STEP 3: Retrieve - "Gather external data"
            await self.ui_callback("progress", "Gathering information...", context)
            retrieve_result = await self.agents["retrieval"].process(context)
            if retrieve_result.success:
                context.gathered_data = retrieve_result.data.get("data", {})
            
            # STEP 4: Plan - "Create action steps"
            await self.ui_callback("progress", "Creating plan...", context)
            plan_result = await self.agents["planner"].process(context)
            if plan_result.success:
                context.plan = plan_result.data["plan"]
            
            # STEP 5: Execute - "Do it (or simulate)"
            await self.ui_callback("progress", "Executing plan...", context)
            exec_result = await self.agents["executor"].process(context)
            if exec_result.success:
                context.execution_results = exec_result.data.get("results", [])
            
            # Return result
            duration = (datetime.now() - start_time).total_seconds()
            simulations = [r.data.get("simulation") for r in context.execution_results 
                          if r.simulated and r.data.get("simulation")]
            
            return TaskResult(
                task_id=context.task_id,
                task_type=context.parsed_intent.task_type,
                success=True,
                state=TaskState.COMPLETED,
                summary=f"{context.parsed_intent.task_type.value} completed",
                details={
                    "gathered_data": context.gathered_data,
                    "execution_results": [r.__dict__ for r in context.execution_results]
                },
                simulations=simulations,
                duration_seconds=duration
            )
            
        except Exception as e:
            return TaskResult.failure_result(context.task_id, TaskType.UNKNOWN, str(e))
    
    async def _default_ui_callback(self, action: str, data: Any, context: TaskContext) -> Any:
        return [] if action == "clarification" else None
