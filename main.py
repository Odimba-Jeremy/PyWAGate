import sys
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
if hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import hmac
import hashlib
import json
import logging
import asyncio
from contextlib import asynccontextmanager
from typing import Optional, List

from fastapi import FastAPI, HTTPException, Header, Query, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import httpx

try:
    from . import config
    from .database import (
        init_db, list_sessions, get_session, delete_session,
        list_messages, save_webhook, list_webhooks, delete_webhook, validate_key
    )
    from .schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse
    )
    from .whatsapp import SessionManager
except ImportError:
    import config
    from database import (
        init_db, list_sessions, get_session, delete_session,
        list_messages, save_webhook, list_webhooks, delete_webhook, validate_key
    )
    from schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse
    )
    from whatsapp import SessionManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("openwa.main")

# Async Webhook Dispatcher
async def dispatch_webhook(event: str, data: dict):
    webhooks = list_webhooks()
    if not webhooks:
        return
    payload = json.dumps({"event": event, "data": data}, separators=(",", ":"))
    async with httpx.AsyncClient(timeout=5.0) as client:
        for wh in webhooks:
            secret = wh.get("secret") or config.WEBHOOK_SECRET
            signature = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
            headers = {
                "Content-Type": "application/json",
                "X-OpenWA-Signature-256": signature,
                "X-OpenWA-Event": event
            }
            try:
                await client.post(wh["url"], content=payload, headers=headers)
            except Exception as e:
                logger.error(f"Failed to deliver webhook to {wh['url']}: {e}")

def on_session_event(event: str, data: dict):
    """Callback triggered by WhatsApp engine for events."""
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(dispatch_webhook(event, data))
    except RuntimeError:
        pass

session_mgr = SessionManager(on_event=on_session_event)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("OpenWA base de donnÃ©es SQLite initialisÃ©e.")
    yield
    for sess in list(session_mgr.sessions.values()):
        await sess.stop()
    logger.info("OpenWA arrÃªtÃ©.")

app = FastAPI(
    title="OpenWA - Python WhatsApp API Gateway",
    description="Lightweight monolithic WhatsApp Gateway with SQLite persistence.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def verify_api_key(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    api_key: Optional[str] = Query(None)
):
    key = x_api_key or api_key
    if not config.API_KEY:
        return True
    if key == config.API_KEY or validate_key(key):
        return True
    raise HTTPException(status_code=401, detail="ClÃ© API invalide ou manquante")

