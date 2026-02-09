# TaskPilot: System Design

## Overview

TaskPilot is a multi-agent system that takes ambiguous user requests and drives them to completion. Unlike typical AI assistants that stop at suggestions, TaskPilot coordinates multiple agents to gather context, handle uncertainty, and execute (or realistically simulate) the final steps needed to complete real-world tasks.

## Design Principles

1. **Completion Over Suggestion** — The system doesn't just provide information, it drives tasks to a definitive end state. A task is only "done" when the user has actionable results.

2. **Progressive Disclosure** — Rather than asking all questions upfront, the system gathers information incrementally, asking follow-ups only when needed.

3. **Graceful Degradation** — When perfect information isn't available, the system works with partial data and clearly communicates uncertainty.

4. **Simulation as Completion** — For actions that can't be performed (like actual phone calls), the system generates realistic simulated outcomes to demonstrate task completion.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                             │
│         (Controls flow, manages state, handles interrupts)       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        SHARED CONTEXT                            │
│       (User input, entities, gathered data, plan, results)       │
└─────────────────────────────────────────────────────────────────┘
                              │
       ┌──────────┬───────────┼───────────┬───────────┐
       ▼          ▼           ▼           ▼           ▼
   ┌────────┐ ┌────────┐ ┌──────────┐ ┌────────┐ ┌──────────┐
   │ Intent │ │Clarify │ │ Retrieve │ │  Plan  │ │ Execute  │
   │ Parser │ │ Agent  │ │  Agent   │ │ Agent  │ │  Agent   │
   └────────┘ └────────┘ └──────────┘ └────────┘ └──────────┘
```

## Agent Descriptions

### Intent Parser
Transforms raw user input into structured task representation.

**Input:** Raw user message  
**Output:** Task type, extracted entities, confidence score, missing info flags

Example:
```
Input: "Find paracetamol near me"
Output: {
  task_type: "medicine_finder",
  entities: { medicine: "paracetamol", location: "current" },
  confidence: 0.95,
  missing: ["quantity", "brand_preference"]
}
```

### Clarification Agent
Generates contextually appropriate follow-up questions to fill information gaps.

Design principle: Ask minimum viable questions. Prefer smart defaults over exhaustive questioning.

**Medicine Finder questions:**
- "How many tablets do you need? (Default: 10)"
- "Any brand preference, or is generic fine?"
- "Is this urgent?"

**Travel Planner questions:**
- "When are you planning to visit?"
- "What's your budget level?"
- "Interests: Adventure / Culture / Relaxation / Food?"

### Retrieval Agent
Gathers external information needed to complete the task.

**For Medicine Finder:**
- Nearby pharmacies with addresses and phone numbers
- Medicine availability patterns
- Alternative medicine suggestions

**For Travel Planner:**
- Attractions and activities
- Accommodation options by budget
- Transportation logistics
- Local tips and customs

### Planner Agent
Creates actionable plans from gathered information.

**For Medicine Finder:**
- Rank pharmacies by likelihood of having the medicine
- Create call/visit sequence
- Plan fallback options

**For Travel Planner:**
- Organize activities into day-by-day structure
- Balance pace and variety
- Account for logistics (travel times, opening hours)

### Executor Agent
Executes plan steps or generates realistic simulations.

When real execution isn't possible, generates realistic outcomes:
- Simulated call transcripts
- Mock confirmation messages
- Realistic availability responses

All simulated content is clearly labeled as such.

## State Machine

```
INTAKE → PARSING → CLARIFYING → RETRIEVING → PLANNING → EXECUTING → COMPLETED
              ↓                      ↓
           FAILED               CANCELLED
