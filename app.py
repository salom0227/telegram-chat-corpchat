from gevent import monkey
monkey.patch_all()
from flask import Flask, request, jsonify, session, send_from_directory
from flask_socketio import SocketIO, emit, join_room
import json, os, uuid, hashlib, time
from datetime import datetime

app = Flask(__name__, static_folder='static')
app.secret_key = 'demo-secret-key-2024'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='gevent')
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

ONLINE_USERS = set()
PUSH_SUBSCRIPTIONS = {} # { uid: [sub1, sub2] }

# VAPID Keys for Push Notifications
# In production, these should be static and kept in env variables
VAPID_PRIVATE_KEY = str(uuid.uuid4()).replace('-','')[:32] # Dummy for demo
VAPID_PUBLIC_KEY = "BI_demo_public_key_for_govapp_notifications_12345" # Dummy
VAPID_CLAIMS = {"sub": "mailto:admin@davlatinfo.uz"}

DB_FILE = 'db.json'

def load_db():
    if not os.path.exists(DB_FILE):
        db = {
            "users": {
                "1": {"id": "1", "login": "admin", "password": hashpw("admin123"),
                      "name": "Administrator", "role": "superadmin", "created": now(),
                      "avatar": None, "permissions": {}}
            },
            "messages": [],
            "files": [],
            "announcements": [],
            "groups": []
        }
        save_db(db)
    with open(DB_FILE) as f:
        db = json.load(f)
    if "announcements" not in db:
        db["announcements"] = []
    if "groups" not in db:
        db["groups"] = []
    for uid, u in db["users"].items():
        if "avatar" not in u:
            u["avatar"] = None
        if "permissions" not in u:
            u["permissions"] = {}
        if u.get("role") == "admin" and uid == "1":
            u["role"] = "superadmin"
    return db

def save_db(db):
    with open(DB_FILE, 'w') as f:
        json.dump(db, f, ensure_ascii=False)

def log_audit(user_id, action, target=None):
    db = load_db()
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
    # Keep last 500 logs
    db['audit_logs'] = db['audit_logs'][-500:]
    save_db(db)

def hashpw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def next_id(db):
    ids = [int(k) for k in db['users'].keys()]
    return str(max(ids) + 1) if ids else "1"

def get_me(db):
    uid = session.get('uid')
    if not uid:
        return None
    return db['users'].get(uid)

def is_superadmin(db):
    u = get_me(db)
    return u and u.get('role') == 'superadmin'

def is_admin_or_super(db):
    u = get_me(db)
    return u and u.get('role') in ('superadmin', 'admin')

def get_group(db, group_id):
    for g in db['groups']:
        if g['id'] == group_id:
            return g
    return None

def is_group_admin(group, uid):
    return uid in group.get('admins', [])

def is_group_member(group, uid):
    return uid in group.get('members', [])

# ── AUTH ──────────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    db = load_db()
    for uid, u in db['users'].items():
        if u['login'] == data['login'] and u['password'] == hashpw(data['password']):
            session['uid'] = uid
            log_audit(uid, "Tizimga kirdi")
            return jsonify({"ok": True, "user": {**u, "password": None}})
    return jsonify({"ok": False, "msg": "Login yoki parol noto'g'ri"})

@app.route('/api/logout', methods=['POST'])
def logout():
    uid = session.get('uid')
    if uid: log_audit(uid, "Tizimdan chiqdi")
    session.clear()
    return jsonify({"ok": True})

@app.route('/api/me')
def me():
    if 'uid' not in session:
        return jsonify({"ok": False})
    db = load_db()
    u = db['users'].get(session['uid'])
    if not u:
        return jsonify({"ok": False})
    return jsonify({"ok": True, "user": {**u, "password": None}})

# ── PROFILE AVATAR ────────────────────────────────────
@app.route('/api/avatar', methods=['POST'])
def upload_avatar():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    f = request.files.get('file')
    if not f:
        return jsonify({"ok": False})
    os.makedirs('uploads', exist_ok=True)
    ext = f.filename.rsplit('.', 1)[-1].lower() if '.' in f.filename else 'jpg'
    fid = 'avatar_' + session['uid'] + '_' + str(uuid.uuid4())[:6] + '.' + ext
    f.save(os.path.join('uploads', fid))
    db = load_db()
    db['users'][session['uid']]['avatar'] = fid
    save_db(db)
    return jsonify({"ok": True, "avatar": fid})

