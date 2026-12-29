import argparse
import sys
from .storage import Storage
from .models import User, Project, Task
from .utils import parse_date, print_users, print_projects, print_tasks, console


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="Project Management CLI Tool",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", default="")

    sub.add_parser("list-users", help="List all users")

    p = sub.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)

    p = sub.add_parser("list-projects", help="List projects for a user")
    p.add_argument("--user", required=True)

    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--user", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--due", default="")

    p = sub.add_parser("complete-task", help="Mark a task complete")
    p.add_argument("--user", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)

    p = sub.add_parser("list-tasks", help="List tasks in a project")
    p.add_argument("--user", required=True)
    p.add_argument("--project", required=True)

    p = sub.add_parser("complete-project", help="Mark a project complete")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)

    p = sub.add_parser("search", help="Search projects by keyword")
    p.add_argument("--query", required=True)

    return parser


def handle(args, store: Storage) -> int:
    cmd = args.command

    if cmd == "add-user":
        if store.find_user(args.name):
            console.print(f"[red]User '{args.name}' already exists.[/red]")
            return 1
        store.users.append(User(args.name, args.email))
        store.save()
        console.print(f"[green]Added user '{args.name}'.[/green]")
        return 0

    if cmd == "list-users":
        print_users(store.users)
        return 0

    if cmd == "add-project":
        user = store.find_user(args.user)
        if not user:
            console.print(f"[red]User '{args.user}' not found.[/red]")
            return 1
        if user.get_project(args.title):
            console.print(f"[red]Project '{args.title}' already exists for {user.name}.[/red]")
            return 1
        user.add_project(Project(args.title, user.name))
        store.save()
        console.print(f"[green]Added project '{args.title}' to {user.name}.[/green]")
        return 0

    if cmd == "list-projects":
        user = store.find_user(args.user)
        if not user:
            console.print(f"[red]User '{args.user}' not found.[/red]")
            return 1
        print_projects(user.projects, user.name)
        return 0

    if cmd == "add-task":
        project = store.find_project(args.user, args.project)
        if not project:
            console.print(f"[red]Project '{args.project}' not found for '{args.user}'.[/red]")
            return 1
        due = parse_date(args.due)
        if args.due and not due:
            console.print("[yellow]Invalid due date, ignoring.[/yellow]")
        project.add_task(Task(args.title, due))
        store.save()
        console.print(f"[green]Added task '{args.title}' to '{args.project}'.[/green]")
        return 0

    if cmd == "complete-task":
        project = store.find_project(args.user, args.project)
        if not project:
            console.print("[red]Project not found.[/red]")
            return 1
        task = project.get_task(args.title)
        if not task:
            console.print("[red]Task not found.[/red]")
            return 1
        task.mark_complete()
        store.save()
        console.print(f"[green]Task '{args.title}' marked complete.[/green]")
        return 0

    if cmd == "list-tasks":
        project = store.find_project(args.user, args.project)
        if not project:
            console.print("[red]Project not found.[/red]")
            return 1
        print_tasks(project.tasks)
        return 0

    if cmd == "complete-project":
        user = store.find_user(args.user)
        if not user:
            console.print("[red]User not found.[/red]")
            return 1
        project = user.get_project(args.title)
        if not project:
            console.print("[red]Project not found.[/red]")
            return 1
        project.completed = True
        store.save()
        console.print(f"[green]Project '{args.title}' marked complete.[/green]")
        return 0

    if cmd == "search":
        query = args.query.lower()
        matches = [
            (u.name, p)
            for u in store.users
            for p in u.projects
            if query in p.title.lower()
        ]
        if not matches:
            console.print("[yellow]No projects matched.[/yellow]")
            return 0
        for uname, p in matches:
            console.print(f"[cyan]{uname}[/cyan] → {p.title}")
        return 0

    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Storage()
    return handle(args, store)


if __name__ == "__main__":
    sys.exit(main())
