import json
import os

DB_FILE = "db.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"installations": {}}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

def track_usage(installation_id, user):
    data = load_db()
    inst_id = str(installation_id)
    
    if inst_id not in data["installations"]:
        data["installations"][inst_id] = {"users": {}}
    
    users = data["installations"][inst_id]["users"]
    if user not in users:
        users[user] = 0
        
    users[user] += 1
    save_db(data)