@app.route('/api/avatar/<uid>')
def get_avatar(uid):
    db = load_db()
    u = db['users'].get(uid)
    if u and u.get('avatar'):
        return send_from_directory('uploads', u['avatar'])
    return jsonify({"ok": False}), 404

# ── USERS ─────────────────────────────────────────────
@app.route('/api/users')
def get_users():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    users = [{**u, "password": None} for u in db['users'].values()]
    return jsonify({"ok": True, "users": users})

@app.route('/api/search_user')
def search_user():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    q = request.args.get('q', '').lower().strip()
    if not q:
        return jsonify({"ok": True, "users": []})
    db = load_db()
    results = []
    for uid, u in db['users'].items():
        if q in u['name'].lower() or q in u['login'].lower() or q in uid:
            results.append({**u, "password": None})
    return jsonify({"ok": True, "users": results[:20]})

@app.route('/api/users', methods=['POST'])
def create_user():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    if not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    data = request.json
    if any(u['login'] == data['login'] for u in db['users'].values()):
        return jsonify({"ok": False, "msg": "Bu login band"})
    role = data.get('role', 'user')
    if not is_superadmin(db):
        role = 'user'
    elif role not in ('superadmin', 'admin', 'user'):
        role = 'user'
    uid = next_id(db)
    db['users'][uid] = {
        "id": uid,
        "login": data['login'],
        "password": hashpw(data['password']),
        "name": data['name'],
        "role": role,
        "dept": data.get('dept', 'Umumiy'),
        "created": now(),
        "avatar": None,
        "permissions": data.get('permissions', {})
    }
    save_db(db)
    log_audit(session['uid'], f"Yangi foydalanuvchi yaratdi: {data['login']}")
    return jsonify({"ok": True, "user": {**db['users'][uid], "password": None}})

@app.route('/api/users/<uid>', methods=['DELETE'])
def delete_user(uid):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    target = db['users'].get(uid)
    if not target:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    if target['role'] in ('superadmin', 'admin') and not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    if not is_admin_or_super(db):
        return jsonify({"ok": False}), 403
    if uid == session['uid']:
        return jsonify({"ok": False, "msg": "O'zingizni o'chira olmaysiz"})
    u_login = db['users'][uid]['login']
    db['users'].pop(uid, None)
    save_db(db)
    log_audit(session['uid'], f"Foydalanuvchini o'chirdi: {u_login}")
    return jsonify({"ok": True})

@app.route('/api/users/<uid>/role', methods=['PUT'])
def set_role(uid):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    if not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Faqat superadmin rol belgilaydi"}), 403
    data = request.json
    role = data.get('role')
    if role not in ('superadmin', 'admin', 'user'):
        return jsonify({"ok": False, "msg": "Noto'g'ri rol"})
    if uid not in db['users']:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    db['users'][uid]['role'] = role
    db['users'][uid]['permissions'] = data.get('permissions', db['users'][uid].get('permissions', {}))
    save_db(db)
    return jsonify({"ok": True, "user": {**db['users'][uid], "password": None}})

@app.route('/api/profile/name', methods=['POST'])
def update_profile_name():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    uid = session['uid']
    name = request.json.get('name', '').strip()
    if not name:
        return jsonify({"ok": False, "msg": "Ism bo'sh bo'lmasligi kerak"})
    db['users'][uid]['name'] = name
    save_db(db)
    return jsonify({"ok": True})

# ── MESSAGES ─────────────────────────────────────────
@app.route("/api/messages/<other_id>")
def get_messages(other_id):
    if "uid" not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    my_id = session["uid"]
    read_updated = False
    for m in db["messages"]:
        if m["from"] == other_id and m["to"] == my_id and not m.get("read"):
            m["read"] = True
            read_updated = True
    if read_updated:
        save_db(db)
        socketio.emit('message_read', {'other_id': my_id}, room=other_id)
    msgs = [m for m in db["messages"]
            if (m["from"] == my_id and m["to"] == other_id) or
               (m["from"] == other_id and m["to"] == my_id)]
    return jsonify({"ok": True, "messages": msgs})

