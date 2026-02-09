"""Planner Agent."""

from typing import Any, Dict, List
import uuid

from src.core.base_agent import BaseAgent, AgentResult
from src.core.types import TaskContext, TaskState, TaskType, Plan, PlanStep


class PlannerAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("planner", config)
    
    def can_handle(self, context: TaskContext) -> bool:
        return context.state == TaskState.PLANNING
    
    async def process(self, context: TaskContext) -> AgentResult:
        if not context.parsed_intent:
            return AgentResult.failure_result(
                "No parsed intent available for planning"
            )
        
        task_type = context.parsed_intent.task_type
        
        if task_type == TaskType.MEDICINE_FINDER:
            plan = await self._create_medicine_plan(context)
        elif task_type == TaskType.TRAVEL_PLANNER:
            plan = await self._create_travel_plan(context)
        else:
            return AgentResult.failure_result(
                f"No planning strategy for task type: {task_type}"
            )
        
        return AgentResult.success_result(
            data={"plan": plan},
            message=f"Created plan with {len(plan.steps)} steps",
            next_state=TaskState.REVIEWING if plan.requires_review else TaskState.EXECUTING
        )
    
    async def _create_medicine_plan(self, context: TaskContext) -> Plan:
        pharmacies = context.gathered_data.get("pharmacies", [])
        medicine = context.get_entity_value("medicine", "medicine")
        quantity = context.get_entity_value("quantity", "1 strip")
        
        steps = []
        
        available_pharmacies = [
            p for p in pharmacies 
            if p.get("availability") in ["in_stock", "low_stock"]
        ]
        
        if not available_pharmacies:
            available_pharmacies = pharmacies[:3]
        
        for i, pharmacy in enumerate(available_pharmacies[:3]):
            step_id = f"call_{i+1}"
            
            steps.append(PlanStep(
                step_id=step_id,
                description=f"Call {pharmacy['name']} to confirm availability",
                action_type="phone_call",
                parameters={
                    "pharmacy": pharmacy,
                    "medicine": medicine,
                    "quantity": quantity,
                    "phone": pharmacy["phone"],
                },
                can_execute_real=False,
                requires_simulation=True,
                continue_on_failure=True,
                estimated_duration_seconds=120,
            ))
        

        steps.append(PlanStep(
            step_id="reserve",
            description="Reserve medicine at available pharmacy",
            action_type="reservation",
            parameters={
                "medicine": medicine,
                "quantity": quantity,
            },
            can_execute_real=False,
            requires_simulation=True,
            continue_on_failure=False,
            estimated_duration_seconds=60,
        ))
        
        steps.append(PlanStep(
            step_id="directions",
            description="Get directions to the pharmacy",
            action_type="directions",
            parameters={},
            can_execute_real=False,
            requires_simulation=True,
            continue_on_failure=True,
            estimated_duration_seconds=30,
        ))
        
        return Plan(
            task_type=TaskType.MEDICINE_FINDER,
            steps=steps,
            summary=f"Find {medicine} at nearby pharmacies",
            requires_review=False,
            estimated_total_duration=sum(s.estimated_duration_seconds for s in steps),
            confidence=0.9,
        )
    
    async def _create_travel_plan(self, context: TaskContext) -> Plan:
        data = context.gathered_data
        destination = data.get("destination", "Destination")
        attractions = data.get("attractions", [])
        accommodations = data.get("accommodations", [])
        logistics = data.get("logistics", {})
        
        search_params = data.get("search_params", {})
        num_days = search_params.get("num_days", 5)
        budget = search_params.get("budget", "moderate")
        interests = search_params.get("interests", "")
        pace = context.get_entity_value("pace", "moderate")
        
        if "relax" in str(pace).lower():
            activities_per_day = 2
        elif "active" in str(pace).lower():
            activities_per_day = 4
        else:
            activities_per_day = 3
        
        steps = []
        
        steps.append(PlanStep(
            step_id="overview",
            description=f"Trip Overview: {num_days} days in {destination}",
            action_type="info",
            parameters={
                "destination": destination,
                "duration": num_days,
                "budget": budget,
            },
            can_execute_real=True,
            requires_simulation=False,
        ))
        
        used_attractions = set()
        
        for day in range(1, num_days + 1):
            day_attractions = []
            
            for attraction in attractions:
                if attraction["name"] not in used_attractions:
                    day_attractions.append(attraction)
                    used_attractions.add(attraction["name"])
                    if len(day_attractions) >= activities_per_day:
                        break
            
            if day_attractions:
                step_id = f"day_{day}"
                
                steps.append(PlanStep(
                    step_id=step_id,
                    description=f"Day {day}: {', '.join([a['name'] for a in day_attractions[:2]])}{'...' if len(day_attractions) > 2 else ''}",
                    action_type="itinerary_day",
                    parameters={
                        "day": day,
                        "attractions": day_attractions,
                        "accommodation": accommodations[0] if accommodations else None,
                    },
                    can_execute_real=True,
                    requires_simulation=False,
                ))
        
        if accommodations:
            steps.append(PlanStep(
                step_id="accommodation",
                description=f"Recommended stay: {accommodations[0]['name']}",
                action_type="accommodation",
                parameters={
                    "accommodation": accommodations[0],
                    "alternatives": accommodations[1:] if len(accommodations) > 1 else [],
                },
                can_execute_real=False,
                requires_simulation=True,
            ))
        
        steps.append(PlanStep(
            step_id="logistics",
            description="Travel logistics and tips",
            action_type="logistics",
            parameters={
                "logistics": logistics,
            },
            can_execute_real=True,
            requires_simulation=False,
        ))
        
        steps.append(PlanStep(
            step_id="generate_itinerary",
            description="Generate complete itinerary document",
            action_type="generate_document",
            parameters={
                "format": "detailed_itinerary",
            },
            can_execute_real=True,
            requires_simulation=False,
        ))
        
        return Plan(
            task_type=TaskType.TRAVEL_PLANNER,
            steps=steps,
            summary=f"{num_days}-day {destination} itinerary",
            requires_review=True,
            estimated_total_duration=60,
            confidence=0.85,
        )
