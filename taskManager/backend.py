from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize SQLite DB
def init_db():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS tasks (
                      id INTEGER PRIMARY KEY AUTOINCREMENT,
                      task TEXT NOT NULL,
                      priority TEXT DEFAULT 'medium',
                      status TEXT DEFAULT 'pending',
                      due_date TEXT,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                   )''')
    conn.commit()
    conn.close()

# API: Get all tasks
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks ORDER BY priority DESC, created_at ASC")
    tasks = cursor.fetchall()
    conn.close()
    
    # Convert to list of dictionaries for better frontend handling
    task_list = []
    for task in tasks:
        task_list.append({
            'id': task[0],
            'task': task[1],
            'priority': task[2],
            'status': task[3],
            'due_date': task[4],
            'created_at': task[5]
        })
    
    return jsonify({"tasks": task_list})

# API: Add a new task
@app.route('/api/tasks', methods=['POST'])
def add_task():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON data received"}), 400
        
        task = data.get('task')
        if not task:
            return jsonify({"error": "Task description is required"}), 400
            
        priority = data.get('priority', 'medium')
        status = data.get('status', 'pending')
        due_date = data.get('due_date', '')
        
        conn = sqlite3.connect('tasks.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (task, priority, status, due_date) VALUES (?, ?, ?, ?)", 
                      (task, priority, status, due_date))
        conn.commit()
        conn.close()
        
        print(f"Task added successfully: {task}")
        return jsonify({"success": True, "message": "Task added successfully"})
        
    except Exception as e:
        print(f"Error adding task: {str(e)}")
        return jsonify({"error": f"Failed to add task: {str(e)}"}), 500

# API: Update a task
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.json
    task = data.get('task')
    priority = data.get('priority')
    status = data.get('status')
    due_date = data.get('due_date')
    
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    
    # Build dynamic update query
    update_fields = []
    params = []
    if task is not None:
        update_fields.append("task = ?")
        params.append(task)
    if priority is not None:
        update_fields.append("priority = ?")
        params.append(priority)
    if status is not None:
        update_fields.append("status = ?")
        params.append(status)
    if due_date is not None:
        update_fields.append("due_date = ?")
        params.append(due_date)
    
    if update_fields:
        params.append(task_id)
        query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()
    
    conn.close()
    return jsonify({"success": True})

# API: Delete a task by ID
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)