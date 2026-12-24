import argparse
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "tasks.json")


def get_current_time():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            tasks = json.load(file)

            if not isinstance(tasks, list):
                print("Error: Invalid task file format.")
                return []

            return tasks

    except (json.JSONDecodeError, OSError):
        print("Error: Could not read tasks.json.")
        return []


def save_tasks(tasks):
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=4)

    except OSError:
        print("Error: Could not save tasks.")


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task

    return None


def add_task(tasks, description):
    if not description.strip():
        print("Error: Task description cannot be empty.")
        return

    if tasks:
        new_id = max(task["id"] for task in tasks) + 1
    else:
        new_id = 1

    current_time = get_current_time()

    new_task = {
        "id": new_id,
        "description": description.strip(),
        "status": "todo",
        "createdAt": current_time,
        "updatedAt": current_time
    }

    tasks.append(new_task)
    save_tasks(tasks)
    print(f"Task added successfully (ID: {new_id})")


def update_task(tasks, task_id, description):
    task = find_task(tasks, task_id)

    if task is None:
        print(f"Error: Task with ID {task_id} not found.")
        return

    if not description.strip():
        print("Error: Description cannot be empty.")
        return

    task["description"] = description.strip()
    task["updatedAt"] = get_current_time()

    save_tasks(tasks)
    print(f"Task {task_id} updated successfully.")


def delete_task(tasks, task_id):
    task = find_task(tasks, task_id)

    if task is None:
        print(f"Error: Task with ID {task_id} not found.")
        return

    tasks.remove(task)
    save_tasks(tasks)
    print(f"Task {task_id} deleted successfully.")


def change_status(tasks, task_id, status):
    task = find_task(tasks, task_id)

    if task is None:
        print(f"Error: Task with ID {task_id} not found.")
        return

    task["status"] = status
    task["updatedAt"] = get_current_time()

    save_tasks(tasks)
    print(f"Task {task_id} marked as {status}.")


def list_tasks(tasks, status=None):
    if status:
        filtered_tasks = [
            task for task in tasks
            if task["status"] == status
        ]
    else:
        filtered_tasks = tasks

    if not filtered_tasks:
        print("No tasks found.")
        return

    print("\n" + "-" * 85)
    print(
        f"{'ID':<6}"
        f"{'Description':<30}"
        f"{'Status':<18}"
        f"{'Created At':<16}"
    )
    print("-" * 85)

    for task in filtered_tasks:
        created_date = task["createdAt"][:10]

        print(
            f"{task['id']:<6}"
            f"{task['description']:<30}"
            f"{task['status']:<18}"
            f"{created_date:<16}"
        )

    print("-" * 85)


def main():
    parser = argparse.ArgumentParser(
        description="A simple command-line Task Tracker"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=False
    )

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("description")

    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("id", type=int)
    update_parser.add_argument("description")

    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("id", type=int)

    progress_parser = subparsers.add_parser("mark-in-progress")
    progress_parser.add_argument("id", type=int)

    done_parser = subparsers.add_parser("mark-done")
    done_parser.add_argument("id", type=int)

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument(
        "status",
        nargs="?",
        choices=["todo", "done", "in-progress"]
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    tasks = load_tasks()

    if args.command == "add":
        add_task(tasks, args.description)

    elif args.command == "update":
        update_task(tasks, args.id, args.description)

    elif args.command == "delete":
        delete_task(tasks, args.id)

    elif args.command == "mark-in-progress":
        change_status(tasks, args.id, "in-progress")

    elif args.command == "mark-done":
        change_status(tasks, args.id, "done")

    elif args.command == "list":
        list_tasks(tasks, args.status)


if __name__ == "__main__":
    main()
