"""Travel Planner Task Handler."""

from typing import Any, Dict, List

from src.core.types import TaskType


class TravelPlannerTask:
    task_type = TaskType.TRAVEL_PLANNER
    
    @staticmethod
    def get_description() -> str:
        return "Create personalized travel itineraries"
    
    @staticmethod
    def get_example_prompts() -> List[str]:
        return [
            "Create an itinerary for Bali",
            "Plan a 5-day trip to Paris",
            "I want to visit Tokyo for a week",
            "Help me plan a beach vacation",
        ]
    
    @staticmethod
    def get_required_entities() -> List[str]:
        return ["destination", "duration"]
    
    @staticmethod
    def get_optional_entities() -> List[str]:
        return ["dates", "budget", "interests", "pace", "travelers"]
    
    @staticmethod
    def format_result_summary(result: Dict[str, Any]) -> str:
        lines = []
        lines.append("\n" + "=" * 60)
        lines.append("  ✈️  TRAVEL PLANNER - COMPLETE")
        lines.append("=" * 60)
        
        details = result.get("details", {})
        gathered = details.get("gathered_data", {})
        
        destination = gathered.get("destination", "Destination")
        search_params = gathered.get("search_params", {})
        num_days = search_params.get("num_days", 5)
        
        lines.append(f"\n  Destination: {destination}")
        lines.append(f"  Duration: {num_days} days")
        
        accommodations = gathered.get("accommodations", [])
        if accommodations:
            hotel = accommodations[0]
            lines.append(f"\n  Recommended Stay:")
            lines.append(f"    🏨 {hotel.get('name', 'Hotel')}")
            lines.append(f"    📍 {hotel.get('area', 'Central')}")
            lines.append(f"    💰 {hotel.get('price', 'Check rates')}")
        
        lines.append("\n  Your complete itinerary has been generated above.")
        lines.append("  You can save it or make adjustments as needed.")
        
        lines.append("\n  💡 Tips:")
        lines.append("  • Book accommodations early for better rates")
        lines.append("  • Check visa requirements before traveling")
        lines.append("  • Get travel insurance for peace of mind")
        
        lines.append("\n" + "=" * 60)
        
        return "\n".join(lines)
