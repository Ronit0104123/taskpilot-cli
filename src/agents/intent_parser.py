"""Intent Parser Agent."""

import re
from typing import Any, Dict, List, Tuple

from src.core.base_agent import BaseAgent, AgentResult
from src.core.types import (
    TaskContext, TaskState, TaskType, ParsedIntent, Entity
)


class IntentParserAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("intent_parser", config)
        
        self.task_patterns = {
            TaskType.MEDICINE_FINDER: [
                r'\b(find|get|need|buy|want|where|locate|looking)\b.*\b(medicine|medication|drug|tablets?|pills?|vitamin|supplement|pharmacy|medical)\b',
                r'\b(pharmacy|chemist|drugstore)\b.*\b(near|close|nearby|around)\b',
                r'\b(paracetamol|ibuprofen|aspirin|crocin|dolo|combiflam|vitamin|multivitamin|b12|calcium|iron|zinc|omega|folic)\b',
                r'\b(fever|cold|cough|headache|pain|allergy)\b.*\b(tablets?|medicine|pills?|syrup)\b',
                r'\b(tablets?|medicine|pills?)\b.*\b(for|fever|cold|cough|headache|pain)\b',
            ],
            TaskType.TRAVEL_PLANNER: [
                r'\b(plan|create|make|build|design)\b.*\b(trip|travel|itinerary|vacation|holiday|tour)\b',
                r'\b(itinerary|trip)\b.*\b(for|to)\b',
                r'\b(visit|travel|go|going|want\s+to\s+visit|want\s+to\s+go)\b.*\b(bali|paris|tokyo|london|dubai|goa|kerala|maldives|thailand|vietnam|japan|italy|france|spain)\b',
                r'\b(bali|paris|tokyo|london|dubai|goa|kerala|maldives)\b.*\b(trip|itinerary|days?|week)\b',
            ],
        }
        
        # Entity extraction patterns by task type
        self.entity_patterns = {
            TaskType.MEDICINE_FINDER: {
                "medicine": [
                    r'\b(paracetamol|ibuprofen|aspirin|crocin|dolo|combiflam|acetaminophen|vitamin|multivitamin|b12|calcium|iron|zinc|omega|folic\s*acid|antacid|antibiotic)\b',
                    r'(?:find|get|need|buy|want)\s+(?:a\s+)?([\w]+(?:\s+[\w]+)?)\s+(?:near|for|tablet|medicine|supplement)',
                    r'(?:find|get|need|buy|want)\s+(?:a\s+)?([\w]+(?:\s+[\w]+)?)$',
                ],
                "quantity": [
                    r'(\d+)\s*(?:tablets?|pills?|strips?|bottles?)',
                    r'(?:need|want|get)\s+(\d+)',
                ],
                "urgency": [
                    r'\b(urgent|emergency|immediately|asap|now|quickly)\b',
                ],
                "location": [
                    r'\bnear\s+(\w+(?:\s+\w+)*)',
                    r'\bin\s+(\w+(?:\s+\w+)*)',
                    r'\baround\s+(\w+(?:\s+\w+)*)',
                ],
            },
            TaskType.TRAVEL_PLANNER: {
                "destination": [
                    r'\b(bali|paris|tokyo|london|dubai|goa|kerala|maldives|thailand|vietnam|japan|italy|france|spain)\b',
                    r'\bto\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                    r'\bfor\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                ],
                "duration": [
                    r'(\d+)\s*(?:days?|nights?|weeks?)',
                    r'(weekend|week|month)',
                ],
                "dates": [
                    r'\bin\s+(january|february|march|april|may|june|july|august|september|october|november|december)',
                    r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                ],
                "budget": [
                    r'\b(budget|cheap|luxury|mid-range|moderate)\b',
                    r'\$(\d+)',
                    r'(?:₹|rs\.?|inr)\s*(\d+)',
                ],
                "interests": [
                    r'\b(beach|adventure|culture|food|nature|history|shopping|nightlife|relaxation)\b',
                ],
            },
        }
        
        # Required entities by task type
        self.required_entities = {
            TaskType.MEDICINE_FINDER: ["medicine", "location"],
            TaskType.TRAVEL_PLANNER: ["destination", "duration"],
        }
        
        # Optional entities by task type
        self.optional_entities = {
            TaskType.MEDICINE_FINDER: ["quantity", "urgency", "brand_preference"],
            TaskType.TRAVEL_PLANNER: ["dates", "budget", "interests", "pace"],
        }
    
    def can_handle(self, context: TaskContext) -> bool:
        return context.state in [TaskState.INTAKE, TaskState.PARSING]
    
    async def process(self, context: TaskContext) -> AgentResult:
        user_input = context.user_input.lower()
        
        # Classify task type
        task_type, classification_confidence = self._classify_task(user_input)
        
        if task_type == TaskType.UNKNOWN:
            return AgentResult.failure_result(
                "Could not understand the task type. Please try rephrasing.",
                next_state=TaskState.FAILED
            )
        
        # Extract entities
        entities = self._extract_entities(user_input, task_type)
        
        # Handle implicit location
        if task_type == TaskType.MEDICINE_FINDER and "location" not in entities:
            if "near me" in user_input or "nearby" in user_input:
                entities["location"] = Entity(
                    name="location",
                    value="current_location",
                    confidence=0.9,
                    source="implicit"
                )
        
        # Determine missing required fields
        missing_required = self._get_missing_required(task_type, entities)
        missing_optional = self._get_missing_optional(task_type, entities)
        
        # Calculate overall confidence
        confidence = self._calculate_confidence(
            classification_confidence, entities, task_type
        )
        
        parsed_intent = ParsedIntent(
            task_type=task_type,
            entities=entities,
            confidence=confidence,
            missing_required=missing_required,
            missing_optional=missing_optional,
            raw_input=context.user_input
        )
        
        return AgentResult.success_result(
            data={"parsed_intent": parsed_intent},
            message=f"Identified task: {task_type.value}",
            next_state=TaskState.CLARIFYING if missing_required else TaskState.RETRIEVING
        )
    
    def _classify_task(self, text: str) -> Tuple[TaskType, float]:
        scores = {}
        
        for task_type, patterns in self.task_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 1
            scores[task_type] = score
        
        if not scores or max(scores.values()) == 0:
            return TaskType.UNKNOWN, 0.0
        
        best_type = max(scores, key=scores.get)
        confidence = min(1.0, scores[best_type] / len(self.task_patterns[best_type]))
        
        return best_type, confidence
    
    def _extract_entities(self, text: str, 
                          task_type: TaskType) -> Dict[str, Entity]:
        entities = {}
        patterns = self.entity_patterns.get(task_type, {})
        
        for entity_name, entity_patterns in patterns.items():
            for pattern in entity_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    value = match.group(1) if match.groups() else match.group(0)
                    entities[entity_name] = Entity(
                        name=entity_name,
                        value=value.strip(),
                        confidence=0.9,
                        source="extracted"
                    )
                    break  # Use first match
        
        return entities
    
    def _get_missing_required(self, task_type: TaskType,
                               entities: Dict[str, Entity]) -> List[str]:
        required = self.required_entities.get(task_type, [])
        return [r for r in required if r not in entities]
    
    def _get_missing_optional(self, task_type: TaskType,
                               entities: Dict[str, Entity]) -> List[str]:
        optional = self.optional_entities.get(task_type, [])
        return [o for o in optional if o not in entities]
    
    def _calculate_confidence(self, classification_confidence: float,
                               entities: Dict[str, Entity],
                               task_type: TaskType) -> float:
        confidence = classification_confidence * 0.5
        
        required = self.required_entities.get(task_type, [])
        if required:
            entity_coverage = len([e for e in required if e in entities]) / len(required)
            confidence += entity_coverage * 0.5
        else:
            confidence += 0.5
        
        # Adjust based on entity confidence
        if entities:
            avg_entity_confidence = sum(e.confidence for e in entities.values()) / len(entities)
            confidence *= avg_entity_confidence
        
        return min(1.0, confidence)
