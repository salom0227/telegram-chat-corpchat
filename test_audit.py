import uuid, time
from datetime import datetime
import json

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def log_audit(user_id, action, target=None):
    with open('db.json') as f:
        db = json.load(f)
    if 'audit_logs' not in db: db['audit_logs'] = []
    user = db['users'].get(user_id, {})
    db['audit_logs'].append({
        "id": str(uuid.uuid4())[:8],
        "user_id": user_id,
        "user_name": user.get('name', 'Noma\'lum'),
        "action": action,
        "target": target,
        "time": now(),
        "ts": int(time.time())
    })
    db['audit_logs'] = db['audit_logs'][-500:]
    with open('db.json', 'w') as f:
        json.dump(db, f)

log_audit("5", "Test")
print("Success")
