"""Clarification Agent."""

from typing import Any, Dict, List

from src.core.base_agent import BaseAgent, AgentResult
from src.core.types import (
    TaskContext, TaskState, TaskType, ClarificationQuestion
)


class ClarificationAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("clarification", config)
        
        # Question templates by task type and field
        self.question_templates = {
            TaskType.MEDICINE_FINDER: {
                "medicine": ClarificationQuestion(
                    field_name="medicine",
                    question="What medicine are you looking for?",
                    question_type="text",
                    required=True
                ),
                "location": ClarificationQuestion(
                    field_name="location",
                    question="Where should I search? (Enter area/locality or 'near me' for current location)",
                    question_type="text",
                    default="near me",
                    required=True
                ),
                "quantity": ClarificationQuestion(
                    field_name="quantity",
                    question="How many tablets/strips do you need?",
                    question_type="choice",
                    options=["10 tablets", "20 tablets", "1 strip (10-15)", "2 strips", "Other"],
                    default="1 strip (10-15)",
                    required=False
                ),
                "urgency": ClarificationQuestion(
                    field_name="urgency",
                    question="How urgent is this?",
                    question_type="choice",
                    options=["Normal - can wait", "Soon - within a few hours", "Urgent - need it now"],
                    default="Normal - can wait",
                    required=False
                ),
                "brand_preference": ClarificationQuestion(
                    field_name="brand_preference",
                    question="Do you have a brand preference?",
                    question_type="choice",
                    options=["Any brand/generic is fine", "Prefer branded", "Specific brand (please specify)"],
                    default="Any brand/generic is fine",
                    required=False
                ),
            },
            TaskType.TRAVEL_PLANNER: {
                "destination": ClarificationQuestion(
                    field_name="destination",
                    question="Where would you like to travel?",
                    question_type="text",
                    required=True
                ),
                "duration": ClarificationQuestion(
                    field_name="duration",
                    question="How many days is your trip?",
                    question_type="choice",
                    options=["2-3 days (weekend)", "4-5 days", "6-7 days (week)", "10-14 days", "More than 2 weeks"],
                    default="4-5 days",
                    required=True
                ),
                "dates": ClarificationQuestion(
                    field_name="dates",
                    question="When are you planning to travel? (month or specific dates)",
                    question_type="text",
                    default="Flexible",
                    required=False
                ),
                "budget": ClarificationQuestion(
                    field_name="budget",
                    question="What's your budget level?",
                    question_type="choice",
                    options=["Budget-friendly", "Moderate", "Comfortable", "Luxury"],
                    default="Moderate",
                    required=False
                ),
                "interests": ClarificationQuestion(
                    field_name="interests",
                    question="What are you most interested in? (select all that apply)",
                    question_type="choice",
                    options=["Beaches & Relaxation", "Culture & History", "Adventure & Activities", 
                             "Food & Culinary", "Nature & Wildlife", "Nightlife & Entertainment", "Shopping"],
                    default="Culture & History",
                    required=False
                ),
                "pace": ClarificationQuestion(
                    field_name="pace",
                    question="What pace do you prefer for your trip?",
                    question_type="choice",
                    options=["Relaxed - plenty of free time", "Moderate - balanced activities", "Active - pack in lots of activities"],
                    default="Moderate - balanced activities",
                    required=False
                ),
                "travelers": ClarificationQuestion(
                    field_name="travelers",
                    question="Who's traveling?",
                    question_type="choice",
                    options=["Solo", "Couple", "Family with kids", "Friends group", "Business"],
                    default="Couple",
                    required=False
                ),
            },
        }
        
        self.max_questions_per_round = 3
    
    def can_handle(self, context: TaskContext) -> bool:
        return context.state == TaskState.CLARIFYING
    
    async def process(self, context: TaskContext) -> AgentResult:
        if not context.parsed_intent:
            return AgentResult.failure_result(
                "No parsed intent available for clarification"
            )
        
        task_type = context.parsed_intent.task_type
        missing_required = context.parsed_intent.missing_required
        missing_optional = context.parsed_intent.missing_optional
        
        # Get question templates for this task type
        templates = self.question_templates.get(task_type, {})
        
        questions = []
        
        # First, add required questions
        for field in missing_required:
            if field in templates:
                questions.append(templates[field])
                if len(questions) >= self.max_questions_per_round:
                    break
        
        # Then, add optional questions if we have room
        if len(questions) < self.max_questions_per_round:
            for field in missing_optional[:2]:  # Max 2 optional questions
                if field in templates:
                    questions.append(templates[field])
                    if len(questions) >= self.max_questions_per_round:
                        break
        
        if not questions:
            return AgentResult.success_result(
                data={"questions": []},
                message="No clarification needed",
                next_state=TaskState.RETRIEVING
            )
        
        return AgentResult.success_result(
            data={"questions": questions},
            message=f"Generated {len(questions)} clarification questions",
            next_state=TaskState.CLARIFYING
        )
    
    def format_questions_for_display(self, questions: List[ClarificationQuestion]) -> str:
        lines = []
        for i, q in enumerate(questions, 1):
            lines.append(f"\n{i}. {q.question}")
            if q.question_type == "choice" and q.options:
                for j, opt in enumerate(q.options):
                    default_marker = " (default)" if opt == q.default else ""
                    lines.append(f"   [{j+1}] {opt}{default_marker}")
            elif q.default:
                lines.append(f"   (Default: {q.default})")
        return "\n".join(lines)