@app.route('/api/messages/<msg_id>', methods=['DELETE'])
def delete_message(msg_id):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    uid = session['uid']
    target = None
    for m in db['messages']:
        if m['id'] == msg_id:
            target = m
            break
    if not target:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    if target['from'] != uid and not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    db['messages'] = [m for m in db['messages'] if m['id'] != msg_id]
    save_db(db)
    log_audit(session['uid'], f"Xabarni o'chirdi (ID: {msg_id})")
    socketio.emit('message_deleted', {'id': msg_id}, room=target['from'])
    socketio.emit('message_deleted', {'id': msg_id}, room=target['to'])
    return jsonify({"ok": True})

@app.route('/api/messages/<msg_id>', methods=['PUT'])
def edit_message(msg_id):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    uid = session['uid']
    data = request.json
    for m in db['messages']:
        if m['id'] == msg_id:
            if m['from'] != uid:
                return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
            m['text'] = data.get('text', m['text'])
            m['edited'] = True
            save_db(db)
            socketio.emit('message_edited', m, room=m['from'])
            socketio.emit('message_edited', m, room=m['to'])
            return jsonify({"ok": True, "message": m})
    return jsonify({"ok": False, "msg": "Topilmadi"}), 404

@app.route('/api/conversations/<other_id>/clear', methods=['DELETE'])
def clear_history(other_id):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    my_id = session['uid']
    removed_ids = []
    new_msgs = []
    for m in db['messages']:
        if (m['from'] == my_id and m['to'] == other_id) or \
           (m['from'] == other_id and m['to'] == my_id):
            removed_ids.append(m['id'])
        else:
            new_msgs.append(m)
    db['messages'] = new_msgs
    save_db(db)
    return jsonify({"ok": True, "removed": len(removed_ids)})

@app.route('/api/conversations')
def get_conversations():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    my_id = session['uid']
    seen = {}
    for m in db['messages']:
        if m['from'] == my_id:
            other = m['to']
        elif m['to'] == my_id:
            other = m['from']
        else:
            continue
        seen[other] = m
    convs = []
    for other_id, last_msg in seen.items():
        other_user = db['users'].get(other_id)
        if other_user:
            convs.append({
                "user": {**other_user, "password": None},
                "last": last_msg
            })
    convs.sort(key=lambda x: x['last']['ts'], reverse=True)
    return jsonify({"ok": True, "conversations": convs})

# ── ANNOUNCEMENTS ─────────────────────────────────────
@app.route('/api/announcements')
def get_announcements():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    return jsonify({"ok": True, "announcements": db.get('announcements', [])})

@app.route('/api/announcements', methods=['POST'])
def post_announcement():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    if not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Faqat superadmin e'lon qiladi"}), 403
    data = request.json
    ann = {
        "id": str(uuid.uuid4())[:8],
        "text": data.get('text', ''),
        "from": session['uid'],
        "from_name": db['users'][session['uid']]['name'],
        "time": now(),
        "ts": int(time.time())
    }
    db['announcements'].insert(0, ann)
    if len(db['announcements']) > 50:
        db['announcements'] = db['announcements'][:50]
    save_db(db)
    socketio.emit('announcement', ann)
    return jsonify({"ok": True, "announcement": ann})

@app.route('/api/announcements/<ann_id>', methods=['DELETE'])
def delete_announcement(ann_id):
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    if not is_superadmin(db):
        return jsonify({"ok": False}), 403
    db['announcements'] = [a for a in db.get('announcements', []) if a['id'] != ann_id]
    save_db(db)
    return jsonify({"ok": True})

# ── FILE UPLOAD ───────────────────────────────────────
@app.route('/api/upload', methods=['POST'])
def upload():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    f = request.files.get('file')
    if not f:
        return jsonify({"ok": False})
    os.makedirs('uploads', exist_ok=True)
    safe = f.filename.replace('/', '_').replace('\\', '_')
    fid = str(uuid.uuid4())[:8] + '_' + safe
    f.save(os.path.join('uploads', fid))
    log_audit(session['uid'], f"Fayl yukladi: {f.filename}")
    return jsonify({"ok": True, "file_id": fid, "name": f.filename,
                    "size": os.path.getsize(os.path.join('uploads', fid))})

