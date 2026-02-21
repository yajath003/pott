import json
import os
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "supersecretkey" 

class Task:
    def __init__(self, task_id, title, description, status="Pending"):
        self.task_id = task_id
        self.title = title
        self.description = description
        self.status = status

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "status": self.status
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["task_id"], data["title"], data["description"], data["status"])


class TaskManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self.tasks = []
        self.next_id = 1
        self.load_tasks()

    def load_tasks(self):
        if not os.path.exists(self.file_path):
            return
        try:
            with open(self.file_path, 'r') as f:
                data = json.load(f)
                self.tasks = [Task.from_dict(t) for t in data]
                if self.tasks:
                    self.next_id = max(t.task_id for t in self.tasks) + 1
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        except Exception as e:
            print(f"Error loading tasks: {e}")

    def save_tasks(self):
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w') as f:
                json.dump([t.to_dict() for t in self.tasks], f, indent=4)
        except Exception as e:
            print(f"Error saving tasks: {e}")

    def create_task(self, title, description):
        new_task = Task(self.next_id, title, description)
        self.tasks.append(new_task)
        self.next_id += 1
        self.save_tasks()
        return new_task

    def update_task(self, task_id, title, description, status):
        task = self.get_task(task_id)
        if task:
            task.title = title
            task.description = description
            task.status = status
            self.save_tasks()
            return True
        return False

    def delete_task(self, task_id):
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)
            self.save_tasks()
            return True
        return False

    def get_task(self, task_id):
        return next((t for t in self.tasks if t.task_id == task_id), None)

    def search_tasks(self, keyword):
        return [t for t in self.tasks if keyword.lower() in t.title.lower()]

    def sort_tasks(self, criterion):
        if criterion == "status":
            return sorted(self.tasks, key=lambda x: x.status, reverse=True)
        return self.tasks


db_path = os.path.join("D:\\Mr.Pott\\five\\TaskWebApp", "tasks.json")
manager = TaskManager(db_path)


@app.route('/')
def index():
    keyword = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', '').strip()
    
    if keyword:
        tasks = manager.search_tasks(keyword)
    elif sort_by == 'status':
        tasks = manager.sort_tasks('status')
    else:
        tasks = manager.tasks
        
    return render_template('index.html', tasks=tasks, keyword=keyword, sort_by=sort_by)

@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        title = request.form.get('title').strip()
        description = request.form.get('description').strip()
        
        if not title:
            flash("Title is required!", "error")
        else:
            manager.create_task(title, description)
            flash("Task created successfully!", "success")
            return redirect(url_for('index'))
            
    return render_template('create.html')

@app.route('/update/<int:task_id>', methods=['GET', 'POST'])
def update(task_id):
    task = manager.get_task(task_id)
    if not task:
        flash("Task not found!", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        title = request.form.get('title').strip()
        description = request.form.get('description').strip()
        status = request.form.get('status')
        
        if not title:
            flash("Title is required!", "error")
        else:
            manager.update_task(task_id, title, description, status)
            flash("Task updated successfully!", "success")
            return redirect(url_for('index'))

    return render_template('update.html', task=task)

@app.route('/delete/<int:task_id>')
def delete(task_id):
    if manager.delete_task(task_id):
        flash("Task deleted successfully!", "success")
    else:
        flash("Task not found!", "error")
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
