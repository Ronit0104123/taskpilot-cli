# TaskPilot: Agentic System for Real-World Task Completion

A multi-agent system that takes vague user requests and drives them to completion through intelligent orchestration, context gathering, and simulated execution.

## Supported Tasks

1. **Medicine Finder** - Find medicine at nearby pharmacies with simulated calls and reservations
2. **Travel Planner** - Create day-by-day travel itineraries with hotel booking simulations

## Project Structure

```
├── main.py                  # Entry point
├── DESIGN.md                # System design document
├── docs/
│   └── architecture.md      # Technical architecture
├── src/
│   ├── core/
│   │   ├── orchestrator.py  # Main controller
│   │   ├── base_agent.py    # Agent base class
│   │   └── types.py         # Data models
│   ├── agents/
│   │   ├── intent_parser.py # Parse user intent
│   │   ├── clarification.py # Ask follow-up questions
│   │   ├── retrieval.py     # Gather data
│   │   ├── planner.py       # Create execution plan
│   │   └── executor.py      # Execute/simulate actions
│   ├── tasks/
│   │   ├── medicine_finder.py
│   │   └── travel_planner.py
│   └── ui/
│       └── cli.py           # Terminal interface
└── requirements.txt
```

## Quick Start

```bash
pip install -r requirements.txt

# Run interactively
python main.py

# Or with a query
python main.py "Find paracetamol near me"
python main.py "Plan a trip to Tokyo"
```

## Example Queries

**Medicine Finder:**
- "Find paracetamol near me"
- "I need vitamin b12"
- "Where can I get aspirin around MG Road"

**Travel Planner:**
- "Create an itinerary for Bali"
- "Plan a 5-day trip to Paris"
- "I want to visit Tokyo for a week"

## How It Works

1. **Intent Parser** - Understands what the user wants
2. **Clarification Agent** - Asks follow-up questions if needed
3. **Retrieval Agent** - Gathers relevant data (pharmacies, attractions, etc.)
4. **Planner Agent** - Creates a step-by-step plan
5. **Executor Agent** - Simulates actions (calls, bookings) with clear disclaimers

All external actions are simulated with realistic outputs, clearly marked as simulations.

## Documentation

- [DESIGN.md](./DESIGN.md) - System design and decisions
- [docs/architecture.md](./docs/architecture.md) - Technical implementation details
