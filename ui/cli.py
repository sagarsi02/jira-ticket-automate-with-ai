import os
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from agent.agent import run

console = Console()

_TOOL_ROWS = [
    ("list_projects", "List all projects"),
    ("search_issues", "JQL search"),
    ("get_issue", "Full issue details"),
    ("create_issue", "Create issue"),
    ("update_issue", "Edit summary / description / priority"),
    ("get_transitions", "See available status transitions"),
    ("transition_issue", "Move to a new status"),
    ("get_comments", "Read all comments"),
    ("add_comment", "Post a comment"),
    ("log_work", "Log time (e.g. 2h, 30m)"),
    ("get_worklogs", "See all logged time"),
    ("get_activity", "Full change history"),
    ("assign_issue", "Reassign to someone"),
]


def _welcome():
    table = Table(show_header=True, header_style="bold cyan", expand=True)
    table.add_column("Tool", style="green", no_wrap=True)
    table.add_column("What it does")
    for name, desc in _TOOL_ROWS:
        table.add_row(name, desc)

    console.print(
        Panel(
            f"[bold magenta]Jira AI Assistant[/bold magenta]\n"
            f"[dim]{os.getenv('JIRA_INSTANCE_URL')}  ·  GPT-4o  ·  full session memory[/dim]",
            border_style="magenta",
        )
    )
    console.print(table)
    console.print()


def main():
    _welcome()
    while True:
        try:
            user_input = console.input("[bold yellow]You: [/bold yellow]").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "e", "q"):
                console.print("[bold red]Goodbye![/bold red]")
                break

            response = run(user_input)
            console.print(
                Panel(
                    response,
                    title="[bold green]Assistant[/bold green]",
                    border_style="green",
                )
            )

        except KeyboardInterrupt:
            console.print("\n[bold red]Goodbye![/bold red]")
            break
        except Exception as e:
            console.print(f"[bold red]Error: {e}[/bold red]")
