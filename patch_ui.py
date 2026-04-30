import re

with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

new_css = """
:root {
  --bg: #0b0f19;
  --bg2: rgba(15, 23, 42, 0.4);
  --bg3: rgba(30, 41, 59, 0.6);
  --border: rgba(255,255,255,0.08);
  --border2: rgba(255,255,255,0.15);
  --text: #f8fafc;
  --text2: #cbd5e1;
  --text3: #94a3b8;
  --accent: #3b82f6;
  --accent2: #8b5cf6;
  --accent-glow: rgba(59, 130, 246, 0.2);
  --green: #10b981;
  --red: #ef4444;
  --amber: #f59e0b;
  --purple: #a855f7;
  --radius: 20px;
  --radius-lg: 30px;
  --radius-sm: 12px;
  --shadow: 0 20px 50px rgba(0,0,0,0.5);
  --glass: rgba(15, 23, 42, 0.6);
  --glass-border: 1px solid rgba(255, 255, 255, 0.1);
}
[data-theme="light"] {
  --bg: #f1f5f9;
  --bg2: rgba(255, 255, 255, 0.6);
  --bg3: rgba(255, 255, 255, 0.9);
  --border: rgba(0,0,0,0.08);
  --border2: rgba(0,0,0,0.15);
  --text: #0f172a;
  --text2: #334155;
  --text3: #64748b;
  --accent: #2563eb;
  --accent2: #6d28d9;
  --accent-glow: rgba(37, 99, 235, 0.15);
  --glass: rgba(255, 255, 255, 0.7);
  --glass-border: 1px solid rgba(255, 255, 255, 0.5);
  --shadow: 0 20px 50px rgba(0,0,0,0.05);
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Inter', sans-serif; background: var(--bg); color: var(--text); height: 100vh; overflow: hidden; transition: background 0.5s ease; }

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--text3); }

/* AURORA BACKGROUND */
.aurora-bg { position: absolute; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; background: var(--bg); }
.aurora-1, .aurora-2, .aurora-3 { position: absolute; filter: blur(80px); opacity: 0.6; animation: float 20s infinite alternate ease-in-out; }
.aurora-1 { width: 600px; height: 600px; background: radial-gradient(circle, var(--accent) 0%, transparent 70%); top: -100px; left: -100px; animation-delay: 0s; }
.aurora-2 { width: 500px; height: 500px; background: radial-gradient(circle, var(--purple) 0%, transparent 70%); bottom: -50px; right: -50px; animation-delay: -5s; }
.aurora-3 { width: 400px; height: 400px; background: radial-gradient(circle, var(--green) 0%, transparent 70%); top: 50%; left: 50%; transform: translate(-50%, -50%); animation-delay: -10s; opacity: 0.3; }
@keyframes float { 0% { transform: translate(0, 0) scale(1); } 50% { transform: translate(50px, 30px) scale(1.1); } 100% { transform: translate(-30px, 50px) scale(0.9); } }

/* LOGIN SCREEN */
#login-screen { display: flex; align-items: center; justify-content: center; min-height: 100vh; position: relative; }
.login-box { background: var(--glass); backdrop-filter: blur(25px); -webkit-backdrop-filter: blur(25px); border: var(--glass-border); border-radius: var(--radius-lg); padding: 50px 45px; width: 420px; position: relative; z-index: 1; box-shadow: var(--shadow); transform: translateY(20px); opacity: 0; animation: slideUpFade 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
@keyframes slideUpFade { to { transform: translateY(0); opacity: 1; } }

.login-top-actions { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; }
.lang-selector { display: flex; gap: 6px; background: var(--bg3); padding: 4px; border-radius: 20px; border: 1px solid var(--border); }
.lang-btn { padding: 4px 12px; border-radius: 16px; border: none; background: transparent; color: var(--text2); font-size: 11px; font-weight: 700; cursor: pointer; transition: 0.3s; }
.lang-btn.active { background: var(--accent); color: #fff; box-shadow: 0 4px 12px var(--accent-glow); }
.theme-toggle-sm { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--border); background: var(--bg3); color: var(--text); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: 0.3s; }
.theme-toggle-sm:hover { transform: rotate(45deg); background: var(--border2); }

.login-logo { text-align: center; margin-bottom: 35px; }
.login-logo .logo-mark { width: 60px; height: 60px; border-radius: 18px; background: linear-gradient(135deg, var(--accent), var(--accent2)); display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 800; color: #fff; margin: 0 auto 16px; box-shadow: 0 10px 30px var(--accent-glow); position: relative; overflow: hidden; }
.login-logo .logo-mark::after { content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%; background: linear-gradient(transparent, rgba(255,255,255,0.3), transparent); transform: rotate(45deg); animation: shine 3s infinite; }
@keyframes shine { 0% { left: -100%; top: -100%; } 100% { left: 100%; top: 100%; } }
.login-logo h1 { font-size: 24px; font-weight: 800; letter-spacing: -0.5px; margin-bottom: 4px; background: linear-gradient(to right, var(--text), var(--text2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.login-logo p { font-size: 13px; color: var(--text3); }

.form-group { margin-bottom: 18px; position: relative; }
.form-group label { display: block; font-size: 10px; color: var(--text3); margin-bottom: 8px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }
.form-group input { width: 100%; background: var(--bg3); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 14px 16px; color: var(--text); font-size: 14px; outline: none; transition: 0.3s; font-family: inherit; }
.form-group input:focus { border-color: var(--accent); background: var(--bg2); box-shadow: 0 0 0 4px var(--accent-glow); transform: translateY(-2px); }

.btn-login { width: 100%; background: linear-gradient(135deg, var(--accent), var(--accent2)); color: #fff; border: none; border-radius: var(--radius-sm); padding: 14px; font-size: 15px; font-weight: 700; cursor: pointer; transition: 0.3s; margin-top: 10px; position: relative; overflow: hidden; box-shadow: 0 8px 24px var(--accent-glow); }
.btn-login:hover { transform: translateY(-2px); box-shadow: 0 12px 30px var(--accent-glow); }
.btn-login::after { content: ''; position: absolute; top: 50%; left: 50%; width: 0; height: 0; background: rgba(255,255,255,0.2); border-radius: 50%; transform: translate(-50%, -50%); transition: width 0.6s ease, height 0.6s ease; }
.btn-login:active::after { width: 300px; height: 300px; opacity: 0; }
.login-err { color: var(--red); font-size: 12px; margin-top: 14px; text-align: center; min-height: 18px; font-weight: 600; }

/* ══════════════ APP LAYOUT ══════════════ */
#app { display: none; height: 100vh; flex-direction: row; padding: 16px; gap: 16px; background: var(--bg); position: relative; z-index: 1; }
#app.visible { display: flex; animation: appIn 0.8s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes appIn { from { opacity: 0; transform: scale(0.98); } to { opacity: 1; transform: none; } }

.sidebar { width: 70px; background: var(--glass); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: var(--glass-border); border-radius: var(--radius); display: flex; flex-direction: column; align-items: center; padding: 20px 0; gap: 10px; flex-shrink: 0; box-shadow: var(--shadow); }
.sidebar-logo { width: 44px; height: 44px; border-radius: 14px; background: linear-gradient(135deg, var(--accent), var(--accent2)); display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 800; color: #fff; margin-bottom: 20px; box-shadow: 0 8px 20px var(--accent-glow); }
.nav-btn { width: 44px; height: 44px; border-radius: 14px; background: transparent; border: none; color: var(--text3); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: 0.3s; position: relative; }
.nav-btn:hover { background: var(--bg3); color: var(--text); transform: scale(1.05); }
.nav-btn.active { background: var(--accent); color: #fff; box-shadow: 0 8px 20px var(--accent-glow); }
.nav-spacer { flex: 1; }
.sidebar-bottom { display: flex; flex-direction: column; align-items: center; gap: 12px; }
.theme-toggle { width: 44px; height: 44px; border-radius: 14px; background: var(--bg3); border: var(--glass-border); color: var(--text2); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: 0.3s; }
.theme-toggle:hover { background: var(--border2); color: var(--text); transform: rotate(30deg); }
.user-avatar-btn { width: 44px; height: 44px; border-radius: 14px; background: var(--bg3); border: 2px solid transparent; display: flex; align-items: center; justify-content: center; font-weight: 700; color: var(--accent); cursor: pointer; overflow: hidden; transition: 0.3s; }
.user-avatar-btn:hover { border-color: var(--accent); transform: scale(1.05); box-shadow: 0 8px 20px var(--accent-glow); }
.user-avatar-btn img { width: 100%; height: 100%; object-fit: cover; }

/* PANELS */
.panels { flex: 1; display: flex; overflow: hidden; background: var(--glass); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: var(--glass-border); border-radius: var(--radius); box-shadow: var(--shadow); position: relative; }
.panel { display: none; flex: 1; flex-direction: column; overflow: hidden; }
.panel.active { display: flex; animation: panelFade 0.4s ease; }
@keyframes panelFade { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

.panel-header { padding: 0 24px; height: 64px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; flex-shrink: 0; background: rgba(0,0,0,0.02); }
.panel-title { font-size: 18px; font-weight: 700; color: var(--text); display: flex; align-items: center; gap: 8px; }

/* BUTTONS */
.btn { padding: 10px 18px; border-radius: var(--radius-sm); border: 1px solid var(--border2); background: var(--bg3); color: var(--text); font-size: 13px; font-weight: 600; cursor: pointer; transition: 0.3s; display: inline-flex; align-items: center; gap: 6px; }
.btn:hover { background: var(--border); transform: translateY(-1px); }
.btn-primary { background: linear-gradient(135deg, var(--accent), var(--accent2)); border: none; color: #fff; box-shadow: 0 6px 15px var(--accent-glow); }
.btn-primary:hover { box-shadow: 0 8px 20px var(--accent-glow); transform: translateY(-2px); }
.btn-danger { background: rgba(239,68,68,0.1); border-color: transparent; color: var(--red); }
.btn-danger:hover { background: var(--red); color: #fff; box-shadow: 0 6px 15px rgba(239,68,68,0.3); }

/* CHAT LAYOUT */
.chat-layout { display: flex; flex: 1; overflow: hidden; }
.chat-sidebar { width: 320px; border-right: 1px solid var(--border); display: flex; flex-direction: column; background: rgba(0,0,0,0.02); }
.chat-search-box { padding: 16px; border-bottom: 1px solid var(--border); }
.chat-search-input { width: 100%; background: var(--bg3); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 12px 16px; color: var(--text); font-size: 13px; outline: none; transition: 0.3s; }
.chat-search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-glow); }

.conv-list { flex: 1; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 4px; }
.conv-item { padding: 12px; border-radius: var(--radius-sm); display: flex; align-items: center; gap: 12px; cursor: pointer; transition: 0.2s cubic-bezier(0.16, 1, 0.3, 1); border: 1px solid transparent; }
.conv-item:hover { background: var(--bg3); transform: scale(1.02); border-color: var(--border); }
.conv-item.active { background: var(--bg3); border-color: var(--accent); box-shadow: 0 4px 15px var(--accent-glow); transform: scale(1.02); }
.conv-avatar { width: 44px; height: 44px; border-radius: 16px; background: var(--bg2); border: 1px solid var(--border2); display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 700; color: var(--accent); flex-shrink: 0; overflow: hidden; }
.conv-info { flex: 1; min-width: 0; }
.conv-name { font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
.conv-last { font-size: 12px; color: var(--text3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* CHAT MAIN */
.chat-main { flex: 1; display: flex; flex-direction: column; position: relative; background: radial-gradient(circle at center, rgba(59, 130, 246, 0.03) 0%, transparent 70%); }
.chat-top { padding: 12px 24px; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 16px; background: rgba(0,0,0,0.02); backdrop-filter: blur(10px); z-index: 10; }
.chat-top-avatar { width: 42px; height: 42px; border-radius: 14px; background: var(--bg3); border: 1px solid var(--border2); display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700; color: var(--accent); overflow: hidden; }
.chat-top-name { font-size: 16px; font-weight: 700; color: var(--text); }
.messages-area { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 12px; scroll-behavior: smooth; }

.msg-row { display: flex; flex-direction: column; animation: msgPop 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
@keyframes msgPop { from { opacity: 0; transform: translateY(20px) scale(0.95); } to { opacity: 1; transform: none; } }
.msg-row.me { align-items: flex-end; }
.msg-row.them { align-items: flex-start; }

.msg-group { display: flex; align-items: flex-end; gap: 8px; max-width: 75%; }
.msg-group.me { flex-direction: row-reverse; }
.msg-group-avatar { width: 28px; height: 28px; border-radius: 10px; background: var(--bg3); display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 700; color: var(--accent); overflow: hidden; margin-bottom: 4px; }

.bubble { padding: 12px 16px; border-radius: 20px; font-size: 14px; line-height: 1.5; word-break: break-word; position: relative; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
.bubble.me { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: #fff; border-bottom-right-radius: 4px; }
.bubble.them { background: var(--bg3); border: 1px solid var(--border); color: var(--text); border-bottom-left-radius: 4px; }

.chat-input-wrap { padding: 16px 24px; border-top: 1px solid var(--border); display: flex; align-items: flex-end; gap: 12px; background: rgba(0,0,0,0.02); backdrop-filter: blur(10px); }
.chat-input-inner { flex: 1; background: var(--bg3); border: 1px solid var(--border); border-radius: 20px; display: flex; align-items: flex-end; overflow: hidden; transition: 0.3s; box-shadow: inset 0 2px 5px rgba(0,0,0,0.05); }
.chat-input-inner:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-glow); }
.chat-input-inner textarea { flex: 1; background: transparent; border: none; padding: 14px 18px; color: var(--text); font-size: 14px; outline: none; resize: none; font-family: inherit; line-height: 1.5; max-height: 120px; min-height: 48px; }
.send-btn { width: 48px; height: 48px; border-radius: 16px; background: linear-gradient(135deg, var(--accent), var(--accent2)); border: none; color: #fff; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: 0.3s; box-shadow: 0 6px 15px var(--accent-glow); }
.send-btn:hover { transform: translateY(-2px) scale(1.05); box-shadow: 0 8px 20px var(--accent-glow); }
.send-btn:active { transform: scale(0.95); }

/* MISC */
.modal-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:100;align-items:center;justify-content:center;backdrop-filter:blur(8px)}
.modal-overlay.show{display:flex}
.modal{background:var(--bg);border:var(--glass-border);border-radius:var(--radius-lg);padding:32px;width:440px;box-shadow:var(--shadow);animation:modalIn .3s cubic-bezier(0.16,1,0.3,1)}
@keyframes modalIn{from{opacity:0;transform:scale(.9) translateY(20px)}to{opacity:1;transform:none}}
.toast{position:fixed;bottom:24px;right:24px;background:var(--glass);backdrop-filter:blur(10px);border:1px solid var(--border);border-radius:var(--radius-sm);padding:14px 20px;font-size:14px;color:var(--text);z-index:300;opacity:0;transform:translateY(20px);transition:all .3s cubic-bezier(0.16,1,0.3,1);pointer-events:none;box-shadow:var(--shadow)}
.toast.show{opacity:1;transform:none}
.typing-wrap { font-size: 12px; color: var(--accent); margin-top: 4px; height: 16px; opacity: 0; transition: 0.3s; display: flex; align-items: center; gap: 6px; }
.typing-wrap.show { opacity: 1; }
.dot-anim span { width: 4px; height: 4px; background: var(--accent); border-radius: 50%; display:inline-block; animation: typing 1.4s infinite; margin-right: 2px;}
.dot-anim span:nth-child(2) { animation-delay: 0.2s; }
.dot-anim span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-4px); } }
.msg-actions{display:none;position:absolute;top:-10px;background:var(--bg3);border:1px solid var(--border);border-radius:10px;padding:4px;gap:4px;z-index:10;box-shadow:var(--shadow)}
.msg-row:hover .msg-actions{display:flex;animation:fadeIn 0.2s}
@keyframes fadeIn {from{opacity:0}to{opacity:1}}
.file-msg { background: rgba(0,0,0,0.1); border: 1px solid rgba(255,255,255,0.1); border-radius: 14px; padding: 10px 14px; }
.bubble.me .file-msg { background: rgba(255,255,255,0.15); border: none; }
.unread-badge { background: var(--red); color: white; border: none; box-shadow: 0 2px 8px rgba(239,68,68,0.4); }
"""

# Replace CSS
html = re.sub(r'<style>.*?</style>', f'<style>{new_css}</style>', html, flags=re.DOTALL)

# Add Aurora HTML inside login-screen if not present
if '<div class="aurora-bg">' not in html:
    html = html.replace('<div id="login-screen">', '<div id="login-screen">\n  <div class="aurora-bg">\n    <div class="aurora-1"></div>\n    <div class="aurora-2"></div>\n    <div class="aurora-3"></div>\n  </div>')

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("CSS Replaced Successfully")
