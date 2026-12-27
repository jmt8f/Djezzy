#REDA&JULIAN
import os
import logging
from threading import Thread
from REDAcFg import *
import REDAuTl as _U

try:
    from flask import Flask, jsonify, request, render_template_string
    import flask.cli as _FlAsK_ClI
    _FlAsK_ClI.show_server_banner = lambda *a, **k: None
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>REDA sQUaD</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{--gold-deep:#B8860B;--gold-mid:#CFB347;--gold-bright:#DAA520;--blood:#8B0000;--blood-mid:#A50000;--blood-bright:#C0000F;--bg-darkest:#070404;--bg-dark:#0E0808;--bg-mid:#160C0C;--text-main:#E8D5A0;--text-dim:#9A8660;--border-gold:#7A5C00;--border-blood:#5A0000;box-sizing:border-box}
*,*::before,*::after{box-sizing:inherit;margin:0;padding:0}
body{background:var(--bg-darkest);color:var(--text-main);font-family:'Rajdhani',sans-serif;min-height:100vh;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;background-image:linear-gradient(var(--border-gold) 1px,transparent 1px),linear-gradient(90deg,var(--border-gold) 1px,transparent 1px);background-size:40px 40px;opacity:.04;pointer-events:none;z-index:0}
header{position:sticky;top:0;z-index:100;background:linear-gradient(180deg,var(--bg-darkest) 0%,rgba(7,4,4,.92) 100%);border-bottom:1px solid var(--border-gold);padding:14px 20px;display:flex;align-items:center;justify-content:space-between;backdrop-filter:blur(8px)}
.logo-main{font-family:'Orbitron',monospace;font-size:clamp(1rem,3vw,1.4rem);font-weight:900;letter-spacing:.12em;background:linear-gradient(135deg,var(--gold-deep) 0%,var(--gold-bright) 50%,var(--gold-deep) 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;line-height:1}
.logo-sub{font-family:'Orbitron',monospace;font-size:.6rem;font-weight:400;letter-spacing:.3em;color:var(--blood-bright);text-transform:uppercase;margin-top:3px}
.tg-btn{display:flex;align-items:center;gap:7px;background:linear-gradient(135deg,var(--blood),var(--blood-mid));border:1px solid var(--blood-bright);color:var(--text-main);font-family:'Rajdhani',sans-serif;font-size:.85rem;font-weight:700;padding:7px 14px;border-radius:3px;text-decoration:none;transition:box-shadow .2s}
.tg-btn:hover{box-shadow:0 0 18px rgba(192,0,15,.5)}
.tg-btn svg{width:16px;height:16px;fill:var(--text-main)}
main{position:relative;z-index:1;max-width:900px;margin:0 auto;padding:28px 16px 60px;display:flex;flex-direction:column;gap:24px}
.panel{background:linear-gradient(145deg,var(--bg-dark),var(--bg-mid));border:1px solid var(--border-gold);border-radius:4px;padding:20px;position:relative;overflow:hidden}
.panel::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--gold-bright),transparent)}
.panel-title{font-family:'Orbitron',monospace;font-size:.7rem;font-weight:700;letter-spacing:.22em;color:var(--gold-mid);text-transform:uppercase;margin-bottom:14px;display:flex;align-items:center;gap:10px}
.panel-title::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,var(--border-gold),transparent)}
.input-row{display:flex;gap:10px;flex-wrap:wrap}
.uid-input{flex:1;min-width:160px;background:var(--bg-darkest);border:1px solid var(--border-blood);border-radius:3px;color:var(--text-main);font-family:'Orbitron',monospace;font-size:.95rem;font-weight:700;letter-spacing:.1em;padding:11px 14px;outline:none;transition:border-color .2s,box-shadow .2s;direction:ltr}
.uid-input::placeholder{color:var(--text-dim);font-size:.75rem;font-weight:400}
.uid-input:focus{border-color:var(--blood-bright);box-shadow:0 0 0 2px rgba(192,0,15,.25)}
.fire-btn{background:linear-gradient(135deg,var(--blood),var(--blood-bright));border:1px solid var(--blood-bright);color:var(--text-main);font-family:'Orbitron',monospace;font-size:.7rem;font-weight:900;letter-spacing:.15em;padding:11px 22px;border-radius:3px;cursor:pointer;transition:all .2s;text-transform:uppercase}
.fire-btn:hover{box-shadow:0 0 24px rgba(192,0,15,.6);transform:translateY(-1px)}
.stop-btn{background:linear-gradient(135deg,#222,#333);border:1px solid var(--border-gold);color:var(--gold-mid);font-family:'Orbitron',monospace;font-size:.7rem;font-weight:700;letter-spacing:.1em;padding:11px 18px;border-radius:3px;cursor:pointer;transition:all .2s;text-transform:uppercase}
.stop-btn:hover{box-shadow:0 0 14px rgba(218,165,32,.3)}
.current-target{margin-top:10px;font-size:.82rem;color:var(--text-dim);direction:ltr}
.current-target span{color:var(--gold-bright);font-family:'Orbitron',monospace;font-weight:700;letter-spacing:.1em}
.stats-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
@media(min-width:560px){.stats-grid{grid-template-columns:repeat(4,1fr)}}
.stat-card{background:linear-gradient(145deg,var(--bg-dark),var(--bg-mid));border:1px solid var(--border-gold);border-radius:4px;padding:16px 12px;text-align:center;position:relative;overflow:hidden;transition:border-color .2s,box-shadow .2s}
.stat-card::after{content:'';position:absolute;bottom:0;left:0;right:0;height:2px}
.stat-card.connected::after{background:linear-gradient(90deg,transparent,#00C851,transparent)}
.stat-card.failed::after{background:linear-gradient(90deg,transparent,var(--blood-bright),transparent)}
.stat-card.sent::after{background:linear-gradient(90deg,transparent,var(--gold-bright),transparent)}
.stat-card.total-fail::after{background:linear-gradient(90deg,transparent,#FF4500,transparent)}
.stat-label{font-family:'Orbitron',monospace;font-size:.52rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--text-dim);margin-bottom:8px}
.stat-value{font-family:'Orbitron',monospace;font-size:clamp(1.4rem,4vw,1.9rem);font-weight:900;line-height:1;transition:transform .12s}
.stat-card.connected .stat-value{color:#00C851}
.stat-card.failed .stat-value{color:var(--blood-bright)}
.stat-card.sent .stat-value{color:var(--gold-bright)}
.stat-card.total-fail .stat-value{color:#FF6B2B}
.fail-list-panel{background:linear-gradient(145deg,var(--bg-dark),var(--bg-mid));border:1px solid var(--border-blood);border-radius:4px;padding:20px;position:relative;overflow:hidden}
.fail-list-panel::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--blood-bright),transparent)}
.fail-list{list-style:none;display:flex;flex-direction:column;gap:7px;max-height:240px;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--blood) var(--bg-darkest)}
.fail-list::-webkit-scrollbar{width:4px}
.fail-list::-webkit-scrollbar-thumb{background:var(--blood);border-radius:2px}
.fail-item{display:flex;align-items:center;gap:10px;background:rgba(139,0,0,.08);border:1px solid rgba(139,0,0,.2);border-radius:3px;padding:9px 12px;direction:ltr}
.fail-dot{width:6px;height:6px;border-radius:50%;background:var(--blood-bright);flex-shrink:0;box-shadow:0 0 5px var(--blood-bright)}
.fail-uid{font-family:'Orbitron',monospace;font-size:.75rem;font-weight:700;color:var(--text-main);letter-spacing:.04em;white-space:nowrap}
.fail-reason{flex:1;font-size:.78rem;color:var(--text-dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;direction:ltr}
.fail-badge{font-family:'Orbitron',monospace;font-size:.5rem;font-weight:700;letter-spacing:.12em;color:var(--blood-bright);background:rgba(139,0,0,.2);border:1px solid rgba(192,0,15,.4);border-radius:2px;padding:2px 7px;text-transform:uppercase;white-space:nowrap}
.empty-state{text-align:center;padding:28px;color:var(--text-dim);font-size:.85rem;letter-spacing:.05em}
.status-bar{display:flex;align-items:center;gap:10px;font-size:.78rem;color:var(--text-dim);letter-spacing:.05em;padding:0 4px}
.status-dot{width:7px;height:7px;border-radius:50%;background:var(--gold-bright);animation:pulse-gold 2s ease-in-out infinite;flex-shrink:0}
@keyframes pulse-gold{0%,100%{opacity:1;box-shadow:0 0 4px var(--gold-bright)}50%{opacity:.5;box-shadow:none}}
footer{position:relative;z-index:1;text-align:center;padding:18px;border-top:1px solid var(--border-gold);font-family:'Orbitron',monospace;font-size:.58rem;letter-spacing:.18em;color:var(--text-dim)}
footer strong{background:linear-gradient(135deg,var(--gold-deep),var(--gold-bright));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
footer a{color:var(--blood-bright);text-decoration:none}
</style>
</head>
<body>
<header>
  <div>
    <div class="logo-main">REDA sQUaD</div>
    <div class="logo-sub">DeV REDA &middot; V-Badge Engine</div>
  </div>
  <a class="tg-btn" href="https://t.me/ZrZBaN" target="_blank" rel="noopener">
    <svg viewBox="0 0 24 24"><path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm5.894 8.221-1.97 9.28c-.145.658-.537.818-1.084.508l-3-2.21-1.447 1.394c-.16.16-.295.295-.605.295l.213-3.053 5.56-5.023c.242-.213-.054-.333-.373-.12L7.19 13.267l-2.96-.924c-.643-.204-.657-.643.136-.953l11.57-4.461c.537-.194 1.006.131.958.292z"/></svg>
    @ZrZBaN
  </a>
</header>
<main>
  <div class="panel">
    <div class="panel-title">&#127919; إدخال UID الهدف</div>
    <div class="input-row">
      <input class="uid-input" type="text" id="uidInput" placeholder="أدخل UID اللاعب هنا..." inputmode="numeric" maxlength="20"/>
      <button class="fire-btn" onclick="startSpam()">&#9889; تشغيل</button>
      <button class="stop-btn" onclick="stopSpam()">&#9632; إيقاف</button>
    </div>
    <div class="current-target" id="targetDisplay" style="display:none">
      الهدف الحالي: <span id="targetUID">—</span>
    </div>
  </div>
  <div class="stats-grid">
    <div class="stat-card connected"><div class="stat-label">متصل</div><div class="stat-value" id="statConnected">0</div></div>
    <div class="stat-card failed"><div class="stat-label">فشل الاتصال</div><div class="stat-value" id="statFailed">0</div></div>
    <div class="stat-card sent"><div class="stat-label">الطلبات المرسلة</div><div class="stat-value" id="statSent">0</div></div>
    <div class="stat-card total-fail"><div class="stat-label">إجمالي الفشل</div><div class="stat-value" id="statTotalFail">0</div></div>
  </div>
  <div class="fail-list-panel">
    <div class="panel-title" style="color:var(--blood-bright)">&#128128; الحسابات الفاشلة</div>
    <ul class="fail-list" id="failList">
      <li class="empty-state" id="emptyState">لا توجد حسابات فاشلة بعد</li>
    </ul>
  </div>
  <div class="status-bar">
    <div class="status-dot"></div>
    <span id="statusText">في الانتظار — أدخل UID الهدف للبدء</span>
  </div>
</main>
<footer>
  <strong>REDA sQUaD</strong> &nbsp;&middot;&nbsp; DeV REDA &nbsp;&middot;&nbsp;
  <a href="https://t.me/ZrZBaN" target="_blank">@ZrZBaN</a>
</footer>
<script>
let pollInterval=null;
function el(id){return document.getElementById(id)}
function setNum(id,val){const node=el(id);const prev=parseInt(node.textContent.replace(/,/g,''))||0;if(val!==prev){node.style.transform='scale(1.15)';setTimeout(()=>{node.style.transform=''},130)}node.textContent=val.toLocaleString();}
function startSpam(){const uid=el('uidInput').value.trim();if(!uid||!/^\d+$/.test(uid)){el('uidInput').style.borderColor='var(--blood-bright)';el('uidInput').style.boxShadow='0 0 0 3px rgba(192,0,15,.4)';setTimeout(()=>{el('uidInput').style.borderColor='';el('uidInput').style.boxShadow=''},900);return;}
fetch('/api/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({uid})}).then(r=>r.json()).then(d=>{if(d.ok){el('targetDisplay').style.display='block';el('targetUID').textContent=uid;el('statusText').textContent='نشط — يستهدف UID: '+uid;if(!pollInterval)pollInterval=setInterval(pollStats,1000);}}).catch(()=>{});}
function stopSpam(){fetch('/api/stop',{method:'POST'}).then(r=>r.json()).then(()=>{el('statusText').textContent='موقف — أدخل UID جديد للمتابعة';clearInterval(pollInterval);pollInterval=null;}).catch(()=>{});}
function pollStats(){fetch('/api/stats').then(r=>r.json()).then(d=>{setNum('statConnected',d.connected||0);setNum('statFailed',d.failed||0);setNum('statSent',d.sent||0);setNum('statTotalFail',d.total_fail||0);renderFails(d.failed_accounts||[]);}).catch(()=>{});}
function renderFails(list){const ul=el('failList');if(!list.length){ul.innerHTML='<li class="empty-state">لا توجد حسابات فاشلة بعد</li>';return;}ul.innerHTML=list.map(f=>`<li class="fail-item"><span class="fail-dot"></span><span class="fail-uid">${f.uid}</span><span class="fail-reason">${f.reason}</span><span class="fail-badge">فشل</span></li>`).join('');}
pollStats();setInterval(pollStats,1500);
</script>
</body>
</html>"""


def start_flask_server(port=3197):
    if not FLASK_AVAILABLE:
        print(f"{RED}[✕] Flask غير مثبت. تشغيل: pip install flask{RS}")
        return
    os.environ['FLASK_ENV'] = 'production'
    os.environ['FLASK_SKIP_DOTENV'] = '1'
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'REDA_squad_key'
    app.config['PROPAGATE_EXCEPTIONS'] = False

    @app.route('/')
    def dashboard():
        return render_template_string(DASHBOARD_HTML)

    @app.route('/api/stats')
    def api_stats():
        with _U._stats_lock:
            data = dict(_U._stats)
            data['failed_accounts'] = list(_U._failed_accounts[:50])
            data['target_uid'] = _U.TARGET_UID
        return jsonify(data)

    @app.route('/api/start', methods=['POST'])
    def api_start():
        body = request.get_json(silent=True) or {}
        uid  = str(body.get('uid', '')).strip()
        if not uid or not uid.isdigit():
            return jsonify({'ok': False, 'error': 'invalid uid'})
        _U.TARGET_UID = uid
        print(f"\n{GOLD}{'═'*58}{RS}")
        print(f"{GREEN}{BOLD}🚀 [WEB] STARTING V-BADGE SPAM ➔ TARGET: {CYAN}{uid}{RS}")
        print(f"{GOLD}{'═'*58}{RS}\n")
        return jsonify({'ok': True, 'uid': uid})

    @app.route('/api/stop', methods=['POST'])
    def api_stop():
        _U.TARGET_UID = None
        print(f"\n{GOLD}[⏹] V-Badge spam stopped via web dashboard.{RS}\n")
        return jsonify({'ok': True})

    class _SiLeNtHaNdLeR(logging.Handler):
        def emit(self, record): pass

    for _lg in ('werkzeug', 'flask', 'flask.app', 'flask.serving', 'urllib3'):
        _l = logging.getLogger(_lg)
        _l.setLevel(logging.CRITICAL)
        _l.propagate = False
        _l.handlers  = []
        _l.addHandler(_SiLeNtHaNdLeR())

    def run():
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False, use_debugger=False)

    t = Thread(target=run, daemon=True)
    t.start()
    return port
