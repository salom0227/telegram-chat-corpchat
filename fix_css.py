import re

# Read current html
with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Here is the FULL ORIGINAL CSS from my history
original_css = """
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
  --radius: 16px;
  --radius-lg: 24px;
  --radius-sm: 8px;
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
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Inter', -apple-system, sans-serif; background: var(--bg); color: var(--text); height: 100vh; overflow: hidden; transition: background 0.5s ease;}

/* ── PREMIUM SCROLLBAR ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--text3); }

/* ── ONLINE STATUS ── */
.online-dot { position: absolute; bottom: 0; right: 0; width: 10px; height: 10px; border-radius: 50%; background: var(--green); border: 2px solid var(--bg2); box-shadow: 0 0 10px var(--green); }

/* AURORA BACKGROUND */
.aurora-bg { position: absolute; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; background: var(--bg); }
.aurora-1, .aurora-2, .aurora-3 { position: absolute; filter: blur(80px); opacity: 0.6; animation: float 20s infinite alternate ease-in-out; }
.aurora-1 { width: 600px; height: 600px; background: radial-gradient(circle, var(--accent) 0%, transparent 70%); top: -100px; left: -100px; animation-delay: 0s; }
.aurora-2 { width: 500px; height: 500px; background: radial-gradient(circle, var(--purple) 0%, transparent 70%); bottom: -50px; right: -50px; animation-delay: -5s; }
.aurora-3 { width: 400px; height: 400px; background: radial-gradient(circle, var(--green) 0%, transparent 70%); top: 50%; left: 50%; transform: translate(-50%, -50%); animation-delay: -10s; opacity: 0.3; }
@keyframes float { 0% { transform: translate(0, 0) scale(1); } 50% { transform: translate(50px, 30px) scale(1.1); } 100% { transform: translate(-30px, 50px) scale(0.9); } }

/* ── TYPING INDICATOR ── */
.typing-wrap { font-size: 11px; color: var(--accent); margin-top: 2px; height: 14px; opacity: 0; transition: opacity 0.2s; font-style: italic; display: flex; align-items: center; gap: 4px; }
.typing-wrap.show { opacity: 1; }
.dot-anim { display: flex; gap: 2px; }
.dot-anim span { width: 3px; height: 3px; background: var(--accent); border-radius: 50%; animation: typing 1.4s infinite; }
.dot-anim span:nth-child(2) { animation-delay: 0.2s; }
.dot-anim span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-4px); } }

/* ── PINNED BAR ── */
.pinned-bar { background: var(--bg2); border-bottom: 1px solid var(--border); padding: 8px 18px; display: none; align-items: center; gap: 12px; cursor: pointer; animation: slideDown 0.3s ease; }
.pinned-bar.show { display: flex; }
.pinned-icon { color: var(--accent); flex-shrink: 0; transform: rotate(45deg); }
.pinned-text { flex: 1; font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.pinned-title { font-size: 11px; font-weight: 700; color: var(--accent); display: block; margin-bottom: 2px; }
.pinned-close { background: none; border: none; color: var(--text3); cursor: pointer; font-size: 14px; }

/* ── SEARCH BAR IN CHAT ── */
.chat-search-bar { background: var(--bg2); border-bottom: 1px solid var(--border); padding: 10px 18px; display: none; align-items: center; gap: 10px; }
.chat-search-bar.show { display: flex; }
.chat-search-bar input { flex: 1; background: var(--bg3); border: 1px solid var(--border); border-radius: 8px; padding: 6px 12px; color: var(--text); font-size: 13px; outline: none; }

/* ── REPLY PREVIEW ── */
.reply-preview { padding: 8px 16px; background: var(--bg2); border-top: 1px solid var(--border); display: none; align-items: center; gap: 10px; animation: slideUp 0.2s ease; }
.reply-preview.show { display: flex; }
.reply-line { width: 3px; height: 32px; background: var(--accent); border-radius: 2px; flex-shrink: 0; }
.reply-info { flex: 1; min-width: 0; }
.reply-user { font-size: 12px; font-weight: 700; color: var(--accent); display: block; margin-bottom: 2px; }
.reply-text { font-size: 12px; color: var(--text2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.reply-close { background: none; border: none; color: var(--text3); cursor: pointer; font-size: 16px; }

@keyframes slideDown { from { transform: translateY(-100%); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes slideUp { from { transform: translateY(100%); opacity: 0; } to { transform: none; opacity: 1; } }

/* ══════════════ LOGIN ══════════════ */
#login-screen{display:flex;align-items:center;justify-content:center;min-height:100vh;position:relative;overflow:hidden}
.login-box{background:var(--glass);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);border:var(--glass-border);border-radius:24px;padding:44px 40px;width:400px;position:relative;z-index:1;box-shadow:var(--shadow);animation: slideUpFade 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;transform: translateY(20px); opacity: 0;}
@keyframes slideUpFade { to { transform: translateY(0); opacity: 1; } }

.login-top-actions{display:flex;justify-content:space-between;align-items:center;margin-bottom:28px}
.lang-selector{display:flex;gap:4px}
.lang-btn{padding:3px 9px;border-radius:20px;border:1px solid var(--border2);background:transparent;color:var(--text2);font-size:11px;font-weight:600;cursor:pointer;transition:0.3s;letter-spacing:.03em}
.lang-btn.active{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:0 4px 12px var(--accent-glow)}
.theme-toggle-sm{width:28px;height:28px;border-radius:50%;border:1px solid var(--border2);background:transparent;color:var(--text2);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s}
.theme-toggle-sm:hover{background:var(--bg3);color:var(--text);transform:rotate(45deg)}

.login-logo{text-align:center;margin-bottom:28px}
.login-logo .logo-mark{width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,var(--accent),var(--purple));display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;color:#fff;margin:0 auto 14px;box-shadow:0 8px 24px var(--accent-glow);position:relative;overflow:hidden}
.login-logo .logo-mark::after{content:'';position:absolute;top:-50%;left:-50%;width:200%;height:200%;background:linear-gradient(transparent, rgba(255,255,255,0.3), transparent);transform:rotate(45deg);animation:shine 3s infinite}
@keyframes shine {0% {left:-100%;top:-100%} 100% {left:100%;top:100%}}
.login-logo h1{font-size:22px;font-weight:800;color:var(--text);letter-spacing:-.4px}
.login-logo p{font-size:12px;color:var(--text2);margin-top:5px}
.login-badge{display:inline-flex;align-items:center;gap:5px;background:rgba(34,197,94,.12);color:var(--green);font-size:10px;font-weight:600;padding:3px 10px;border-radius:20px;border:1px solid rgba(34,197,94,.25);margin-top:10px;letter-spacing:.04em}
.login-badge::before{content:'';width:6px;height:6px;border-radius:50%;background:var(--green);animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}

.form-group{margin-bottom:14px;position:relative}
.form-group label{display:block;font-size:11px;color:var(--text2);margin-bottom:6px;font-weight:600;letter-spacing:.03em;text-transform:uppercase}
.form-group input{width:100%;background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-sm);padding:11px 14px;color:var(--text);font-size:14px;outline:none;transition:0.3s;font-family:inherit}
.form-group input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-glow);transform:translateY(-2px)}
.btn-login{width:100%;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;border:none;border-radius:var(--radius-sm);padding:12px;font-size:14px;font-weight:700;cursor:pointer;transition:0.3s;font-family:inherit;margin-top:4px;box-shadow:0 8px 20px var(--accent-glow);position:relative;overflow:hidden}
.btn-login:hover{transform:translateY(-2px);box-shadow:0 12px 25px var(--accent-glow)}
.btn-login::after{content:'';position:absolute;top:50%;left:50%;width:0;height:0;background:rgba(255,255,255,0.2);border-radius:50%;transform:translate(-50%,-50%);transition:width 0.6s ease, height 0.6s ease}
.btn-login:active::after{width:300px;height:300px;opacity:0}
.login-err{color:var(--red);font-size:12px;margin-top:10px;text-align:center;min-height:18px}

/* ══════════════ APP ══════════════ */
#app{display:none;height:100vh;flex-direction:row;padding:12px;gap:12px;position:relative;z-index:1}
#app.visible{display:flex;animation:appIn 0.6s cubic-bezier(0.16,1,0.3,1)}
@keyframes appIn{from{opacity:0;transform:scale(0.98)}to{opacity:1;transform:none}}

/* ── SIDEBAR ── */
.sidebar{width:64px;background:var(--glass);backdrop-filter:blur(20px);border:var(--glass-border);border-radius:20px;display:flex;flex-direction:column;align-items:center;padding:16px 0;gap:8px;flex-shrink:0;box-shadow:var(--shadow)}
.sidebar-logo{width:40px;height:40px;border-radius:12px;background:linear-gradient(135deg,var(--accent),var(--purple));display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:800;color:#fff;margin-bottom:14px;box-shadow:0 8px 16px var(--accent-glow)}
.nav-btn{width:40px;height:40px;border-radius:12px;background:transparent;border:none;color:var(--text3);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s;position:relative}
.nav-btn:hover{background:var(--bg3);color:var(--text);transform:scale(1.05)}
.nav-btn.active{background:var(--accent);color:#fff;box-shadow:0 6px 16px var(--accent-glow)}
.nav-btn svg{width:19px;height:19px}
.nav-spacer{flex:1}

/* bottom sidebar actions */
.sidebar-bottom{display:flex;flex-direction:column;align-items:center;gap:10px}
.theme-toggle{width:38px;height:38px;border-radius:12px;background:transparent;border:1px solid var(--border);color:var(--text2);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s}
.theme-toggle:hover{background:var(--bg3);color:var(--text);transform:rotate(30deg)}
.user-avatar-btn{width:38px;height:38px;border-radius:12px;background:var(--bg3);border:2px solid transparent;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:var(--accent);cursor:pointer;overflow:hidden;transition:0.3s;position:relative}
.user-avatar-btn:hover{border-color:var(--accent);transform:scale(1.05);box-shadow:0 6px 16px var(--accent-glow)}
.user-avatar-btn img{width:100%;height:100%;object-fit:cover}

/* ── PANELS ── */
.panels{flex:1;display:flex;overflow:hidden;background:var(--glass);backdrop-filter:blur(20px);border:var(--glass-border);border-radius:20px;box-shadow:var(--shadow)}
.panel{display:none;flex:1;flex-direction:column;overflow:hidden}
.panel.active{display:flex;animation:panelFade 0.4s ease}
@keyframes panelFade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}

.panel-header{padding:0 20px;height:54px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;flex-shrink:0;background:rgba(0,0,0,0.02)}
.panel-title{font-size:16px;font-weight:700;color:var(--text)}
.panel-actions{display:flex;gap:8px;align-items:center}

/* ── BUTTONS ── */
.btn{padding:8px 16px;border-radius:var(--radius-sm);border:1px solid var(--border2);background:transparent;color:var(--text);font-size:13px;font-weight:600;cursor:pointer;transition:0.3s;font-family:inherit}
.btn:hover{background:var(--bg3);transform:translateY(-1px)}
.btn-primary{background:linear-gradient(135deg,var(--accent),var(--accent2));border:none;color:#fff;box-shadow:0 6px 15px var(--accent-glow)}
.btn-primary:hover{box-shadow:0 8px 20px var(--accent-glow);transform:translateY(-2px)}
.btn-danger{border-color:transparent;color:var(--red);background:rgba(239,68,68,0.1)}
.btn-danger:hover{background:var(--red);color:#fff;box-shadow:0 6px 15px rgba(239,68,68,0.3)}
.btn-sm{padding:4px 10px;font-size:12px;border-radius:5px}
.btn-ghost{border:none;background:transparent;color:var(--text2)}
.btn-ghost:hover{background:var(--bg3);color:var(--text)}

/* ══════════════ PROFILE PANEL ══════════════ */
.profile-wrap{flex:1;overflow-y:auto;padding:32px 24px;max-width:560px;margin:0 auto}
.profile-card{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius-lg);padding:28px;margin-bottom:16px;box-shadow:0 10px 30px rgba(0,0,0,0.1)}
.profile-header{display:flex;align-items:center;gap:20px;margin-bottom:24px}
.profile-avatar-lg{width:80px;height:80px;border-radius:24px;background:var(--bg3);border:2px solid var(--border2);display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700;color:var(--accent);overflow:hidden;position:relative;flex-shrink:0;box-shadow:0 10px 20px var(--accent-glow)}
.profile-avatar-lg img{width:100%;height:100%;object-fit:cover}
.profile-avatar-upload{position:absolute;inset:0;background:rgba(0,0,0,.5);display:none;align-items:center;justify-content:center;cursor:pointer;border-radius:24px}
.profile-avatar-lg:hover .profile-avatar-upload{display:flex}
.profile-info-name{font-size:20px;font-weight:800;color:var(--text)}
.profile-info-role{font-size:12px;margin-top:4px}
.profile-info-id{font-size:12px;color:var(--text2);margin-top:2px;font-family:monospace}

/* ══════════════ ADMIN PANEL ══════════════ */
.admin-wrap{flex:1;overflow-y:auto;padding:20px 24px}
.section-title{font-size:11px;font-weight:700;color:var(--text3);text-transform:uppercase;letter-spacing:.08em;margin-bottom:14px}
.card{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:16px}
.card-title{font-size:14px;font-weight:700;color:var(--text);margin-bottom:16px;display:flex;align-items:center;gap:8px}

.table{width:100%;border-collapse:collapse}
.table th{text-align:left;font-size:10px;font-weight:700;color:var(--text3);text-transform:uppercase;letter-spacing:.07em;padding:7px 12px;border-bottom:1px solid var(--border)}
.table td{padding:11px 12px;border-bottom:1px solid var(--border);font-size:13px;vertical-align:middle}
.table tr:last-child td{border-bottom:none}
.table tr:hover td{background:rgba(255,255,255,.03)}
.uid-badge{background:var(--accent-glow);color:var(--accent);padding:2px 8px;border-radius:6px;font-size:12px;font-weight:700;font-family:monospace}

.role-badge{padding:4px 10px;border-radius:12px;font-size:11px;font-weight:700;letter-spacing:.02em}
.role-superadmin{background:rgba(168,85,247,.15);color:var(--purple);border:1px solid rgba(168,85,247,.3)}
.role-admin{background:rgba(245,158,11,.15);color:var(--amber);border:1px solid rgba(245,158,11,.3)}
.role-user{background:rgba(61,127,255,.15);color:var(--accent);border:1px solid rgba(61,127,255,.3)}

.avatar-sm{width:32px;height:32px;border-radius:10px;background:var(--bg3);display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:var(--accent);overflow:hidden;flex-shrink:0}
.avatar-sm img{width:100%;height:100%;object-fit:cover}

.perm-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}
.perm-item{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--text2);cursor:pointer}
.perm-item input[type=checkbox]{accent-color:var(--accent);width:14px;height:14px;cursor:pointer}

/* ── Announcements ── */
.ann-list{display:flex;flex-direction:column;gap:10px}
.ann-item{background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-sm);padding:14px 16px;position:relative}
.ann-item-text{font-size:13px;color:var(--text);line-height:1.6}
.ann-item-meta{font-size:11px;color:var(--text3);margin-top:6px;display:flex;align-items:center;gap:8px}
.ann-textarea{width:100%;background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 14px;color:var(--text);font-size:13px;outline:none;resize:vertical;min-height:80px;font-family:inherit;transition:0.3s}
.ann-textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-glow)}

/* ══════════════ CHAT ══════════════ */
.chat-layout{display:flex;flex:1;overflow:hidden}
.chat-sidebar{width:300px;border-right:1px solid var(--border);display:flex;flex-direction:column;background:rgba(0,0,0,0.02);flex-shrink:0}
.chat-search-box{padding:12px;border-bottom:1px solid var(--border)}
.chat-search-input{width:100%;background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 14px;color:var(--text);font-size:13px;outline:none;transition:0.3s;font-family:inherit}
.chat-search-input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-glow)}
.search-results{background:var(--bg2);border:1px solid var(--border2);border-radius:var(--radius-sm);margin:4px 12px 0;overflow:hidden;display:none;box-shadow:var(--shadow)}
.search-results.show{display:block;animation:slideDown 0.2s ease}
.search-item{padding:10px 12px;cursor:pointer;display:flex;align-items:center;gap:10px;transition:0.1s}
.search-item:hover{background:var(--bg3)}
.search-item-id{font-size:11px;color:var(--accent);font-family:monospace;font-weight:700}
.search-item-name{font-size:13px;color:var(--text);font-weight:600}
.search-item-role{font-size:10px;color:var(--text3)}

.conv-list{flex:1;overflow-y:auto;padding:8px;display:flex;flex-direction:column;gap:4px}
.conv-item{padding:12px;display:flex;align-items:center;gap:12px;cursor:pointer;border-radius:14px;border:1px solid transparent;transition:0.2s cubic-bezier(0.16,1,0.3,1);position:relative}
.conv-item:hover{background:var(--bg3);transform:scale(1.02);border-color:var(--border)}
.conv-item.active{background:var(--bg3);border-color:var(--accent);box-shadow:0 4px 15px var(--accent-glow);transform:scale(1.02)}
.conv-avatar{width:42px;height:42px;border-radius:14px;background:var(--bg2);border:1px solid var(--border2);display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:800;color:var(--accent);flex-shrink:0;overflow:hidden;box-shadow:0 4px 10px rgba(0,0,0,0.1)}
.conv-avatar img{width:100%;height:100%;object-fit:cover}
.conv-info{flex:1;min-width:0}
.conv-name{font-size:14px;font-weight:700;color:var(--text);margin-bottom:3px}
.conv-last{font-size:12px;color:var(--text3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.conv-time{font-size:10px;color:var(--text3);flex-shrink:0;align-self:flex-start;margin-top:2px}

/* ── CHAT MAIN ── */
.chat-main{flex:1;display:flex;flex-direction:column;position:relative;background:radial-gradient(circle at center, rgba(59,130,246,0.03) 0%, transparent 70%)}
.chat-empty{flex:1;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px;color:var(--text3)}
.chat-empty-icon{width:70px;height:70px;border-radius:24px;background:var(--bg2);border:1px solid var(--border);display:flex;align-items:center;justify-content:center;opacity:.5}
.chat-top{padding:12px 20px;border-bottom:1px solid var(--border);background:rgba(0,0,0,0.02);backdrop-filter:blur(10px);display:flex;align-items:center;gap:14px;z-index:10}
.chat-top-avatar{width:40px;height:40px;border-radius:14px;background:var(--bg3);border:1px solid var(--border2);display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:800;color:var(--accent);overflow:hidden;flex-shrink:0;box-shadow:0 4px 10px rgba(0,0,0,0.1)}
.chat-top-avatar img{width:100%;height:100%;object-fit:cover}
.chat-top-name{font-size:16px;font-weight:800;color:var(--text)}
.chat-top-sub{font-size:11px;color:var(--text3);margin-top:2px}
.chat-top-actions{margin-left:auto;display:flex;gap:4px}
.icon-btn{width:34px;height:34px;border-radius:10px;border:none;background:transparent;color:var(--text3);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s}
.icon-btn:hover{background:var(--bg3);color:var(--text);transform:translateY(-1px)}

.messages-area{flex:1;overflow-y:auto;padding:24px;display:flex;flex-direction:column;gap:12px;scroll-behavior:smooth}

.msg-row{display:flex;flex-direction:column;animation:msgPop 0.4s cubic-bezier(0.175,0.885,0.32,1.275)}
@keyframes msgPop{from{opacity:0;transform:translateY(15px) scale(0.95)}to{opacity:1;transform:none}}
.msg-row.me{align-items:flex-end}
.msg-row.them{align-items:flex-start}
.msg-sender{font-size:10px;color:var(--text3);margin-bottom:4px;padding:0 6px;font-weight:600}

.msg-group{display:flex;align-items:flex-end;gap:8px;max-width:75%}
.msg-group.me{flex-direction:row-reverse}
.msg-group-avatar{width:28px;height:28px;border-radius:10px;background:var(--bg3);display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:var(--accent);flex-shrink:0;overflow:hidden;margin-bottom:2px}
.msg-group-avatar img{width:100%;height:100%;object-fit:cover}

.bubble-wrap{display:flex;flex-direction:column;position:relative}
.bubble-wrap.me{align-items:flex-end}
.bubble{padding:12px 16px;border-radius:20px;font-size:14px;line-height:1.5;word-break:break-word;position:relative;box-shadow:0 4px 15px rgba(0,0,0,0.1)}
.bubble.me{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;border-bottom-right-radius:4px}
.bubble.them{background:var(--bg3);border:1px solid var(--border);color:var(--text);border-bottom-left-radius:4px}

.bubble-reply { background: rgba(0,0,0,0.15); border-left: 3px solid var(--accent); padding: 6px 10px; border-radius: 8px; margin-bottom: 8px; font-size: 12px; cursor: pointer; transition:0.2s}
.bubble-reply:hover{background:rgba(0,0,0,0.25)}
.bubble.me .bubble-reply { border-left-color: #fff; background: rgba(255,255,255,0.2); }
.bubble-reply-user { font-weight: 800; color: var(--accent); display: block; margin-bottom: 2px; }
.bubble.me .bubble-reply-user { color: #fff; }
.bubble-reply-text { color: var(--text2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: block; }
.bubble.me .bubble-reply-text { color: rgba(255,255,255,0.9); }

.bubble-edited{font-size:10px;opacity:.65;margin-left:4px}
.bubble-time{font-size:10px;margin-top:3px;padding:0 3px;color:var(--text3)}

.msg-actions{display:none;position:absolute;top:-10px;background:var(--bg3);border:1px solid var(--border2);border-radius:12px;padding:4px;gap:4px;z-index:10;box-shadow:0 8px 20px rgba(0,0,0,0.3)}
.msg-row.me .msg-actions{right:0;flex-direction:row-reverse}
.msg-row.them .msg-actions{left:0}
.msg-row:hover .msg-actions{display:flex;animation:fadeIn 0.2s}
.msg-action-btn{width:28px;height:28px;border-radius:8px;border:none;background:transparent;color:var(--text2);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s;font-size:13px}
.msg-action-btn:hover{background:var(--bg2);color:var(--text);transform:translateY(-1px)}
.msg-action-btn.danger:hover{background:rgba(239,68,68,.15);color:var(--red)}

.file-msg{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:16px;border:1px solid rgba(255,255,255,0.1);background:rgba(0,0,0,0.1);cursor:pointer;text-decoration:none;transition:0.3s}
.bubble.me .file-msg{background:rgba(255,255,255,0.15);border:none}
.file-msg:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(0,0,0,0.1)}
.file-icon{width:36px;height:36px;border-radius:10px;background:var(--accent-glow);display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;color:var(--accent);flex-shrink:0}
.bubble.me .file-icon{background:rgba(255,255,255,0.2);color:#fff}
.file-info .file-name{font-size:13px;color:var(--text);font-weight:600;max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bubble.me .file-name{color:#fff}
.file-info .file-size{font-size:11px;color:var(--text3);margin-top:2px}
.bubble.me .file-size{color:rgba(255,255,255,0.7)}

.chat-input-wrap{padding:16px 24px;border-top:1px solid var(--border);background:rgba(0,0,0,0.02);backdrop-filter:blur(10px);display:flex;align-items:flex-end;gap:12px}
.chat-input-inner{flex:1;background:var(--bg3);border:1px solid var(--border);border-radius:20px;display:flex;align-items:flex-end;overflow:hidden;transition:0.3s;box-shadow:inset 0 2px 6px rgba(0,0,0,0.05)}
.chat-input-inner:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-glow)}
.chat-input-inner textarea{flex:1;background:transparent;border:none;padding:14px 18px;color:var(--text);font-size:14px;outline:none;resize:none;font-family:inherit;line-height:1.5;max-height:120px;min-height:48px}
.chat-input-inner textarea::placeholder{color:var(--text3)}
.file-attach-btn{width:42px;height:42px;border-radius:14px;border:none;background:transparent;color:var(--text3);cursor:pointer;display:flex;align-items:center;justify-content:center;transition:0.3s;flex-shrink:0;margin-bottom:3px}
.file-attach-btn:hover{color:var(--accent);background:var(--bg3);transform:translateY(-1px)}
.send-btn{width:48px;height:48px;border-radius:16px;background:linear-gradient(135deg,var(--accent),var(--accent2));border:none;color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;transition:0.3s;box-shadow:0 6px 15px var(--accent-glow)}
.send-btn:hover{transform:translateY(-2px) scale(1.05);box-shadow:0 8px 20px var(--accent-glow)}
.send-btn:active{transform:scale(.95)}

.edit-indicator{padding:8px 20px;background:rgba(61,127,255,.1);border-top:1px solid rgba(61,127,255,.2);font-size:12px;font-weight:600;color:var(--accent);display:none;align-items:center;justify-content:space-between}
.edit-indicator.show{display:flex;animation:slideDown 0.2s}

/* ══════════════ MODAL ══════════════ */
.modal-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:100;align-items:center;justify-content:center;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.modal-overlay.show{display:flex}
.modal{background:var(--bg);border:var(--glass-border);border-radius:var(--radius-lg);padding:32px;width:440px;box-shadow:var(--shadow);animation:modalIn .3s cubic-bezier(0.16,1,0.3,1)}
@keyframes modalIn{from{opacity:0;transform:scale(.9) translateY(20px)}to{opacity:1;transform:none}}
.modal h2{font-size:18px;font-weight:800;margin-bottom:24px;color:var(--text)}
.modal .form-group input,.modal .form-group select{padding:12px 16px;font-size:14px;width:100%;background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-sm);color:var(--text);font-family:inherit;outline:none;transition:0.3s}
.modal .form-group input:focus,.modal .form-group select:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-glow)}
.modal .form-group select option{background:var(--bg)}
.modal-btns{display:flex;gap:10px;justify-content:flex-end;margin-top:28px}
.modal-err{color:var(--red);font-size:12px;margin-top:12px;text-align:center;min-height:18px;font-weight:600}

/* ── PROFILE DROPDOWN ── */
.profile-dropdown{position:fixed;bottom:70px;left:80px;background:var(--glass);backdrop-filter:blur(20px);border:var(--glass-border);border-radius:20px;padding:8px;width:240px;box-shadow:var(--shadow);z-index:50;display:none;animation:dropIn .2s cubic-bezier(0.16,1,0.3,1);transform-origin:bottom left}
@keyframes dropIn{from{opacity:0;transform:scale(0.9) translateY(10px)}to{opacity:1;transform:none}}
.profile-dropdown.show{display:block}
.pd-user{padding:14px 14px 12px;border-bottom:1px solid var(--border);margin-bottom:6px}
.pd-name{font-size:15px;font-weight:800;color:var(--text)}
.pd-role{font-size:12px;color:var(--text2);margin-top:4px}
.pd-id{font-size:11px;color:var(--text3);font-family:monospace;margin-top:2px}
.pd-item{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:12px;cursor:pointer;font-size:14px;font-weight:600;color:var(--text2);transition:0.2s}
.pd-item:hover{background:var(--bg3);color:var(--text);transform:translateX(4px)}
.pd-item svg{width:16px;height:16px;flex-shrink:0}
.pd-item.danger{color:var(--red)}
.pd-item.danger:hover{background:rgba(239,68,68,.15);color:var(--red)}
.pd-sep{height:1px;background:var(--border);margin:6px 0}

/* ── UNREAD BADGE ── */
.unread-badge{position:absolute;top:5px;right:5px;background:var(--red);color:#fff;font-size:10px;font-weight:800;min-width:18px;height:18px;border-radius:9px;display:flex;align-items:center;justify-content:center;padding:0 5px;border:2px solid var(--bg);box-shadow:0 2px 8px rgba(239,68,68,0.4);pointer-events:none}
.conv-unread .conv-name{font-weight:800;color:var(--text)}
.conv-unread .conv-last{color:var(--text);font-weight:600}
.nav-badge{position:absolute;top:5px;right:5px;background:var(--red);color:#fff;font-size:10px;font-weight:800;min-width:16px;height:16px;border-radius:8px;display:flex;align-items:center;justify-content:center;padding:0 4px;border:2px solid var(--bg);box-shadow:0 2px 8px rgba(239,68,68,0.4);pointer-events:none}

/* ── TOAST ── */
.toast{position:fixed;bottom:24px;right:24px;background:var(--glass);backdrop-filter:blur(20px);border:var(--glass-border);border-radius:16px;padding:14px 22px;font-size:14px;font-weight:600;color:var(--text);z-index:300;opacity:0;transform:translateY(20px);transition:all .4s cubic-bezier(0.16,1,0.3,1);pointer-events:none;box-shadow:var(--shadow);max-width:320px}
.toast.show{opacity:1;transform:none}
.toast.success{border-left:4px solid var(--green)}
.toast.error{border-left:4px solid var(--red)}
.toast.info{border-left:4px solid var(--accent)}

.ann-banner{background:linear-gradient(90deg,rgba(168,85,247,.15),rgba(61,127,255,.15));border-bottom:1px solid rgba(168,85,247,.3);padding:12px 24px;display:flex;align-items:center;gap:12px;font-size:14px;color:var(--text);backdrop-filter:blur(10px)}
.ann-banner-icon{color:var(--purple);flex-shrink:0;font-size:16px}
.ann-banner-text{flex:1;font-weight:600}
.ann-banner-close{background:none;border:none;color:var(--text3);cursor:pointer;font-size:18px;line-height:1;padding:4px;transition:0.3s}
.ann-banner-close:hover{color:var(--text);transform:scale(1.2)}

.msg-ticks{font-size:12px;margin-left:4px;vertical-align:middle;letter-spacing:-1px}
.msg-ticks.sent{color:var(--text3)}
.msg-ticks.read{color:#38bdf8}
.bubble.me .msg-ticks.sent{color:rgba(255,255,255,.6)}
.bubble.me .msg-ticks.read{color:#bae6fd}

.ctx-popup{position:fixed;background:var(--glass);backdrop-filter:blur(20px);border:var(--glass-border);border-radius:16px;padding:6px;z-index:600;box-shadow:var(--shadow);min-width:200px;display:none;animation:modalIn .2s cubic-bezier(0.16,1,0.3,1);transform-origin:top left}
.ctx-popup.show{display:block}
.ctx-item{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:10px;font-size:13px;font-weight:600;cursor:pointer;color:var(--text);white-space:nowrap;transition:0.2s}
.ctx-item:hover{background:var(--bg3);transform:translateX(4px)}
.ctx-item.danger{color:var(--red)}
.ctx-item.danger:hover{background:rgba(239,68,68,.15)}
.ctx-sep{height:1px;background:var(--border);margin:4px 8px}

.msg-bubble-wrap { display: flex; align-items: center; gap: 8px; position:relative; }
.msg-bubble-wrap.me { flex-direction: row-reverse; }
.msg-dot-btn { width: 30px; height: 30px; border-radius: 50%; background: var(--bg2); border: 1px solid var(--border2); color: var(--text2); cursor: pointer; display: flex; align-items: center; justify-content: center; font-size: 16px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); opacity: 0; transition: 0.2s; flex-shrink:0; transform:scale(0.8)}
.msg-row:hover .msg-dot-btn { opacity: 1; transform:scale(1)}

.bubble-meta-row{display:flex;align-items:center;justify-content:flex-end;gap:4px;margin-top:4px;padding:0 4px}
.bubble-meta-row .bubble-time{margin:0}
.fwd-label{font-size:11px;color:var(--accent);margin-bottom:4px;font-style:italic;font-weight:600}
.unread-separator{text-align:center;margin:12px 0;font-size:12px;font-weight:700;color:var(--text3);position:relative}
.unread-separator::before{content:'';position:absolute;left:0;top:50%;width:100%;height:1px;background:var(--border)}
.unread-separator span{background:var(--bg);padding:0 12px;position:relative;z-index:1;border-radius:20px;border:1px solid var(--border)}
"""

html = re.sub(r'<style>.*?</style>', f'<style>\\n{original_css}</style>', html, flags=re.DOTALL)

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("CSS Fixed Successfully")