# --- Interactive Web Dashboard ---
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>OpenWA Python Gateway</title>
        <style>
            :root {
                --primary: #25D366;
                --dark: #128C7E;
                --bg: #0b141a;
                --card: #1f2c34;
                --text: #e9edef;
                --muted: #8696a0;
                --border: #2a3942;
            }
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 20px; }
            .container { max-width: 950px; margin: 0 auto; }
            header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 15px; margin-bottom: 25px; }
            h1 { margin: 0; color: var(--primary); font-size: 24px; display: flex; align-items: center; gap: 10px; }
            .badge { background: #233138; padding: 4px 10px; border-radius: 12px; font-size: 12px; color: var(--primary); border: 1px solid var(--primary); }
            .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
            @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
            .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 20px; }
            h2 { font-size: 18px; margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
            input, textarea, button { width: 100%; box-sizing: border-box; padding: 10px; border-radius: 6px; border: 1px solid var(--border); background: #111b21; color: #fff; margin-bottom: 10px; font-size: 14px; }
            button { background: var(--primary); color: #000; font-weight: 600; cursor: pointer; border: none; transition: 0.2s; }
            button:hover { background: #1ebd5b; }
            .qr-box { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 220px; background: #111b21; border-radius: 8px; border: 1px dashed var(--border); }
            .logs { max-height: 200px; overflow-y: auto; background: #111b21; padding: 10px; font-family: monospace; font-size: 12px; border-radius: 6px; color: #aebac1; }
            .nav-links a { color: var(--primary); text-decoration: none; margin-left: 15px; font-size: 14px; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>OpenWA <span>âš¡ Python Monolith</span></h1>
                <div>
                    <span class="badge">SQLite PersistÃ©</span>
                    <span class="nav-links"><a href="/docs" target="_blank">Documentation API Swagger â†’</a></span>
                </div>
            </header>

            <div class="grid">
                <!-- Session & QR Code -->
                <div class="card">
                    <h2>1. Session WhatsApp & QR Code</h2>
                    <input type="text" id="sessionId" value="default" placeholder="ID de session">
                    <button onclick="startSession()">DÃ©marrer la session</button>
                    <div class="qr-box" id="qrContainer">
                        <span style="color: var(--muted);">Cliquez sur DÃ©marrer pour vous connecter</span>
                    </div>
                </div>

                <!-- Message Tester -->
                <div class="card">
                    <h2>2. Envoyer un message</h2>
                    <input type="text" id="targetPhone" placeholder="NumÃ©ro (ex: 33612345678)">
                    <textarea id="messageText" rows="3" placeholder="Votre message texte..."></textarea>
                    <button onclick="sendMessage()">Envoyer le message WhatsApp</button>
                    <div id="sendResult" style="margin-top: 10px; font-size: 13px;"></div>
                </div>
            </div>

            <div class="card" style="margin-top: 20px;">
                <h2>3. Derniers messages</h2>
                <div class="logs" id="messagesList">Chargement des messages...</div>
            </div>
        </div>

        <script>
            let statusPoller = null;

            async function startSession() {
                const id = document.getElementById('sessionId').value.trim() || 'default';
                const container = document.getElementById('qrContainer');
                container.innerHTML = '<span style="color:var(--muted)">â³ Connexion aux serveurs WhatsApp en cours...</span>';
                
                try {
                    await fetch('/api/sessions/start', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({session_id: id, name: 'Principal'})
                    });
                } catch(e) {
                    console.error(e);
                }
                
                if (statusPoller) clearInterval(statusPoller);
                checkStatus();
                statusPoller = setInterval(checkStatus, 1500);
            }

            async function checkStatus() {
                const id = document.getElementById('sessionId').value.trim() || 'default';
                try {
                    const res = await fetch(`/api/sessions/${id}/status`);
                    if (!res.ok) return;
                    const data = await res.json();
                    const container = document.getElementById('qrContainer');

                    if (data.status === 'CONNECTED') {
                        container.innerHTML = `<div style="text-align:center"><span style="color:var(--primary);font-size:20px;font-weight:bold;">âœ… WhatsApp ConnectÃ©</span><p style="margin-top:5px;color:var(--muted)">NumÃ©ro: ${data.phone_number || 'OK'}</p></div>`;
                        if (statusPoller) clearInterval(statusPoller);
                    } else if (data.qr_code && data.qr_code.startsWith('data:image')) {
                        container.innerHTML = `<img src="${data.qr_code}" alt="Scanner le QR Code" style="width:200px;height:200px;border-radius:6px;"><p style="font-size:12px;color:var(--muted);margin-top:8px;">Scannez ce QR Code dans WhatsApp > Appareils connectÃ©s</p>`;
                    } else if (data.status === 'INITIALIZING') {
                        container.innerHTML = '<span style="color:var(--muted)">â³ RÃ©cupÃ©ration du QR code WhatsApp...</span>';
                    }
                } catch(e) {
                    console.error(e);
                }
                loadMessages();
            }

            async function sendMessage() {
                const id = document.getElementById('sessionId').value.trim() || 'default';
                const to = document.getElementById('targetPhone').value.trim();
                const msg = document.getElementById('messageText').value.trim();
                const resDiv = document.getElementById('sendResult');

                if (!to || !msg) { alert('Veuillez remplir le numÃ©ro et le message'); return; }

                resDiv.innerHTML = 'Envoi en cours...';
                const res = await fetch('/api/messages/send', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({session_id: id, to: to, message: msg})
                });
                const result = await res.json();
                if (result.success) {
                    resDiv.innerHTML = '<span style="color:var(--primary)">Message envoyÃ© avec succÃ¨s !</span>';
                    document.getElementById('messageText').value = '';
                    loadMessages();
                } else {
                    resDiv.innerHTML = '<span style="color:#ff6b6b">Erreur: ' + result.message + '</span>';
                }
            }

            async function loadMessages() {
                const res = await fetch('/api/messages');
                const list = await res.json();
                const el = document.getElementById('messagesList');
                if (!list || list.length === 0) {
                    el.innerHTML = 'Aucun message pour le moment.';
                    return;
                }
                el.innerHTML = list.map(m => `<div>[${m.created_at.substring(11, 19)}] <b>${m.direction === 'OUT' ? 'Vers ' + m.to_number : 'De ' + m.from_number}:</b> ${m.content} <i>(${m.status})</i></div>`).join('');
            }

            setInterval(loadMessages, 5000);
            checkStatus();
            loadMessages();
        </script>
    </body>
    </html>
    """

# --- REST Endpoints ---

@app.get("/health")
def health():
    return {"status": "ok", "service": "openwa-python", "database": "sqlite", "version": "1.0.0"}

@app.post("/api/sessions/start", response_model=StandardResponse)
async def start_session(req: StartSessionRequest, background_tasks: BackgroundTasks):
    session = await session_mgr.start_session(session_id=req.session_id, name=req.name or "WhatsApp")
    return StandardResponse(
        success=True,
        message=f"Session {req.session_id} dÃ©marrÃ©e",
        data={"session_id": session.session_id, "status": session.status}
    )

@app.get("/api/sessions", response_model=List[SessionResponse])
def get_all_sessions():
    return session_mgr.list_sessions()

@app.get("/api/sessions/{session_id}/status")
def get_session_status(session_id: str):
    sess = session_mgr.get_session(session_id)
    db_sess = get_session(session_id)
    if not db_sess and not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    
    status = sess.status if sess else db_sess["status"]
    if sess and sess.is_online:
        status = "CONNECTED"

    phone = sess.phone_number if (sess and sess.phone_number) else (db_sess.get("phone_number") if db_sess else None)
    qr = (sess.qr_code_img if sess else db_sess.get("qr_code")) if status != "CONNECTED" else None

    return {
        "session_id": session_id,
        "status": status,
        "phone_number": phone,
        "qr_code": qr
    }

@app.get("/api/sessions/{session_id}/qr", response_model=QRCodeResponse)
def get_session_qr(session_id: str):
    sess = session_mgr.get_session(session_id)
    db_sess = get_session(session_id)
    if not sess and not db_sess:
        raise HTTPException(status_code=404, detail="Session not found")
    
    status = sess.status if sess else db_sess["status"]
    if sess and sess.is_online:
        status = "CONNECTED"
    
    raw_qr = sess.qr_code_raw if sess else None
    img_qr = (sess.qr_code_img if sess else db_sess.get("qr_code")) if status != "CONNECTED" else None

    return QRCodeResponse(
        session_id=session_id,
        qr_code=raw_qr,
        qr_image=img_qr,
        status=status
    )

@app.delete("/api/sessions/{session_id}", response_model=StandardResponse)
async def terminate_session(session_id: str):
    await session_mgr.stop_session(session_id)
    delete_session(session_id)
    return StandardResponse(success=True, message=f"Session {session_id} supprimÃ©e")

@app.post("/api/messages/send", response_model=StandardResponse)
async def send_text_message(req: SendTextMessageRequest, authorized: bool = Depends(verify_api_key)):
    session = session_mgr.get_session(req.session_id)
    if not session:
        session = await session_mgr.start_session(req.session_id)
    
    res = await session.send_text(req.to, req.message)
    return StandardResponse(success=True, message="Message envoyÃ©", data=res)

@app.get("/api/messages", response_model=List[MessageItem])
def get_messages_history(session_id: Optional[str] = None, limit: int = 50):
    return list_messages(session_id=session_id, limit=limit)

@app.post("/api/webhooks", response_model=StandardResponse)
def create_webhook(req: WebhookCreateRequest, authorized: bool = Depends(verify_api_key)):
    wh_id = save_webhook(req.url, req.events or "*", req.secret)
    return StandardResponse(success=True, message="Webhook enregistrÃ©", data={"id": wh_id, "url": req.url})

@app.get("/api/webhooks", response_model=List[WebhookResponse])
def get_webhooks():
    return list_webhooks()

@app.delete("/api/webhooks/{webhook_id}", response_model=StandardResponse)
def remove_webhook(webhook_id: int, authorized: bool = Depends(verify_api_key)):
    deleted = delete_webhook(webhook_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Webhook non trouvÃ©")
    return StandardResponse(success=True, message="Webhook supprimÃ©")

def run():
    """CLI runner entry point."""
    import uvicorn
    print(f"\n[+] Demarrage d'OpenWA Python (SQLite Database) sur http://{config.HOST}:{config.PORT}")
    print(f"[*] Swagger Docs sur http://localhost:{config.PORT}/docs\n")
    uvicorn.run(app, host=config.HOST, port=config.PORT)

if __name__ == "__main__":
    run()