@app.route('/api/download/<fid>')
def download(fid):
    return send_from_directory('uploads', fid, as_attachment=True)

@app.route("/api/unread")
def get_unread():
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    uid = session['uid']
    db = load_db()
    counts = {}
    total = 0
    for m in db['messages']:
        if m['to'] == uid and not m.get('read'):
            counts[m['from']] = counts.get(m['from'], 0) + 1
            total += 1
    return jsonify({"ok": True, "counts": counts, "total": total})

@app.route("/api/audit")
def get_audit():
    if 'uid' not in session: return jsonify({"ok": False}), 401
    db = load_db()
    if not is_superadmin(db): return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    logs = db.get('audit_logs', [])
    # Add user names to logs
    for l in logs:
        u = db['users'].get(l['user_id'])
        if u: l['user_name'] = u['name']
    return jsonify({"ok": True, "logs": logs[::-1]})

@app.route("/api/depts")
def get_depts():
    db = load_db()
    depts = set()
    for u in db['users'].values():
        depts.add(u.get('dept', 'Umumiy'))
    return jsonify({"ok": True, "depts": list(depts)})

@app.route("/api/push/subscribe", methods=['POST'])
def subscribe():
    if 'uid' not in session: return jsonify({"ok": False}), 401
    uid = session['uid']
    sub = request.json
    if uid not in PUSH_SUBSCRIPTIONS: PUSH_SUBSCRIPTIONS[uid] = []
    # Avoid duplicates
    if sub not in PUSH_SUBSCRIPTIONS[uid]:
        PUSH_SUBSCRIPTIONS[uid].append(sub)
    return jsonify({"ok": True})

def send_push_to_user(uid, title, body):
    # This is a placeholder as pywebpush requires a real setup with valid keys
    # In a real environment, we would iterate through PUSH_SUBSCRIPTIONS[uid]
    # and use webpush() to send the notification.
    print(f"[PUSH] To User {uid}: {title} - {body}")

# ── PINNED ────────────────────────────────────────────
@app.route('/api/pin', methods=['POST'])
def pin_message():
    if 'uid' not in session: return jsonify({"ok":False}), 401
    db = load_db()
    data = request.json
    msg_id = data.get('msg_id')
    chat_id = data.get('chat_id')
    group_id = data.get('group_id')
    
    target_msg = None
    if group_id:
        group = get_group(db, group_id)
        if group:
            for m in group.get('messages', []):
                if m['id'] == msg_id: target_msg = m; break
            group['pinned_msg'] = target_msg
            save_db(db)
            socketio.emit('pinned_update', {"group_id": group_id, "msg": target_msg}, room='group_'+group_id)
    else:
        if 'pinned_direct' not in db: db['pinned_direct'] = {}
        for m in db['messages']:
            if m['id'] == msg_id: target_msg = m; break
        
        # Consistent key for both users in DM
        key = "_".join(sorted([session['uid'], chat_id]))
        db['pinned_direct'][key] = target_msg
        save_db(db)
        socketio.emit('pinned_update', {"chat_id": chat_id, "msg": target_msg}, room=chat_id)
        socketio.emit('pinned_update', {"chat_id": session['uid'], "msg": target_msg}, room=session['uid'])
    
    return jsonify({"ok": True})

@app.route('/api/pin/<target_id>')
def get_pinned(target_id):
    if 'uid' not in session: return jsonify({"ok":False}), 401
    db = load_db()
    
    # Try group first
    group = get_group(db, target_id)
    if group:
        return jsonify({"ok": True, "msg": group.get('pinned_msg')})
        
    # Try direct
    key = "_".join(sorted([session['uid'], target_id]))
    msg = db.get('pinned_direct', {}).get(key)
    return jsonify({"ok": True, "msg": msg})