```

Valid transitions:
- PARSING can go to CLARIFYING (need more info) or RETRIEVING (intent complete)
- CLARIFYING loops until all required info gathered, then goes to RETRIEVING
- RETRIEVING goes to PLANNING
- PLANNING goes to EXECUTING
- Any state can transition to FAILED or CANCELLED

## Task Flow: Medicine Finder

```
User: "Find paracetamol near me"
           │
           ▼
    ┌──────────────┐
    │ Parse Intent │ → medicine: paracetamol, location: current
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Clarify    │ → "How many tablets? Brand preference?"
    └──────────────┘
           │
    User: "20 tablets, any brand"
           │
           ▼
    ┌──────────────┐
    │  Retrieve    │ → Find nearby pharmacies
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │    Plan      │ → Rank pharmacies, create call sequence
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Execute    │ → Simulate calls, check availability
    │  (Simulate)  │
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Complete   │ → "MedPlus has it. Reserved under your name."
    └──────────────┘
```

**Handling Uncertainty:**
- No pharmacies found → Expand search radius
- Medicine unavailable → Suggest alternatives, try next pharmacy
- Location ambiguous → Ask for clarification
- Urgent need → Prioritize 24-hour pharmacies

## Task Flow: Travel Planner

```
User: "Create an itinerary for Bali"
           │
           ▼
    ┌──────────────┐
    │ Parse Intent │ → destination: Bali, dates: TBD
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Clarify    │ → "When? How many days? Budget? Interests?"
    └──────────────┘
           │
    User: "5 days, moderate budget, beaches and culture"
           │
           ▼
    ┌──────────────┐
    │  Retrieve    │ → Get attractions, hotels, logistics
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │    Plan      │ → Create day-by-day itinerary
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Execute    │ → Generate itinerary, simulate booking
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │   Complete   │ → Deliver formatted itinerary
    └──────────────┘
```

## Simulated Execution

Real-world task completion often requires actions we can't actually perform. Instead of stopping at "here are some options," we simulate these actions realistically.

**Simulation Principles:**
1. Realistic content reflecting real-world patterns
2. Clear labeling — all simulations explicitly marked
3. Useful outcomes — simulations produce actionable information
4. Variability — not every simulation succeeds

**Example: Simulated Pharmacy Call**
```
┌─────────────────────────────────────────────────────────────────┐
│ 📞 SIMULATED CALL TRANSCRIPT                                    │
├─────────────────────────────────────────────────────────────────┤
│ Calling: MedPlus Pharmacy, MG Road                              │
│                                                                 │
│ [Ring... Ring...]                                               │
│                                                                 │
│ Pharmacy: "MedPlus Pharmacy, how can I help you?"               │
│                                                                 │
│ System: "Hi, checking if you have paracetamol 500mg in stock?"  │
│                                                                 │
│ Pharmacy: "Yes, we have Crocin and generic. Crocin is ₹45,      │
│            generic is ₹25 per strip."                           │
│                                                                 │
│ System: "Generic is fine. Can you keep 2 strips aside?"         │
│                                                                 │
│ Pharmacy: "Sure, what name?"                                    │
│                                                                 │
│ ⚠️ THIS IS A SIMULATED CALL - NO ACTUAL CALL WAS PLACED        │
└─────────────────────────────────────────────────────────────────┘
```

## Adding New Tasks

New tasks can be added with minimal changes to the core system:

1. Add intent patterns in `intent_parser.py`
2. Add clarification templates in `clarification.py`
3. Add retrieval logic in `retrieval.py`
4. Add planning templates in `planner.py`
5. Add execution/simulation in `executor.py`
6. Create task handler in `src/tasks/`

The agents are designed to be task-agnostic. Task-specific logic lives in patterns and templates.

**Potential Future Tasks:**
- Book a plumber/electrician
- Grocery pickup
- Restaurant reservations
- Event ticket booking

## Trade-offs

| Decision | Trade-off |
|----------|-----------|
| Simulation over real calls | Shows completeness, but not authentic |
| Progressive questioning | Fewer questions upfront, but may need back-and-forth |
| Regex for intent parsing | Fast and predictable, but limited flexibility |
| Single orchestrator | Simple coordination, but potential bottleneck |

## Limitations

- All external actions are simulated
- Only two task types implemented
- Limited destination data for travel planner
- No persistent storage or user sessions
- No real API integrations

## What We'd Add at Scale

1. Async agent execution for parallel operations
2. Persistent context storage for long-running tasks
3. Real API integrations for bookings
4. User preference learning across sessions
5. LLM-based intent parsing for flexibility
