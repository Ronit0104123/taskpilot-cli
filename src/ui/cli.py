"""Command Line Interface for TaskPilot."""

import asyncio
import re
from typing import Any, Dict, List, Optional

from src.core.types import (
    TaskContext, TaskType, ClarificationQuestion, 
    ClarificationAnswer, Plan, TaskResult
)


class CLI:
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
    }
    
    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors
    
    def _color(self, text: str, color: str) -> str:
        if self.use_colors and color in self.COLORS:
            return f"{self.COLORS[color]}{text}{self.COLORS['reset']}"
        return text
    
    def print_header(self):
        header = """
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║   ████████╗ █████╗ ███████╗██╗  ██╗██████╗ ██╗██╗      ██████╗ ████████╗   ║
║   ╚══██╔══╝██╔══██╗██╔════╝██║ ██╔╝██╔══██╗██║██║     ██╔═══██╗╚══██╔══╝   ║
║      ██║   ███████║███████╗█████╔╝ ██████╔╝██║██║     ██║   ██║   ██║      ║
║      ██║   ██╔══██║╚════██║██╔═██╗ ██╔═══╝ ██║██║     ██║   ██║   ██║      ║
║      ██║   ██║  ██║███████║██║  ██╗██║     ██║███████╗╚██████╔╝   ██║      ║
║      ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝ ╚═════╝    ╚═╝      ║
║                                                                       ║
║              🚀 Agentic System for Real-World Tasks 🚀                ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
"""
        print(self._color(header, "cyan"))
    
    def print_welcome(self):
        print(self._color("\n  Welcome to TaskPilot!", "bold"))
        print("  I can help you complete real-world tasks.\n")
        
        print(self._color("  Available Tasks:", "yellow"))
        print("  ┌─────────────────────────────────────────────────────┐")
        print("  │ 💊 " + self._color("Medicine Finder", "green") + " - Find medicine at nearby pharmacies  │")
        print("  │    Example: \"Find paracetamol near me\"              │")
        print("  │                                                     │")
        print("  │ ✈️  " + self._color("Travel Planner", "green") + " - Create personalized itineraries   │")
        print("  │    Example: \"Create an itinerary for Bali\"          │")
        print("  └─────────────────────────────────────────────────────┘")
        
        print(self._color("\n  Type 'quit' or 'exit' to leave.", "dim"))
        print(self._color("  Type 'help' for more information.\n", "dim"))
    
    def print_help(self):
        print(self._color("\n  📖 HELP", "bold"))
        print("  " + "─" * 50)
        
        print(self._color("\n  Commands:", "yellow"))
        print("    help     - Show this help message")
        print("    quit     - Exit the application")
        print("    clear    - Clear the screen")
        
        print(self._color("\n  Medicine Finder Examples:", "yellow"))
        print("    • Find paracetamol near me")
        print("    • I need ibuprofen urgently")
        print("    • Where can I get aspirin around MG Road?")
        
        print(self._color("\n  Travel Planner Examples:", "yellow"))
        print("    • Create an itinerary for Bali")
        print("    • Plan a 5-day trip to Paris")
        print("    • I want to visit Tokyo for a week")
        
        print(self._color("\n  Tips:", "yellow"))
        print("    • Be specific about what you need")
        print("    • Answer follow-up questions to get better results")
        print("    • All calls and bookings are simulated\n")
    
    def get_user_input(self, prompt: str = "You") -> str:
        try:
            user_input = input(self._color(f"\n  {prompt}: ", "green")).strip()
            return user_input
        except (KeyboardInterrupt, EOFError):
            return "quit"
    
    def _is_valid_destination(self, value: str) -> bool:
        """Validate destination input - reject date-like patterns."""
        if not value:
            return False
        
        # Reject date patterns
        date_patterns = [
            r'\b\d{1,2}(st|nd|rd|th)?\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)',
            r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}',
            r'\b\d{1,2}[/-]\d{1,2}([/-]\d{2,4})?',
            r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}',
            r'^\d+$',  # Just numbers
        ]
        
        value_lower = value.lower()
        for pattern in date_patterns:
            if re.search(pattern, value_lower):
                return False
        
        # Must have at least one letter
        if not any(c.isalpha() for c in value):
            return False
        
        return True
    
    async def handle_clarification(self, questions: List[ClarificationQuestion],
                                    context: TaskContext) -> Optional[List[ClarificationAnswer]]:
        print(self._color("\n  📝 I need a bit more information:", "yellow"))
        
        answers = []
        
        for q in questions:
            print(f"\n  {q.question}")
            
            if q.question_type == "choice" and q.options:
                # Display options
                for i, opt in enumerate(q.options, 1):
                    default_marker = self._color(" (default)", "dim") if opt == q.default else ""
                    print(f"    [{i}] {opt}{default_marker}")
                
                # Get selection
                while True:
                    response = self.get_user_input("Enter choice (number or text)")
                    
                    if response.lower() in ["quit", "cancel"]:
                        return None
                    
                    # Handle empty response (use default)
                    if not response and q.default:
                        value = q.default
                        break
                    
                    # Try to parse as number
                    try:
                        idx = int(response) - 1
                        if 0 <= idx < len(q.options):
                            value = q.options[idx]
                            break
                    except ValueError:
                        pass
                    
                    # Use raw text if it's meaningful
                    if response:
                        value = response
                        break
                    
                    print(self._color("  Invalid choice. Please try again.", "red"))
            else:
                # Free text input with validation for destination
                default_hint = f" (default: {q.default})" if q.default else ""
                
                while True:
                    response = self.get_user_input(f"Your answer{default_hint}")
                    
                    if response.lower() in ["quit", "cancel"]:
                        return None
                    
                    value = response if response else q.default
                    
                    # Validate destination field
                    if q.field_name == "destination" and value:
                        if not self._is_valid_destination(value):
                            print(self._color("  Please enter a valid destination (city/country), not a date.", "red"))
                            continue
                    
                    break
            
            answers.append(ClarificationAnswer(
                field_name=q.field_name,
                value=value,
                raw_input=response if 'response' in dir() else str(value)
            ))
            
            print(self._color(f"  ✓ {q.field_name}: {value}", "dim"))
        
        return answers
    
    async def handle_progress(self, message: str, context: TaskContext):
        print(self._color(f"\n  ⏳ {message}", "cyan"))
    
    async def handle_review(self, plan: Plan, 
                            context: TaskContext) -> Optional[Dict[str, Any]]:
        print(self._color("\n  📋 Here's the plan I've created:", "yellow"))
        print(plan.to_display_string())
        
        print(self._color("\n  Would you like to:", "yellow"))
        print("    [1] " + self._color("Approve", "green") + " and proceed")
        print("    [2] " + self._color("Modify", "yellow") + " the plan")
        print("    [3] " + self._color("Cancel", "red") + " the task")
        
        response = self.get_user_input("Your choice")
        
        if response in ["1", "approve", "yes", "ok", ""]:
            return {"approved": True}
        elif response in ["3", "cancel", "quit"]:
            return None
        else:
            # Get refinement feedback
            print(self._color("\n  What changes would you like?", "yellow"))
            print("  (e.g., 'Day 3 is too packed' or 'Add a cooking class')")
            
            feedback = self.get_user_input("Your feedback")
            
            if feedback.lower() in ["quit", "cancel"]:
                return None
            
            return {
                "approved": False,
                "refinements": [feedback]
            }
    
    async def ui_callback(self, action: str, data: Any, 
                          context: TaskContext) -> Any:
        if action == "clarification":
            return await self.handle_clarification(data, context)
        elif action == "progress":
            return await self.handle_progress(data, context)
        elif action == "review":
            return await self.handle_review(data, context)
        else:
            return None
    
    def print_result(self, result: TaskResult):
        if result.success:
            print(self._color(f"\n  ✅ Task Completed Successfully!", "green"))
            
            details = result.details
            if details and "execution_results" in details:
                if result.task_type == TaskType.TRAVEL_PLANNER:
                    for exec_result in details["execution_results"]:
                        step_data = exec_result.get("data", {}).get("step", {})
                        action_type = step_data.get("action_type", "")
                        if action_type == "generate_document" or exec_result.get("simulated"):
                            if exec_result.get("output"):
                                print(exec_result["output"])
                else:
                    for exec_result in details["execution_results"]:
                        if exec_result.get("output"):
                            print(exec_result["output"])
            
            if result.task_type == TaskType.MEDICINE_FINDER:
                from src.tasks.medicine_finder import MedicineFinderTask
                print(MedicineFinderTask.format_result_summary(result.__dict__))
            elif result.task_type == TaskType.TRAVEL_PLANNER:
                from src.tasks.travel_planner import TravelPlannerTask
                print(TravelPlannerTask.format_result_summary(result.__dict__))
            
        else:
            print(self._color(f"\n  ❌ Task Failed", "red"))
            if result.error:
                print(f"  Error: {result.error}")
            if result.state.value == "cancelled":
                print("  Task was cancelled by user.")
        
        print(self._color(f"\n  Duration: {result.duration_seconds:.2f} seconds", "dim"))
    
    def print_error(self, error: str):
        print(self._color(f"\n  ❌ Error: {error}", "red"))
    
    def clear_screen(self):
        import os
        os.system('cls' if os.name == 'nt' else 'clear')
