"""Medicine Finder Task Handler."""

from typing import Any, Dict, List

from src.core.types import TaskType


class MedicineFinderTask:
    task_type = TaskType.MEDICINE_FINDER
    
    @staticmethod
    def get_description() -> str:
        return "Find medicine at nearby pharmacies"
    
    @staticmethod
    def get_example_prompts() -> List[str]:
        return [
            "Find paracetamol near me",
            "I need ibuprofen urgently",
            "Where can I get aspirin around MG Road?",
            "Find a pharmacy that has Crocin",
        ]
    
    @staticmethod
    def get_required_entities() -> List[str]:
        return ["medicine", "location"]
    
    @staticmethod
    def get_optional_entities() -> List[str]:
        return ["quantity", "urgency", "brand_preference"]
    
    @staticmethod
    def format_result_summary(result: Dict[str, Any]) -> str:
        lines = []
        lines.append("\n" + "=" * 60)
        lines.append("  💊 MEDICINE FINDER - SUMMARY")
        lines.append("=" * 60)
        
        details = result.get("details", {})
        gathered = details.get("gathered_data", {})
        
        medicine_info = gathered.get("medicine_info", {})
        if medicine_info:
            lines.append(f"\n  Medicine: {medicine_info.get('name', 'N/A').title()}")
            lines.append(f"  Common Brands: {', '.join(medicine_info.get('common_brands', []))}")
            lines.append(f"  Price Range: {medicine_info.get('typical_price_range', 'N/A')}")
        
        execution_results = details.get("execution_results", [])
        successful_pharmacy = None
        reservation_id = None
        
        for exec_result in execution_results:
            if exec_result.get("simulated") and exec_result.get("success"):
                data = exec_result.get("data", {})
                simulation = data.get("simulation")
                if simulation:
                    sim_data = simulation.data if hasattr(simulation, 'data') else simulation.get("data", {})
                    if sim_data.get("available"):
                        successful_pharmacy = sim_data.get("pharmacy")
        
        if successful_pharmacy:
            lines.append(f"\n  ✅ Available at: {successful_pharmacy}")
            lines.append("\n  Next Steps:")
            lines.append("  1. Visit the pharmacy within 2 hours")
            lines.append("  2. Show your ID at the counter")
            lines.append("  3. Collect your reserved medicine")
        else:
            lines.append("\n  ⚠️  No availability confirmed")
            lines.append("  Consider trying other pharmacies or online delivery")
        
        lines.append("\n" + "=" * 60)
        
        return "\n".join(lines)
