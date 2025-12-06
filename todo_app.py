import os
import json
import sys
from datetime import datetime
import webbrowser

# Fix Windows terminal encoding
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

TASKS_FILE = "tasks.txt"
HTML_FILE = "todo_view.html"

def load_tasks():
    """Load tasks from file or return empty list"""
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                return [json.loads(line) for line in f.readlines()]
        except:
            return []
    return []

def save_tasks(tasks):
    """Save tasks to file"""
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        for task in tasks:
            f.write(json.dumps(task, ensure_ascii=False) + '\n')

def add_task(description):
    """Add new task"""
    tasks = load_tasks()
    new_task = {
        "id": len(tasks) + 1,
        "description": description,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Pending"
    }
    tasks.append(new_task)
    save_tasks(tasks)
    print(f"[+] Added task: '{description}'")

def list_tasks():
    """Display all tasks"""
    tasks = load_tasks()
    if not tasks:
        print("[ ] No tasks found!")
        return
    
    print("\n=== YOUR TASKS ===")
    print("-" * 60)
    for task in tasks:
        status_icon = "[X]" if task["status"] == "Done" else "[ ]"
        print(f"{status_icon} [{task['id']}] {task['description']} | {task['status']} | {task['created']}")
    print("-" * 60)

def update_task(task_id, new_status):
    """Update task status"""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = new_status
            save_tasks(tasks)
            print(f"[+] Updated task {task_id} to '{new_status}'")
            return
    print(f"[-] Task {task_id} not found!")

def delete_task(task_id):
    """Delete task"""
    tasks = load_tasks()
    tasks = [t for t in tasks if t["id"] != task_id]
    # Update IDs
    for i, task in enumerate(tasks, 1):
        task["id"] = i
    save_tasks(tasks)
    print(f"[-] Deleted task {task_id}")

def generate_html_view():
    """Generate and open HTML visualization"""
    tasks = load_tasks()
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Smart To-Do List</title>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #333; }}
        h1 {{ color: white; text-align: center; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }}
        .header {{ text-align:center; color:#ddd; font-size: 0.9em; margin-bottom: 30px; }}
        table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 4px 20px rgba(0,0,0,0.2); border-radius: 10px; overflow: hidden; }}
        th, td {{ padding: 15px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: linear-gradient(45deg, #4CAF50, #45a049); color: white; font-weight: bold; }}
        tr:hover {{ background: #f8f9fa; }}
        .pending {{ background: #fff3cd; }}
        .done {{ background: #d4edda; }}
        .status {{ font-weight: bold; padding: 8px 16px; border-radius: 25px; font-size: 0.9em; }}
        .pending .status {{ background: #ffc107; color: #856404; }}
        .done .status {{ background: #28a745; color: white; }}
        .timestamp {{ color: #666; font-size: 0.85em; }}
        @media (max-width: 768px) {{ table {{ font-size: 0.9em; }} th, td {{ padding: 10px; }} }}
    </style>
</head>
<body>
    <h1>📋 Smart To-Do List Manager</h1>
    <p class="header">Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    
    <table>
        <tr>
            <th>ID</th>
            <th>Task Description</th>
            <th>Status</th>
            <th>Created</th>
        </tr>
"""
    
    for task in tasks:
        status_class = "done" if task["status"] == "Done" else "pending"
        html_content += f"""
        <tr class="{status_class}">
            <td><strong>{task['id']}</strong></td>
            <td>{task['description']}</td>
            <td class="status">{task['status']}</td>
            <td class="timestamp">{task['created']}</td>
        </tr>
        """
    
    html_content += """
    </table>
</body>
</html>
    """
    
    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # Auto-open in browser (cross-platform)
    file_url = f"file:///{os.path.abspath(HTML_FILE).replace(os.sep, '/')}"
    webbrowser.open_new_tab(file_url)
    print(f"[+] HTML view opened: {HTML_FILE}")

def main():
    """Main CLI loop"""
    print("Smart To-Do List Manager")
    print("Commands: add/a, list/l, done/d <id>, delete/r <id>, view/v, quit/q")
    
    while True:
        try:
            # Better input handling
            user_input = input("> ").strip()
            if not user_input:  # Skip empty inputs
                continue
                
            command = user_input.split()[0].lower()  # Get first word only
            
            if command == "quit" or command == "q":
                print("Goodbye!")
                break
            elif command == "add" or command == "a":
                desc = input("Enter task: ").strip()
                if desc:
                    add_task(desc)
                else:
                    print("[-] Task description cannot be empty!")
            elif command == "list" or command == "l":
                list_tasks()
            elif command == "done" or command == "d":
                try:
                    parts = user_input.split()
                    if len(parts) > 1:
                        task_id = int(parts[1])
                        update_task(task_id, "Done")
                    else:
                        print("[-] Usage: done <task_id> (e.g., done 1)")
                except ValueError:
                    print("[-] Invalid task ID. Use: done 1")
                except:
                    print("[-] Usage: done <task_id>")
            elif command == "delete" or command == "del" or command == "remove" or command == "r":
                try:
                    parts = user_input.split()
                    if len(parts) > 1:
                        task_id = int(parts[1])
                        delete_task(task_id)
                    else:
                        print("[-] Usage: delete <task_id> (e.g., delete 1)")
                except ValueError:
                    print("[-] Invalid task ID. Use: delete 1")
                except:
                    print("[-] Usage: delete <task_id>")
            elif command == "view" or command == "v":
                generate_html_view()
            else:
                print("[-] Unknown command.")
                print("Try: add/a, list/l, done/d <id>, delete/r <id>, view/v, quit/q")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"[-] Error: {e}")

if __name__ == "__main__":
    main()