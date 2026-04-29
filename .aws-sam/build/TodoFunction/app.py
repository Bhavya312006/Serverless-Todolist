import json
import os
import boto3
import uuid
from datetime import datetime
from urllib.parse import parse_qs, unquote_plus

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")
REGION = os.environ.get("REGION", "ap-south-1")

dynamo = boto3.resource("dynamodb", region_name=REGION)
table = dynamo.Table(TABLE_NAME)

# --- HTML page response ---
def response_html(body, status=200):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "text/html",
            "Access-Control-Allow-Origin": "*"
        },
        "body": body
    }

def escape(s):
    if not s: return ""
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

# --- Lambda handler ---
def lambda_handler(event, context):
    path = event.get("rawPath", "/")
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    body = event.get("body", "")
    if event.get("isBase64Encoded"):
        import base64
        body = base64.b64decode(body).decode()

    # --- Serve frontend HTML ---
    if path == "/" and method == "GET":
        tasks = table.scan().get("Items", [])
        html_content = render_page(tasks)
        return response_html(html_content)

    # --- API endpoints ---
    if path == "/tasks":
        if method == "GET":
            tasks = table.scan().get("Items", [])
            return json_response(tasks)

        if method == "POST":
            data = json.loads(body)
            item = {"id": str(uuid.uuid4()), "title": data.get("title",""), "completed": False, "created_at": datetime.utcnow().isoformat()}
            table.put_item(Item=item)
            return json_response(item)

    if path.startswith("/tasks/"):
        task_id = path.split("/")[-1]
        if method == "DELETE":
            table.delete_item(Key={"id": task_id})
            return json_response({"deleted": task_id})

        if method == "POST":  # toggle
            item = table.get_item(Key={"id": task_id}).get("Item")
            if item:
                new_state = not item["completed"]
                table.update_item(Key={"id": task_id}, UpdateExpression="SET completed = :val",
                                  ExpressionAttributeValues={":val": new_state})
                item["completed"] = new_state
            return json_response(item)

    return response_html("<p>404 Not Found</p>", 404)

# --- Helper functions ---
def json_response(data, status=200):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps(data)
    }

def render_page(tasks):
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>🌈 Serverless To-Do List 🌟</title>
<style>
body {{ font-family:'Comic Sans MS',cursive; background:linear-gradient(135deg,#FFDEE9,#B5FFFC); margin:0; padding:0; }}
header {{ background:#ff6b81; color:white; text-align:center; padding:2rem; font-size:2rem; box-shadow:0 4px 6px rgba(0,0,0,0.2); }}
main {{ max-width:600px; margin:2rem auto; background:white; padding:2rem; border-radius:15px; box-shadow:0 8px 12px rgba(0,0,0,0.1); }}
input[type=text]{{ width:70%; padding:0.8rem; border-radius:8px; border:2px solid #ff6b81; font-size:1rem; }}
button{{ padding:0.8rem 1.5rem; background:#ffb347; border:none; border-radius:8px; font-size:1rem; cursor:pointer; margin-left:0.5rem; transition:0.3s; }}
button:hover{{ background:#ffcc70; transform:scale(1.05); }}
ul{{ list-style:none; padding:0; margin-top:2rem; }}
li{{ padding:1rem; margin-bottom:1rem; background:#ffe0f0; border-radius:10px; display:flex; justify-content:space-between; align-items:center; transition:0.3s; }}
li.completed{{ text-decoration:line-through; color:gray; }}
li:nth-child(even){{ background:#d0f0ff; }}
li:hover{{ transform:scale(1.02); }}
.toggle-btn{{ background:#6bff6b; border:none; border-radius:5px; padding:5px 10px; cursor:pointer; margin-right:5px; }}
.delete-btn{{ background:#ff6b6b; color:white; border:none; border-radius:5px; padding:5px 10px; cursor:pointer; }}
</style>
</head>
<body>
<header>🌟 My Serverless To-Do List 🌈</header>
<main>
<input type="text" id="taskInput" placeholder="Enter your task ✨">
<button onclick="addTask()">Add Task</button>
<ul id="taskList"></ul>
</main>
<script>
const apiUrl = window.location.origin;

async function fetchTasks(){{
    const res = await fetch(apiUrl + '/tasks');
    const data = await res.json();
    const list = document.getElementById('taskList');
    list.innerHTML = '';
    data.forEach(task => {{
        const li = document.createElement('li');
        li.className = task.completed ? 'completed' : '';
        li.textContent = task.title;
        
        const toggleBtn = document.createElement('button');
        toggleBtn.textContent = '✅ Toggle';
        toggleBtn.className = 'toggle-btn';
        toggleBtn.onclick = () => toggleTask(task.id);

        const deleteBtn = document.createElement('button');
        deleteBtn.textContent = '✖ Delete';
        deleteBtn.className = 'delete-btn';
        deleteBtn.onclick = () => deleteTask(task.id);

        li.appendChild(toggleBtn);
        li.appendChild(deleteBtn);
        list.appendChild(li);
    }});
}}

async function addTask(){{
    const input = document.getElementById('taskInput');
    if(input.value.trim()==='') return;
    await fetch(apiUrl+'/tasks', {{
        method:'POST',
        headers:{{'Content-Type':'application/json'}},
        body: JSON.stringify({{title: input.value}})
    }});
    input.value='';
    fetchTasks();
}}

async function toggleTask(id){{
    await fetch(apiUrl+'/tasks/'+id, {{method:'POST'}});
    fetchTasks();
}}

async function deleteTask(id){{
    await fetch(apiUrl+'/tasks/'+id, {{method:'DELETE'}});
    fetchTasks();
}}

fetchTasks();
</script>
</body>
</html>
"""
