"""Executor Agent."""

import random
from typing import Any, Dict, List

from src.core.base_agent import BaseAgent, AgentResult
from src.core.types import (
    TaskContext, TaskState, TaskType, ExecutionResult, Simulation
)


class ExecutorAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("executor", config)
    
    def can_handle(self, context: TaskContext) -> bool:
        return context.state == TaskState.EXECUTING
    
    async def process(self, context: TaskContext) -> AgentResult:
        if not context.plan:
            return AgentResult.failure_result(
                "No plan available for execution"
            )
        
        results = []
        
        for step in context.plan.steps:
            if step.requires_simulation:
                result = await self._simulate_step(step, context)
            else:
                result = await self._execute_step(step, context)
            
            results.append(result)
            context.execution_results.append(result)
            
            if not result.success and not step.continue_on_failure:
                break
        
        any_success = any(r.success for r in results)
        
        if any_success:
            return AgentResult.success_result(
                data={"results": results},
                message="Execution completed",
                next_state=TaskState.COMPLETED
            )
        else:
            return AgentResult.failure_result(
                "All execution steps failed",
                next_state=TaskState.FAILED
            )
    
    async def _execute_step(self, step, context: TaskContext) -> ExecutionResult:
        if step.action_type == "info":
            output = self._format_info_step(step, context)
        elif step.action_type == "itinerary_day":
            output = self._format_itinerary_day(step, context)
        elif step.action_type == "logistics":
            output = self._format_logistics(step, context)
        elif step.action_type == "generate_document":
            output = self._generate_itinerary_document(context)
        else:
            output = f"Executed: {step.description}"
        
        return ExecutionResult(
            step_id=step.step_id,
            success=True,
            simulated=False,
            output=output,
            data={"step": step.__dict__}
        )
    
    async def _simulate_step(self, step, context: TaskContext) -> ExecutionResult:
        if step.action_type == "phone_call":
            simulation = await self._simulate_phone_call(step, context)
        elif step.action_type == "reservation":
            simulation = await self._simulate_reservation(step, context)
        elif step.action_type == "directions":
            simulation = await self._simulate_directions(step, context)
        elif step.action_type == "accommodation":
            simulation = await self._simulate_booking(step, context)
        else:
            simulation = Simulation(
                action_type=step.action_type,
                content=f"Simulated: {step.description}",
                success=True,
                data=step.parameters
            )
        
        return ExecutionResult(
            step_id=step.step_id,
            success=simulation.success,
            simulated=True,
            output=simulation.to_display_string(),
            data={
                "simulation": simulation,
                "step": step.__dict__
            }
        )
    
    async def _simulate_phone_call(self, step, context: TaskContext) -> Simulation:
        pharmacy = step.parameters.get("pharmacy", {})
        medicine = step.parameters.get("medicine", "medicine")
        quantity = step.parameters.get("quantity", "1 strip")
        
        pharmacy_name = pharmacy.get("name", "Pharmacy")
        phone = pharmacy.get("phone", "+91 98765 43210")
        availability = pharmacy.get("availability", "in_stock")
        price = pharmacy.get("estimated_price", "₹50")
        
        if availability == "in_stock":
            success = True
            call_outcome = "available"
            brands_available = ["generic", "Crocin"] if "paracetamol" in medicine.lower() else ["branded", "generic"]
        elif availability == "low_stock":
            success = random.random() > 0.3
            call_outcome = "limited" if success else "out_of_stock"
            brands_available = ["generic"] if success else []
        else:
            success = random.random() > 0.7
            call_outcome = "out_of_stock"
            brands_available = []
        
        user_name = "Customer"
        
        if success:
            transcript = f"""
┌─────────────────────────────────────────────────────────────────┐
│ 📞 SIMULATED CALL TRANSCRIPT                                    │
├─────────────────────────────────────────────────────────────────┤
│ Calling: {pharmacy_name}                                        
│ Phone: {phone}
│ 
│ [Ring... Ring...]
│ 
│ Pharmacy: "{pharmacy_name}, how can I help you?"
│ 
│ System: "Hi, I'm calling to check if you have {medicine}
│          in stock? I need about {quantity}."
│ 
│ Pharmacy: "Yes, we have it available. We have 
│            {' and '.join(brands_available)} options.
│            The price is around {price} per strip."
│ 
│ System: "Great! Could you keep {quantity} aside? 
│          I'll pick it up within the hour."
│ 
│ Pharmacy: "Sure, what name should I put for the reservation?"
│ 
│ System: "Please put it under '{user_name}'."
│ 
│ Pharmacy: "Done! It'll be ready at the counter."
│ 
│ ⚠️  THIS IS A SIMULATED CALL - NO ACTUAL CALL WAS PLACED
└─────────────────────────────────────────────────────────────────┘
"""
        else:
            transcript = f"""
┌─────────────────────────────────────────────────────────────────┐
│ 📞 SIMULATED CALL TRANSCRIPT                                    │
├─────────────────────────────────────────────────────────────────┤
│ Calling: {pharmacy_name}                                        
│ Phone: {phone}
│ 
│ [Ring... Ring...]
│ 
│ Pharmacy: "{pharmacy_name}, how can I help you?"
│ 
│ System: "Hi, I'm calling to check if you have {medicine}
│          in stock?"
│ 
│ Pharmacy: "I'm sorry, we're currently out of stock on that.
│            We're expecting a delivery tomorrow. Would you 
│            like me to note your number for a callback?"
│ 
│ System: "No thank you, I'll try another pharmacy."
│ 
│ ⚠️  THIS IS A SIMULATED CALL - NO ACTUAL CALL WAS PLACED
└─────────────────────────────────────────────────────────────────┘
"""
        
        return Simulation(
            action_type="phone_call",
            content=transcript,
            success=success,
            data={
                "pharmacy": pharmacy_name,
                "outcome": call_outcome,
                "available": success,
                "brands": brands_available,
                "price": price if success else None,
            }
        )
    
    async def _simulate_reservation(self, step, context: TaskContext) -> Simulation:
        medicine = step.parameters.get("medicine", "medicine")
        quantity = step.parameters.get("quantity", "1 strip")
        
        successful_pharmacy = None
        for result in context.execution_results:
            if result.simulated and result.success:
                sim_data = result.data.get("simulation")
                if sim_data and sim_data.data.get("available"):
                    successful_pharmacy = sim_data.data.get("pharmacy")
                    break
        
        if successful_pharmacy:
            confirmation = f"""
┌─────────────────────────────────────────────────────────────────┐
│ ✅ RESERVATION CONFIRMED                                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 
│   Medicine: {medicine.title()}
│   Quantity: {quantity}
│   Pharmacy: {successful_pharmacy}
│   
│   Reservation ID: MED-{random.randint(10000, 99999)}
│   Valid until: 2 hours from now
│   
│   Please bring a valid ID when picking up.
│ 
│ ⚠️  THIS IS A SIMULATED RESERVATION - NO ACTUAL BOOKING MADE
└─────────────────────────────────────────────────────────────────┘
"""
            return Simulation(
                action_type="reservation",
                content=confirmation,
                success=True,
                data={
                    "pharmacy": successful_pharmacy,
                    "medicine": medicine,
                    "quantity": quantity,
                }
            )
        else:
            return Simulation(
                action_type="reservation",
                content="Could not complete reservation - no available pharmacy found.",
                success=False,
                data={}
            )
    
    async def _simulate_directions(self, step, context: TaskContext) -> Simulation:
        successful_pharmacy = None
        pharmacy_address = None
        
        for result in context.execution_results:
            if result.simulated and result.success:
                sim_data = result.data.get("simulation")
                if sim_data and sim_data.data.get("available"):
                    successful_pharmacy = sim_data.data.get("pharmacy")
                    pharmacies = context.gathered_data.get("pharmacies", [])
                    for p in pharmacies:
                        if p.get("name") == successful_pharmacy:
                            pharmacy_address = p.get("address")
                            break
                    break
        
        if successful_pharmacy and pharmacy_address:
            directions = f"""
┌─────────────────────────────────────────────────────────────────┐
│ 🗺️  DIRECTIONS                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 
│   Destination: {successful_pharmacy}
│   Address: {pharmacy_address}
│   
│   Estimated travel time: 10-15 minutes
│   
│   Quick directions:
│   1. Head towards the main road
│   2. Continue straight for 0.5 km
│   3. Turn right at the traffic signal
│   4. Destination will be on your left
│   
│   💡 Tip: Open in Google Maps for turn-by-turn navigation
│ 
│ ⚠️  SIMULATED DIRECTIONS - VERIFY ACTUAL ROUTE BEFORE TRAVELING
└─────────────────────────────────────────────────────────────────┘
"""
        else:
            directions = "Directions not available - no pharmacy selected."
        
        return Simulation(
            action_type="directions",
            content=directions,
            success=successful_pharmacy is not None,
            data={
                "pharmacy": successful_pharmacy,
                "address": pharmacy_address,
            }
        )
    
    async def _simulate_booking(self, step, context: TaskContext) -> Simulation:
        accommodation = step.parameters.get("accommodation", {})
        
        search_params = context.gathered_data.get("search_params", {})
        num_days = search_params.get("num_days", 5)
        
        hotel_name = accommodation.get("name", "Hotel")
        area = accommodation.get("area", "Central")
        price = accommodation.get("price", "$100/night")
        
        confirmation = f"""
┌─────────────────────────────────────────────────────────────────┐
│ 🏨 SIMULATED BOOKING CONFIRMATION                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 
│   Booking Reference: TRAVEL-{random.randint(10000, 99999)}
│   
│   Property: {hotel_name}
│   Location: {area}
│   
│   Check-in:  Day 1 (2:00 PM)
│   Check-out: Day {num_days} (11:00 AM)
│   Duration:  {num_days - 1} nights
│   
│   Room Type: Standard Room
│   Rate: {price}
│   
│   Status: CONFIRMED
│   
│ ⚠️  THIS IS A SIMULATED CONFIRMATION - NO ACTUAL BOOKING MADE
└─────────────────────────────────────────────────────────────────┘
"""
        
        return Simulation(
            action_type="booking",
            content=confirmation,
            success=True,
            data={
                "hotel": hotel_name,
                "area": area,
                "nights": num_days - 1,
            }
        )
    
    def _format_info_step(self, step, context: TaskContext) -> str:
        params = step.parameters
        destination = params.get("destination", "Destination")
        duration = params.get("duration", 5)
        budget = params.get("budget", "moderate")
        
        overview = context.gathered_data.get("overview", {})
        
        return f"""
╔═══════════════════════════════════════════════════════════════════╗
║  🌴 {destination.upper()} - {duration} DAY TRIP
╠═══════════════════════════════════════════════════════════════════╣
║
║  📍 Overview:
║     • Best Time: {overview.get('best_time', 'Year-round')}
║     • Currency: {overview.get('currency', 'Local currency')}
║     • Language: {overview.get('language', 'Local language')}
║     • Budget Level: {budget.title()}
║
╚═══════════════════════════════════════════════════════════════════╝
"""
    
    def _format_itinerary_day(self, step, context: TaskContext) -> str:
        params = step.parameters
        day = params.get("day", 1)
        attractions = params.get("attractions", [])
        
        lines = [f"\n📅 DAY {day}"]
        lines.append("─" * 50)
        
        for i, attr in enumerate(attractions):
            time_slots = ["🌅 Morning", "☀️ Afternoon", "🌙 Evening"]
            time_slot = time_slots[i % len(time_slots)]
            
            lines.append(f"  {time_slot}: {attr['name']}")
            lines.append(f"     📍 {attr.get('area', 'Local area')}")
            lines.append(f"     ⏱️  {attr.get('duration', '2 hours')} | 💰 {attr.get('cost', '$')}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_logistics(self, step, context: TaskContext) -> str:
        logistics = step.parameters.get("logistics", {})
        
        lines = ["\n🚗 TRAVEL LOGISTICS"]
        lines.append("─" * 50)
        
        if logistics.get("airport"):
            lines.append(f"  ✈️  Airport: {logistics['airport']}")
        
        if logistics.get("transport"):
            lines.append("\n  🚌 Getting Around:")
            for t in logistics["transport"]:
                lines.append(f"     • {t}")
        
        if logistics.get("tips"):
            lines.append("\n  💡 Tips:")
            for tip in logistics["tips"]:
                lines.append(f"     • {tip}")
        
        return "\n".join(lines)
    
    def _generate_itinerary_document(self, context: TaskContext) -> str:
        data = context.gathered_data
        destination = data.get("destination", "Destination")
        search_params = data.get("search_params", {})
        num_days = search_params.get("num_days", 5)
        
        sections = []
        
        for result in context.execution_results:
            if not result.simulated and result.output:
                sections.append(result.output)
        
        final_doc = f"""
{'═' * 70}
  ✈️  YOUR PERSONALIZED {destination.upper()} ITINERARY
  {num_days} Days of Adventure
{'═' * 70}

{''.join(sections)}

{'═' * 70}
  📝 NOTES
{'═' * 70}
  • This itinerary is flexible - feel free to adjust based on how you feel
  • Book popular attractions in advance when possible
  • Keep digital and physical copies of important documents
  • Download offline maps before your trip
  • Have emergency contacts saved

  ✨ Have an amazing trip! ✨
{'═' * 70}
"""
        
        return final_doc