@app.route('/api/pin', methods=['DELETE'])
def unpin_message():
    if 'uid' not in session: return jsonify({"ok":False}), 401
    data = request.json
    db = load_db()
    chat_id = data.get('chat_id')
    group_id = data.get('group_id')
    
    if group_id:
        group = get_group(db, group_id)
        if group:
            group['pinned_msg'] = None
            save_db(db)
            socketio.emit('pinned_update', {"group_id": group_id, "msg": None}, room='group_'+group_id)
    else:
        key = "_".join(sorted([session['uid'], chat_id]))
        if 'pinned_direct' in db and key in db['pinned_direct']:
            db['pinned_direct'][key] = None
            save_db(db)
            socketio.emit('pinned_update', {"chat_id": chat_id, "msg": None}, room=chat_id)
            socketio.emit('pinned_update', {"chat_id": session['uid'], "msg": None}, room=session['uid'])
            
    return jsonify({"ok": True})

# ── GROUPS ────────────────────────────────────────────

@app.route('/api/groups', methods=['GET'])
def get_groups():
    """Foydalanuvchi a'zo bo'lgan guruhlar ro'yxati"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    my_id = session['uid']
    my_groups = [g for g in db['groups'] if my_id in g.get('members', [])]
    return jsonify({"ok": True, "groups": my_groups})

@app.route('/api/groups', methods=['POST'])
def create_group():
    """Guruh yaratish — faqat admin va superadmin"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    if not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Faqat admin va superadmin guruh yarata oladi"}), 403
    data = request.json
    name = data.get('name', '').strip()
    if not name:
        return jsonify({"ok": False, "msg": "Guruh nomi kiritilmagan"})
    my_id = session['uid']
    members = list(set(data.get('members', []) + [my_id]))
    # Faqat mavjud foydalanuvchilarni qo'shish
    members = [m for m in members if m in db['users']]
    group = {
        "id": str(uuid.uuid4())[:8],
        "name": name,
        "type": data.get('type', 'public'),
        "description": data.get('description', ''),
        "avatar": None,
        "owner": my_id,
        "admins": [my_id],
        "members": members,
        "messages": [],
        "created": now(),
        "ts": int(time.time())
    }
    db['groups'].append(group)
    save_db(db)
    # Barcha a'zolarga xabar yuborish
    for mid in members:
        socketio.emit('group_created', group, room=mid)
    return jsonify({"ok": True, "group": group})

@app.route('/api/groups/<group_id>', methods=['GET'])
def get_group_info(group_id):
    """Guruh ma'lumotlari"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    if session['uid'] not in group.get('members', []):
        return jsonify({"ok": False, "msg": "Siz bu guruh a'zosi emassiz"}), 403
    # A'zolar ma'lumotini to'ldirish
    members_info = []
    for mid in group['members']:
        u = db['users'].get(mid)
        if u:
            members_info.append({**u, "password": None,
                                  "is_admin": mid in group.get('admins', []),
                                  "is_owner": mid == group.get('owner')})
    return jsonify({"ok": True, "group": {**group, "members_info": members_info}})

@app.route('/api/groups/<group_id>', methods=['PUT'])
def edit_group(group_id):
    """Guruh nomini/tavsifini o'zgartirish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if not is_group_admin(group, uid) and not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    data = request.json
    if 'name' in data and data['name'].strip():
        group['name'] = data['name'].strip()
    if 'description' in data:
        group['description'] = data['description']
    save_db(db)
    for mid in group['members']:
        socketio.emit('group_updated', group, room=mid)
    return jsonify({"ok": True, "group": group})

@app.route('/api/groups/<group_id>', methods=['DELETE'])
def delete_group(group_id):
    """Guruhni o'chirish — faqat guruh admini yoki superadmin"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if not is_group_admin(group, uid) and not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    members = group.get('members', [])
    db['groups'] = [g for g in db['groups'] if g['id'] != group_id]
    save_db(db)
    for mid in members:
        socketio.emit('group_deleted', {'id': group_id}, room=mid)
    return jsonify({"ok": True})

@app.route('/api/groups/<group_id>/members', methods=['POST'])
def add_member(group_id):
    """Guruhga a'zo qo'shish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if not is_group_admin(group, uid) and not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    data = request.json
    new_uid = data.get('user_id')
    if not new_uid or new_uid not in db['users']:
        return jsonify({"ok": False, "msg": "Foydalanuvchi topilmadi"}), 404
    if new_uid in group['members']:
        return jsonify({"ok": False, "msg": "Bu foydalanuvchi allaqachon a'zo"})
    group['members'].append(new_uid)
    save_db(db)
    new_user = {**db['users'][new_uid], "password": None}
    for mid in group['members']:
        socketio.emit('member_added', {"group_id": group_id, "user": new_user}, room=mid)
    socketio.emit('group_created', group, room=new_uid)
    return jsonify({"ok": True, "group": group})

