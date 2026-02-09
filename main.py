#!/usr/bin/env python3

import asyncio
import argparse
import logging
import sys

from src.core.orchestrator import Orchestrator
from src.agents import (
    IntentParserAgent,
    ClarificationAgent,
    RetrievalAgent,
    PlannerAgent,
    ExecutorAgent,
)
from src.ui.cli import CLI


# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_orchestrator(cli: CLI) -> Orchestrator:
    orchestrator = Orchestrator(ui_callback=cli.ui_callback)
    orchestrator.register_agent(IntentParserAgent())
    orchestrator.register_agent(ClarificationAgent())
    orchestrator.register_agent(RetrievalAgent())
    orchestrator.register_agent(PlannerAgent())
    orchestrator.register_agent(ExecutorAgent())
    
    return orchestrator


async def run_single_task(orchestrator: Orchestrator, cli: CLI, user_input: str):
    try:
        result = await orchestrator.run(user_input)
        cli.print_result(result)
    except Exception as e:
        cli.print_error(str(e))
        logger.exception("Task failed")


async def run_interactive(orchestrator: Orchestrator, cli: CLI):
    cli.print_header()
    cli.print_welcome()
    
    while True:
        user_input = cli.get_user_input()
        
        # Handle special commands
        if not user_input:
            continue
        
        lower_input = user_input.lower()
        
        if lower_input in ["quit", "exit", "q"]:
            print("\n  👋 Goodbye! Thanks for using TaskPilot.\n")
            break
        
        if lower_input == "help":
            cli.print_help()
            continue
        
        if lower_input == "clear":
            cli.clear_screen()
            cli.print_header()
            continue
        
        # Process as task
        await run_single_task(orchestrator, cli, user_input)


def parse_args():
    parser = argparse.ArgumentParser(
        description="TaskPilot - Agentic System for Real-World Task Completion"
    )
    
    parser.add_argument(
        "--task", "-t",
        choices=["medicine", "travel"],
        help="Task type to run directly"
    )
    
    parser.add_argument(
        "query",
        nargs="*",
        help="Task query (e.g., 'Find paracetamol near me')"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    return parser.parse_args()


def main():
    args = parse_args()
    
    # Configure logging level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize CLI
    cli = CLI(use_colors=not args.no_color)
    
    # Initialize orchestrator
    orchestrator = setup_orchestrator(cli)
    
    # Run in appropriate mode
    if args.query:
        # Direct task execution
        query = " ".join(args.query)
        asyncio.run(run_single_task(orchestrator, cli, query))
    else:
        # Interactive mode
        try:
            asyncio.run(run_interactive(orchestrator, cli))
        except KeyboardInterrupt:
            print("\n\n  👋 Goodbye!\n")
            sys.exit(0)


if __name__ == "__main__":
    main()
