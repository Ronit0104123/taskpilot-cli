"""Retrieval Agent."""

import random
from typing import Any, Dict, List

from src.core.base_agent import BaseAgent, AgentResult
from src.core.types import TaskContext, TaskType, TaskState


class RetrievalAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("retrieval", config)
        
        # Simulated pharmacy data for medicine finder
        self.pharmacy_data = [
            {
                "name": "MedPlus Pharmacy",
                "address": "123 MG Road, Near City Mall",
                "phone": "+91 98765 43210",
                "distance": "0.5 km",
                "rating": 4.5,
                "hours": "8 AM - 10 PM",
                "has_delivery": True,
            },
            {
                "name": "Apollo Pharmacy",
                "address": "456 Brigade Road, Opposite Metro Station",
                "phone": "+91 98765 43211",
                "distance": "1.2 km",
                "rating": 4.3,
                "hours": "24 Hours",
                "has_delivery": True,
            },
            {
                "name": "Wellness Forever",
                "address": "789 Residency Road, Ground Floor",
                "phone": "+91 98765 43212",
                "distance": "1.8 km",
                "rating": 4.0,
                "hours": "9 AM - 9 PM",
                "has_delivery": False,
            },
            {
                "name": "NetMeds Store",
                "address": "321 Commercial Street",
                "phone": "+91 98765 43213",
                "distance": "2.1 km",
                "rating": 4.2,
                "hours": "10 AM - 8 PM",
                "has_delivery": True,
            },
            {
                "name": "Practo Health Store",
                "address": "654 Indiranagar Main Road",
                "phone": "+91 98765 43214",
                "distance": "3.5 km",
                "rating": 4.6,
                "hours": "8 AM - 11 PM",
                "has_delivery": True,
            },
        ]
        
        # Simulated travel data for multiple destinations
        self.travel_data = {
            "bali": {
                "overview": {
                    "country": "Indonesia",
                    "best_time": "April to October (dry season)",
                    "currency": "Indonesian Rupiah (IDR)",
                    "language": "Indonesian, Balinese",
                    "timezone": "WITA (UTC+8)",
                    "visa": "Visa on arrival for most nationalities (30 days)",
                },
                "attractions": [
                    {"name": "Uluwatu Temple", "type": "Culture", "duration": "3 hours", "cost": "$", "area": "South Bali"},
                    {"name": "Tegallalang Rice Terraces", "type": "Nature", "duration": "2 hours", "cost": "$", "area": "Ubud"},
                    {"name": "Sacred Monkey Forest", "type": "Nature", "duration": "2 hours", "cost": "$", "area": "Ubud"},
                    {"name": "Tanah Lot Temple", "type": "Culture", "duration": "2 hours", "cost": "$", "area": "Tabanan"},
                    {"name": "Kuta Beach", "type": "Beach", "duration": "Half day", "cost": "Free", "area": "South Bali"},
                    {"name": "Seminyak Beach", "type": "Beach", "duration": "Half day", "cost": "Free", "area": "South Bali"},
                    {"name": "Nusa Penida Island", "type": "Adventure", "duration": "Full day", "cost": "$$", "area": "Day trip"},
                    {"name": "Mount Batur Sunrise Trek", "type": "Adventure", "duration": "6 hours", "cost": "$$", "area": "Kintamani"},
                    {"name": "Ubud Art Market", "type": "Shopping", "duration": "2 hours", "cost": "$", "area": "Ubud"},
                    {"name": "Tirta Empul Temple", "type": "Culture", "duration": "2 hours", "cost": "$", "area": "Ubud"},
                    {"name": "Bali Swing", "type": "Adventure", "duration": "2 hours", "cost": "$$", "area": "Ubud"},
                    {"name": "Waterbom Bali", "type": "Entertainment", "duration": "Full day", "cost": "$$$", "area": "Kuta"},
                    {"name": "Ubud Cooking Class", "type": "Food", "duration": "4 hours", "cost": "$$", "area": "Ubud"},
                    {"name": "Jimbaran Seafood Dinner", "type": "Food", "duration": "Evening", "cost": "$$", "area": "Jimbaran"},
                ],
                "accommodations": {
                    "budget": [
                        {"name": "Puri Garden Hotel", "area": "Ubud", "price": "$25-40/night", "rating": 4.2},
                        {"name": "Kuta Beach Hostel", "area": "Kuta", "price": "$15-25/night", "rating": 4.0},
                    ],
                    "moderate": [
                        {"name": "The Kayon Jungle Resort", "area": "Ubud", "price": "$80-120/night", "rating": 4.7},
                        {"name": "Seminyak Resort", "area": "Seminyak", "price": "$70-100/night", "rating": 4.5},
                    ],
                    "luxury": [
                        {"name": "Four Seasons Bali", "area": "Jimbaran", "price": "$400-600/night", "rating": 4.9},
                        {"name": "The Mulia Bali", "area": "Nusa Dua", "price": "$350-500/night", "rating": 4.8},
                    ],
                },
                "logistics": {
                    "airport": "Ngurah Rai International Airport (DPS)",
                    "transport": ["Scooter rental ($5-8/day)", "Car with driver ($40-60/day)", "Grab/Gojek (ride-hailing)"],
                    "tips": [
                        "Negotiate prices at markets",
                        "Carry cash for small shops",
                        "Respect temple dress codes",
                        "Traffic can be heavy - plan accordingly",
                    ],
                },
            },
            "paris": {
                "overview": {
                    "country": "France",
                    "best_time": "April to June, September to November",
                    "currency": "Euro (EUR)",
                    "language": "French",
                    "timezone": "CET (UTC+1)",
                    "visa": "Schengen visa required for most non-EU nationalities",
                },
                "attractions": [
                    {"name": "Eiffel Tower", "type": "Culture", "duration": "3 hours", "cost": "$$", "area": "7th Arr"},
                    {"name": "Louvre Museum", "type": "Culture", "duration": "4 hours", "cost": "$$", "area": "1st Arr"},
                    {"name": "Notre-Dame Cathedral", "type": "Culture", "duration": "2 hours", "cost": "Free", "area": "Île de la Cité"},
                    {"name": "Champs-Élysées", "type": "Shopping", "duration": "3 hours", "cost": "$", "area": "8th Arr"},
                    {"name": "Montmartre & Sacré-Cœur", "type": "Culture", "duration": "3 hours", "cost": "Free", "area": "18th Arr"},
                    {"name": "Musée d'Orsay", "type": "Culture", "duration": "3 hours", "cost": "$$", "area": "7th Arr"},
                    {"name": "Palace of Versailles", "type": "Culture", "duration": "Full day", "cost": "$$", "area": "Day trip"},
                    {"name": "Seine River Cruise", "type": "Entertainment", "duration": "2 hours", "cost": "$$", "area": "Central"},
                    {"name": "Le Marais District", "type": "Shopping", "duration": "3 hours", "cost": "$", "area": "3rd/4th Arr"},
                    {"name": "Luxembourg Gardens", "type": "Nature", "duration": "2 hours", "cost": "Free", "area": "6th Arr"},
                    {"name": "Arc de Triomphe", "type": "Culture", "duration": "1 hour", "cost": "$", "area": "8th Arr"},
                    {"name": "French Cooking Class", "type": "Food", "duration": "4 hours", "cost": "$$$", "area": "Various"},
                    {"name": "Wine Tasting Experience", "type": "Food", "duration": "2 hours", "cost": "$$", "area": "Various"},
                    {"name": "Disneyland Paris", "type": "Entertainment", "duration": "Full day", "cost": "$$$", "area": "Day trip"},
                ],
                "accommodations": {
                    "budget": [
                        {"name": "Generator Paris", "area": "10th Arr", "price": "$40-60/night", "rating": 4.0},
                        {"name": "St Christopher's Inn", "area": "Canal St-Martin", "price": "$35-55/night", "rating": 4.1},
                    ],
                    "moderate": [
                        {"name": "Hotel Le Marais", "area": "Le Marais", "price": "$120-180/night", "rating": 4.5},
                        {"name": "Citadines Saint-Germain", "area": "6th Arr", "price": "$140-200/night", "rating": 4.4},
                    ],
                    "luxury": [
                        {"name": "The Ritz Paris", "area": "Place Vendôme", "price": "$800-1500/night", "rating": 4.9},
                        {"name": "Four Seasons George V", "area": "8th Arr", "price": "$700-1200/night", "rating": 4.9},
                    ],
                },
                "logistics": {
                    "airport": "Charles de Gaulle Airport (CDG), Orly Airport (ORY)",
                    "transport": ["Metro (€1.90/ride)", "Bus system", "RER trains", "Uber/Bolt"],
                    "tips": [
                        "Learn basic French phrases",
                        "Museums often closed on Tuesdays",
                        "Book popular attractions in advance",
                        "Tipping is not mandatory but appreciated",
                    ],
                },
            },
            "tokyo": {
                "overview": {
                    "country": "Japan",
                    "best_time": "March to May (spring), September to November (fall)",
                    "currency": "Japanese Yen (JPY)",
                    "language": "Japanese",
                    "timezone": "JST (UTC+9)",
                    "visa": "Visa-free for many nationalities (90 days)",
                },
                "attractions": [
                    {"name": "Senso-ji Temple", "type": "Culture", "duration": "2 hours", "cost": "Free", "area": "Asakusa"},
                    {"name": "Shibuya Crossing", "type": "Culture", "duration": "1 hour", "cost": "Free", "area": "Shibuya"},
                    {"name": "Meiji Shrine", "type": "Culture", "duration": "2 hours", "cost": "Free", "area": "Harajuku"},
                    {"name": "Tokyo Skytree", "type": "Entertainment", "duration": "2 hours", "cost": "$$", "area": "Sumida"},
                    {"name": "Tsukiji Outer Market", "type": "Food", "duration": "3 hours", "cost": "$", "area": "Tsukiji"},
                    {"name": "Akihabara Electric Town", "type": "Shopping", "duration": "4 hours", "cost": "$", "area": "Akihabara"},
                    {"name": "Harajuku & Takeshita Street", "type": "Shopping", "duration": "3 hours", "cost": "$", "area": "Harajuku"},
                    {"name": "Imperial Palace Gardens", "type": "Nature", "duration": "2 hours", "cost": "Free", "area": "Chiyoda"},
                    {"name": "teamLab Borderless", "type": "Entertainment", "duration": "3 hours", "cost": "$$", "area": "Odaiba"},
                    {"name": "Shinjuku Gyoen Garden", "type": "Nature", "duration": "2 hours", "cost": "$", "area": "Shinjuku"},
                    {"name": "Mt. Fuji Day Trip", "type": "Adventure", "duration": "Full day", "cost": "$$", "area": "Day trip"},
                    {"name": "Ramen Street", "type": "Food", "duration": "2 hours", "cost": "$", "area": "Tokyo Station"},
                    {"name": "Robot Restaurant", "type": "Entertainment", "duration": "2 hours", "cost": "$$$", "area": "Shinjuku"},
                    {"name": "Sumo Wrestling Match", "type": "Culture", "duration": "4 hours", "cost": "$$", "area": "Ryogoku"},
                ],
                "accommodations": {
                    "budget": [
                        {"name": "Khaosan Tokyo Kabuki", "area": "Asakusa", "price": "$30-50/night", "rating": 4.2},
                        {"name": "Nine Hours Shinjuku", "area": "Shinjuku", "price": "$40-60/night", "rating": 4.0},
                    ],
                    "moderate": [
                        {"name": "Shibuya Excel Hotel", "area": "Shibuya", "price": "$100-150/night", "rating": 4.4},
                        {"name": "Mitsui Garden Ginza", "area": "Ginza", "price": "$120-180/night", "rating": 4.5},
                    ],
                    "luxury": [
                        {"name": "Park Hyatt Tokyo", "area": "Shinjuku", "price": "$500-800/night", "rating": 4.8},
                        {"name": "Aman Tokyo", "area": "Otemachi", "price": "$700-1000/night", "rating": 4.9},
                    ],
                },
                "logistics": {
                    "airport": "Narita International Airport (NRT), Haneda Airport (HND)",
                    "transport": ["JR Pass (recommended)", "Suica/Pasmo IC cards", "Metro system", "Taxis (expensive)"],
                    "tips": [
                        "Get a Suica or Pasmo card for easy transport",
                        "Bow when greeting",
                        "No tipping in Japan",
                        "Most places are cash-preferred",
                    ],
                },
            },
        }
        
        # Valid destinations list for validation
        self.valid_destinations = [
            "bali", "paris", "tokyo", "london", "dubai", "goa", "kerala", 
            "maldives", "thailand", "vietnam", "japan", "italy", "france", 
            "spain", "singapore", "new york", "los angeles", "sydney", 
            "rome", "barcelona", "amsterdam", "berlin", "prague"
        ]
    
    def can_handle(self, context: TaskContext) -> bool:
        return context.state == TaskState.RETRIEVING
    
    async def process(self, context: TaskContext) -> AgentResult:
        if not context.parsed_intent:
            return AgentResult.failure_result(
                "No parsed intent available for retrieval"
            )
        
        task_type = context.parsed_intent.task_type
        
        if task_type == TaskType.MEDICINE_FINDER:
            data = await self._retrieve_pharmacy_data(context)
        elif task_type == TaskType.TRAVEL_PLANNER:
            data = await self._retrieve_travel_data(context)
        else:
            return AgentResult.failure_result(
                f"No retrieval strategy for task type: {task_type}"
            )
        
        return AgentResult.success_result(
            data={"data": data},
            message="Information gathered successfully",
            next_state=TaskState.PLANNING
        )
    
    async def _retrieve_pharmacy_data(self, context: TaskContext) -> Dict[str, Any]:
        medicine = context.get_entity_value("medicine", "medicine")
        location = context.get_entity_value("location", "current_location")
        urgency = context.get_entity_value("urgency", "normal")
        
        pharmacies = self.pharmacy_data.copy()
        
        if urgency and "urgent" in str(urgency).lower():
            pharmacies = sorted(
                pharmacies,
                key=lambda p: (p["hours"] != "24 Hours", float(p["distance"].replace(" km", "")))
            )
        else:
            pharmacies = sorted(
                pharmacies,
                key=lambda p: float(p["distance"].replace(" km", ""))
            )
        
        # Add simulated availability
        for pharmacy in pharmacies:
            availability = random.choices(
                ["in_stock", "low_stock", "out_of_stock"],
                weights=[0.7, 0.2, 0.1]
            )[0]
            pharmacy["availability"] = availability
            pharmacy["estimated_price"] = f"₹{random.randint(20, 80)}"
        
        return {
            "pharmacies": pharmacies[:5],  # Top 5 pharmacies
            "medicine_info": {
                "name": medicine,
                "common_brands": self._get_common_brands(medicine),
                "typical_price_range": "₹20 - ₹80",
            },
            "search_params": {
                "location": location,
                "urgency": urgency,
            },
        }
    
    async def _retrieve_travel_data(self, context: TaskContext) -> Dict[str, Any]:
        destination = context.get_entity_value("destination", "").lower()
        duration = context.get_entity_value("duration", "5 days")
        budget = context.get_entity_value("budget", "moderate")
        interests = context.get_entity_value("interests", "culture")
        
        if destination in self.travel_data:
            dest_data = self.travel_data[destination]
        else:
            dest_data = self.travel_data["bali"].copy()
            dest_data["overview"] = {
                **dest_data["overview"],
                "note": f"Using sample data for {destination.title()}"
            }
        
        all_attractions = dest_data["attractions"]
        
        if interests:
            interest_list = [i.strip().lower() for i in str(interests).split(",")]
            type_mapping = {
                "beach": ["Beach"],
                "culture": ["Culture"],
                "adventure": ["Adventure"],
                "food": ["Food"],
                "nature": ["Nature"],
                "shopping": ["Shopping"],
                "nightlife": ["Entertainment"],
                "relaxation": ["Beach", "Nature"],
            }
            
            preferred_types = set()
            for interest in interest_list:
                for key, types in type_mapping.items():
                    if key in interest:
                        preferred_types.update(types)
            
            if preferred_types:
                matching = [a for a in all_attractions if a["type"] in preferred_types]
                others = [a for a in all_attractions if a["type"] not in preferred_types]
                all_attractions = matching + others
        
        budget_key = "moderate"
        if budget:
            budget_lower = str(budget).lower()
            if "budget" in budget_lower or "cheap" in budget_lower:
                budget_key = "budget"
            elif "luxury" in budget_lower or "comfort" in budget_lower:
                budget_key = "luxury"
        
        accommodations = dest_data["accommodations"].get(budget_key, 
                                                          dest_data["accommodations"]["moderate"])
        
        num_days = self._parse_duration(duration)
        
        return {
            "destination": destination.title() if destination else "Bali",
            "overview": dest_data["overview"],
            "attractions": all_attractions,
            "accommodations": accommodations,
            "logistics": dest_data["logistics"],
            "search_params": {
                "duration": duration,
                "num_days": num_days,
                "budget": budget,
                "interests": interests,
            },
        }
    
    def _get_common_brands(self, medicine: str) -> List[str]:
        medicine_brands = {
            "paracetamol": ["Crocin", "Dolo", "Calpol", "Tylenol", "Generic"],
            "ibuprofen": ["Brufen", "Advil", "Combiflam", "Generic"],
            "aspirin": ["Disprin", "Ecosprin", "Bayer Aspirin", "Generic"],
        }
        
        medicine_lower = medicine.lower()
        for med, brands in medicine_brands.items():
            if med in medicine_lower:
                return brands
        
        return ["Branded", "Generic"]
    
    def _parse_duration(self, duration: str) -> int:
        import re
        
        duration_str = str(duration).lower()
        
        match = re.search(r'(\d+)', duration_str)
        if match:
            return int(match.group(1))
        
        if "week" in duration_str:
            return 7
        if "weekend" in duration_str:
            return 3
        
        return 5