@app.route('/api/groups/<group_id>/members/<target_uid>', methods=['DELETE'])
def remove_member(group_id, target_uid):
    """Guruhdan a'zo chiqarish yoki o'zi chiqishi"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    # O'zi chiqishi yoki guruh admini chiqarishi
    if target_uid != uid and not is_group_admin(group, uid) and not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    # Guruh egasini chiqarib bo'lmaydi
    if target_uid == group.get('owner') and uid != target_uid:
        return jsonify({"ok": False, "msg": "Guruh egasini chiqarib bo'lmaydi"}), 403
    if target_uid not in group['members']:
        return jsonify({"ok": False, "msg": "Bu foydalanuvchi a'zo emas"}), 404
    group['members'].remove(target_uid)
    if target_uid in group.get('admins', []):
        group['admins'].remove(target_uid)
    save_db(db)
    for mid in group['members']:
        socketio.emit('member_removed', {"group_id": group_id, "user_id": target_uid}, room=mid)
    socketio.emit('member_removed', {"group_id": group_id, "user_id": target_uid}, room=target_uid)
    return jsonify({"ok": True})

@app.route('/api/groups/<group_id>/admins', methods=['POST'])
def add_group_admin(group_id):
    """A'zoni guruh admini qilish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if not is_group_admin(group, uid) and not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    data = request.json
    target_uid = data.get('user_id')
    if not target_uid or target_uid not in group['members']:
        return jsonify({"ok": False, "msg": "Bu foydalanuvchi guruh a'zosi emas"}), 404
    if target_uid not in group.get('admins', []):
        group['admins'].append(target_uid)
    save_db(db)
    for mid in group['members']:
        socketio.emit('group_updated', group, room=mid)
    return jsonify({"ok": True, "group": group})

@app.route('/api/groups/<group_id>/admins/<target_uid>', methods=['DELETE'])
def remove_group_admin(group_id, target_uid):
    """Guruh adminligini olish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if not is_group_admin(group, uid) and not is_superadmin(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    if target_uid == group.get('owner'):
        return jsonify({"ok": False, "msg": "Guruh egasining adminligini olib bo'lmaydi"}), 403
    if target_uid in group.get('admins', []):
        group['admins'].remove(target_uid)
    save_db(db)
    for mid in group['members']:
        socketio.emit('group_updated', group, room=mid)
    return jsonify({"ok": True})

@app.route('/api/groups/<group_id>/messages', methods=['GET'])
def get_group_messages(group_id):
    """Guruh xabarlarini olish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    if session['uid'] not in group.get('members', []):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
        
    my_id = session['uid']
    updated = False
    for m in group.get('messages', []):
        if m.get('from') != my_id:
            if 'read_by' not in m:
                m['read_by'] = []
            if my_id not in m['read_by']:
                m['read_by'].append(my_id)
                updated = True
    if updated:
        save_db(db)
        
    return jsonify({"ok": True, "messages": group.get('messages', [])})

@app.route('/api/groups/<group_id>/messages/<msg_id>', methods=['DELETE'])
def delete_group_message(group_id, msg_id):
    """Guruh xabarini o'chirish"""
    if 'uid' not in session:
        return jsonify({"ok": False}), 401
    db = load_db()
    group = get_group(db, group_id)
    if not group:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    uid = session['uid']
    if uid not in group.get('members', []):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    target = None
    for m in group.get('messages', []):
        if m['id'] == msg_id:
            target = m
            break
    if not target:
        return jsonify({"ok": False, "msg": "Topilmadi"}), 404
    # O'z xabarini o'chirish yoki guruh admini har qanday xabarni o'chirishi
    if target['from'] != uid and not is_group_admin(group, uid) and not is_admin_or_super(db):
        return jsonify({"ok": False, "msg": "Ruxsat yo'q"}), 403
    group['messages'] = [m for m in group['messages'] if m['id'] != msg_id]
    save_db(db)
    for mid in group['members']:
        socketio.emit('group_message_deleted', {"group_id": group_id, "msg_id": msg_id}, room=mid)
    return jsonify({"ok": True})

