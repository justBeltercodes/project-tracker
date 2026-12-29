from dateutil import parser as date_parser
from rich.console import Console
from rich.table import Table

console = Console()


def parse_date(value: str) -> str:
    """Validate and normalize a date string to YYYY-MM-DD. Returns '' if invalid."""
    if not value:
        return ""
    try:
        return date_parser.parse(value).strftime("%Y-%m-%d")
    except (ValueError, OverflowError):
        return ""


def print_users(users):
    table = Table(title="Users")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("# Projects")
    for u in users:
        table.add_row(u.name, u.email or "-", str(len(u.projects)))
    console.print(table)


def print_projects(projects, owner=""):
    table = Table(title=f"Projects for {owner}" if owner else "Projects")
    table.add_column("Title")
    table.add_column("Tasks")
    table.add_column("Completed")
    for p in projects:
        done = sum(1 for t in p.tasks if t.completed)
        table.add_row(p.title, f"{done}/{len(p.tasks)}", "✔" if p.completed else "✘")
    console.print(table)


def print_tasks(tasks):
    table = Table(title="Tasks")
    table.add_column("Title")
    table.add_column("Due")
    table.add_column("Done")
    table.add_column("Contributors")
    for t in tasks:
        table.add_row(
            t.title,
            t.due or "-",
            "✔" if t.completed else "✘",
            ", ".join(t.contributors) or "-",
        )
    console.print(table)