# ── SOCKET ────────────────────────────────────────────
    uid = session.get('uid')
    if uid:
        join_room(uid)
        ONLINE_USERS.add(uid)
        emit('presence', {'users': list(ONLINE_USERS)}, broadcast=True)
        # Foydalanuvchining barcha guruhlariga qo'shilish
        db = load_db()
        for g in db['groups']:
            if uid in g.get('members', []):
                join_room('group_' + g['id'])

@socketio.on('disconnect')
def on_disconnect():
    uid = session.get('uid')
    if uid in ONLINE_USERS:
        ONLINE_USERS.remove(uid)
        emit('presence', {'users': list(ONLINE_USERS)}, broadcast=True)

@socketio.on('send_message')
def on_message(data):
    uid = session.get('uid')
    if not uid:
        return
    db = load_db()
    msg = {
        "id": str(uuid.uuid4())[:8],
        "from": uid,
        "to": data['to'],
        "text": data.get('text', ''),
        "file": data.get('file'),
        "forwarded_from": data.get('forwarded_from'),
        "reply_to": data.get('reply_to'),
        "time": now(),
        "ts": int(time.time()),
        "edited": False,
        "read": False
    }
    db['messages'].append(msg)
    save_db(db)
    from_user = {**db['users'][uid], "password": None}
    payload = {**msg, "from_user": from_user}
    
    # Push notification if recipient is offline
    if data['to'] not in ONLINE_USERS:
        send_push_to_user(data['to'], f"Yangi xabar: {from_user['name']}", data.get('text', 'Fayl yuborildi'))

    emit('new_message', payload, room=data['to'])
    emit('new_message', payload, room=uid)

@socketio.on('send_group_message')
def on_group_message(data):
    """Guruhga xabar yuborish"""
    uid = session.get('uid')
    if not uid:
        return
    db = load_db()
    group_id = data.get('group_id')
    group = get_group(db, group_id)
    if not group or uid not in group.get('members', []):
        return
    msg = {
        "id": str(uuid.uuid4())[:8],
        "from": uid,
        "group_id": group_id,
        "text": data.get('text', ''),
        "file": data.get('file'),
        "forwarded_from": data.get('forwarded_from'),
        "reply_to": data.get('reply_to'),
        "time": now(),
        "ts": int(time.time()),
        "edited": False,
        "read_by": []
    }
    group['messages'].append(msg)
    save_db(db)
    from_user = {**db['users'][uid], "password": None}
    payload = {**msg, "from_user": from_user}
    
    # Push to group members who are offline
    for mid in group['members']:
        if mid != uid and mid not in ONLINE_USERS:
            send_push_to_user(mid, f"{group['name']} guruhida yangi xabar", f"{from_user['name']}: {data.get('text', '📎 Fayl')}")
        emit('new_group_message', payload, room=mid)

@socketio.on('edit_group_message')
def on_edit_group_message(data):
    """Guruh xabarini tahrirlash"""
    uid = session.get('uid')
    if not uid:
        return
    db = load_db()
    group = get_group(db, data.get('group_id'))
    if not group or uid not in group.get('members', []):
        return
    for m in group.get('messages', []):
        if m['id'] == data.get('msg_id') and m['from'] == uid:
            m['text'] = data.get('text', m['text'])
            m['edited'] = True
            save_db(db)
            for mid in group['members']:
                emit('group_message_edited', m, room=mid)
            break

@socketio.on('typing')
def on_typing(data):
    uid = session.get('uid')
    if not uid: return
    db = load_db()
    name = db['users'][uid]['name']
    payload = {'uid': uid, 'name': name, 'group_id': data.get('group_id')}
    if data.get('group_id'):
        emit('typing', payload, room='group_' + data['group_id'], include_self=False)
    else:
        emit('typing', payload, room=data.get('to'), include_self=False)

# ── STATIC ────────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

if __name__ == '__main__':
    load_db()
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
