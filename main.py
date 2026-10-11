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
        list_messages, save_webhook, list_webhooks, delete_webhook, validate_key,
        create_api_key, list_api_keys, revoke_api_key
    )
    from .schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse,
        ApiKeyCreateRequest, ApiKeyItem
    )
    from .whatsapp import SessionManager
except ImportError:
    import config
    from database import (
        init_db, list_sessions, get_session, delete_session,
        list_messages, save_webhook, list_webhooks, delete_webhook, validate_key,
        create_api_key, list_api_keys, revoke_api_key
    )
    from schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse,
        ApiKeyCreateRequest, ApiKeyItem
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
    logger.info("OpenWA base de données initialisée.")
    yield
    for sess in list(session_mgr.sessions.values()):
        await sess.stop()
    logger.info("OpenWA arrêté.")

app = FastAPI(
    title="PyWAGate - WhatsApp API Gateway",
    description="Passerelle API WhatsApp sécurisée en Python avec écran de connexion, gestionnaire de clés API et webhooks.",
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
    authorization: Optional[str] = Header(None, alias="Authorization"),
    api_key: Optional[str] = Query(None)
):
    key = x_api_key or api_key
    if not key and authorization:
        if authorization.startswith("Bearer "):
            key = authorization[7:].strip()
        else:
            key = authorization.strip()

    if not config.API_KEY and not config.ADMIN_PASSWORD and len(list_api_keys()) == 0:
        return True

    if validate_key(key):
        return True

    raise HTTPException(
        status_code=401,
        detail="Clé API invalide ou manquante. Ajoutez l'en-tête 'X-API-Key: votre_clé' ou 'Authorization: Bearer votre_clé'."
    )

# --- Interactive Web Dashboard with Login Screen ---
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>PyWAGate - WhatsApp Gateway</title>
        <style>
            :root {
                --primary: #25D366;
                --dark: #128C7E;
                --bg: #0b141a;
                --card: #1f2c34;
                --text: #e9edef;
                --muted: #8696a0;
                --border: #2a3942;
                --code-bg: #111b21;
            }
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 20px; }
            .container { max-width: 1050px; margin: 0 auto; }
            header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 15px; margin-bottom: 25px; flex-wrap: wrap; gap: 10px; }
            h1 { margin: 0; color: var(--primary); font-size: 24px; display: flex; align-items: center; gap: 10px; }
            .badge { background: #233138; padding: 4px 10px; border-radius: 12px; font-size: 12px; color: var(--primary); border: 1px solid var(--primary); }
            .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
            @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
            .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 20px; margin-bottom: 20px; }
            h2 { font-size: 18px; margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
            input, textarea, button, select { width: 100%; box-sizing: border-box; padding: 10px; border-radius: 6px; border: 1px solid var(--border); background: #111b21; color: #fff; margin-bottom: 10px; font-size: 14px; }
            button { background: var(--primary); color: #000; font-weight: 600; cursor: pointer; border: none; transition: 0.2s; }
            button:hover { background: #1ebd5b; }
            button.danger { background: #ff5252; color: #fff; }
            button.danger:hover { background: #e04848; }
            button.outline { background: transparent; color: var(--muted); border: 1px solid var(--border); }
            button.outline:hover { background: #111b21; color: #fff; }
            .qr-box { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 220px; background: #111b21; border-radius: 8px; border: 1px dashed var(--border); }
            .logs { max-height: 220px; overflow-y: auto; background: #111b21; padding: 10px; font-family: monospace; font-size: 12px; border-radius: 6px; color: #aebac1; }
            .nav-links a { color: var(--primary); text-decoration: none; margin-left: 15px; font-size: 14px; }
            .key-pill { background: #111b21; padding: 8px 12px; border-radius: 6px; border: 1px solid var(--primary); font-family: monospace; color: var(--primary); display: flex; justify-content: space-between; align-items: center; word-break: break-all; margin-top: 10px; }
            .copy-btn { width: auto; padding: 4px 10px; font-size: 12px; margin: 0 0 0 10px; }
            pre { background: #111b21; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 12px; color: #58a6ff; }
            table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }
            th, td { text-align: left; padding: 8px; border-bottom: 1px solid var(--border); }
            th { color: var(--muted); }

            /* Login Screen Styles */
            #loginSection { max-width: 420px; margin: 80px auto; }
            .login-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); text-align: center; }
            .login-icon { font-size: 42px; margin-bottom: 10px; }
        </style>
    </head>
    <body>
        <!-- 1. Login Screen (Affiché si non connecté) -->
        <div id="loginSection" style="display: none;">
            <div class="login-card">
                <div class="login-icon">🔐</div>
                <h2 style="border: none; margin-bottom: 5px; color: var(--primary);">PyWAGate</h2>
                <p style="color: var(--muted); font-size: 13px; margin-bottom: 25px;">
                    Entrez votre clé API administrateur ou mot de passe maître pour accéder au tableau de bord.
                </p>
                <input type="password" id="loginKeyInput" placeholder="Clé API ou mot de passe..." onkeypress="if(event.key === 'Enter') doLogin()">
                <button onclick="doLogin()" style="margin-top: 5px; padding: 12px;">Se connecter au Dashboard</button>
                <div id="loginError" style="margin-top: 12px; font-size: 13px; color: #ff5252; display: none;"></div>
            </div>
        </div>

        <!-- 2. Dashboard Principal (Affiché une fois connecté) -->
        <div id="dashboardSection" class="container" style="display: none;">
            <header>
                <h1>PyWAGate <span>⚡ WhatsApp Gateway</span></h1>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span class="badge">🔒 Connecté & Sécurisé</span>
                    <span class="nav-links"><a href="/docs" target="_blank">Docs Swagger →</a></span>
                    <button class="outline" style="width: auto; padding: 4px 10px; font-size: 12px; margin: 0 0 0 10px;" onclick="doLogout()">Déconnexion 🚪</button>
                </div>
            </header>

            <div class="grid">
                <!-- Session & QR Code -->
                <div class="card">
                    <h2>1. Session WhatsApp & QR Code</h2>
                    <input type="text" id="sessionId" value="default" placeholder="ID de session">
                    <button onclick="startSession()">Démarrer la session</button>
                    <div class="qr-box" id="qrContainer">
                        <span style="color: var(--muted);">Cliquez sur Démarrer pour vous connecter</span>
                    </div>
                </div>

                <!-- Message Tester -->
                <div class="card">
                    <h2>2. Envoyer un message WhatsApp</h2>
                    <input type="text" id="targetPhone" placeholder="Numéro avec indicatif (ex: 243979462270)">
                    <textarea id="messageText" rows="3" placeholder="Votre message texte..."></textarea>
                    <button onclick="sendMessage()">Envoyer le message</button>
                    <div id="sendResult" style="margin-top: 10px; font-size: 13px;"></div>
                </div>
            </div>

            <!-- API Keys Management -->
            <div class="card">
                <h2>3. 🔑 Générateur & Gestion des Clés API</h2>
                <p style="font-size: 13px; color: var(--muted); margin-top: 0;">
                    Générez des clés d'accès dédiées pour connecter vos applications mobiles, sites web ou bots à cette passerelle.
                </p>
                <div style="display: flex; gap: 10px;">
                    <input type="text" id="newKeyName" placeholder="Nom de l'application (ex: CRM, App Mobile, Bot IA)" style="margin-bottom: 0;">
                    <button onclick="generateApiKey()" style="width: 250px;">Générer la Clé API</button>
                </div>

                <div id="newKeyDisplay" style="display: none;"></div>

                <h3 style="font-size: 14px; margin-top: 20px; color: var(--muted);">Clés API actives :</h3>
                <div id="keysTableContainer">Chargement des clés...</div>

                <h3 style="font-size: 14px; margin-top: 25px; color: var(--muted);">Exemple d'appel depuis votre application externe :</h3>
                <pre><code># Exemple Python dans votre application externe :
import requests

URL = window.location.origin + "/api/messages/send"
headers = {
    "X-API-Key": "VOTRE_CLE_API",
    "Content-Type": "application/json"
}
payload = {
    "session_id": "default",
    "to": "243979462270",
    "message": "Bonjour depuis mon application !"
}
response = requests.post(URL, json=payload, headers=headers)
print(response.json())</code></pre>
            </div>

            <!-- Messages Log -->
            <div class="card">
                <h2>4. Historique des messages</h2>
                <div class="logs" id="messagesList">Chargement des messages...</div>
            </div>
        </div>

        <script>
            let statusPoller = null;

            // --- Authentication Flow ---
            function getAuthKey() {
                return localStorage.getItem('pywa_auth_key') || '';
            }

            function setAuthKey(k) {
                localStorage.setItem('pywa_auth_key', k);
            }

            function getAuthHeaders() {
                const k = getAuthKey();
                const h = {'Content-Type': 'application/json'};
                if (k) h['X-API-Key'] = k;
                return h;
            }

            async function checkLogin() {
                const k = getAuthKey();
                if (!k) {
                    showLoginScreen();
                    return;
                }

                try {
                    const res = await fetch('/api/auth/verify', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({key: k})
                    });
                    if (res.ok) {
                        showDashboard();
                    } else {
                        localStorage.removeItem('pywa_auth_key');
                        showLoginScreen();
                    }
                } catch(e) {
                    // Mode hors-ligne / erreur réseau
                    showDashboard();
                }
            }

            function showLoginScreen() {
                document.getElementById('loginSection').style.display = 'block';
                document.getElementById('dashboardSection').style.display = 'none';
            }

            function showDashboard() {
                document.getElementById('loginSection').style.display = 'none';
                document.getElementById('dashboardSection').style.display = 'block';
                checkStatus();
                loadMessages();
                loadKeys();
            }

            async function doLogin() {
                const k = document.getElementById('loginKeyInput').value.trim();
                const errDiv = document.getElementById('loginError');
                errDiv.style.display = 'none';

                if (!k) {
                    errDiv.innerText = 'Veuillez saisir votre clé ou mot de passe.';
                    errDiv.style.display = 'block';
                    return;
                }

                try {
                    const res = await fetch('/api/auth/verify', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({key: k})
                    });
                    if (res.ok) {
                        setAuthKey(k);
                        showDashboard();
                    } else {
                        const data = await res.json();
                        errDiv.innerText = data.detail || 'Clé API ou mot de passe invalide.';
                        errDiv.style.display = 'block';
                    }
                } catch(e) {
                    errDiv.innerText = 'Erreur de connexion au serveur.';
                    errDiv.style.display = 'block';
                }
            }

            function doLogout() {
                localStorage.removeItem('pywa_auth_key');
                if (statusPoller) clearInterval(statusPoller);
                showLoginScreen();
            }

            // --- Session & WhatsApp Logic ---
            async function startSession() {
                const id = document.getElementById('sessionId').value.trim() || 'default';
                const container = document.getElementById('qrContainer');
                container.innerHTML = '<span style="color:var(--muted)">⏳ Connexion aux serveurs WhatsApp en cours...</span>';
                
                try {
                    await fetch('/api/sessions/start', {
                        method: 'POST',
                        headers: getAuthHeaders(),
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
                    const res = await fetch(`/api/sessions/${id}/status`, { headers: getAuthHeaders() });
                    if (!res.ok) return;
                    const data = await res.json();
                    const container = document.getElementById('qrContainer');

                    if (data.status === 'CONNECTED') {
                        container.innerHTML = `<div style="text-align:center"><span style="color:var(--primary);font-size:20px;font-weight:bold;">✅ WhatsApp Connecté</span><p style="margin-top:5px;color:var(--muted)">Numéro: ${data.phone_number || 'OK'}</p></div>`;
                        if (statusPoller) clearInterval(statusPoller);
                    } else if (data.qr_code && data.qr_code.startsWith('data:image')) {
                        container.innerHTML = `<img src="${data.qr_code}" alt="Scanner le QR Code" style="width:200px;height:200px;border-radius:6px;"><p style="font-size:12px;color:var(--muted);margin-top:8px;">Scannez ce QR Code dans WhatsApp > Appareils connectés</p>`;
                    } else if (data.status === 'INITIALIZING') {
                        container.innerHTML = '<span style="color:var(--muted)">⏳ Récupération du QR code WhatsApp...</span>';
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

                if (!to || !msg) { alert('Veuillez remplir le numéro et le message'); return; }

                resDiv.innerHTML = 'Envoi en cours...';

                try {
                    const res = await fetch('/api/messages/send', {
                        method: 'POST',
                        headers: getAuthHeaders(),
                        body: JSON.stringify({session_id: id, to: to, message: msg})
                    });
                    const result = await res.json();
                    if (res.ok && result.success) {
                        resDiv.innerHTML = '<span style="color:var(--primary)">Message envoyé avec succès !</span>';
                        document.getElementById('messageText').value = '';
                        loadMessages();
                    } else {
                        resDiv.innerHTML = '<span style="color:#ff6b6b">Erreur (' + res.status + '): ' + (result.detail || result.message) + '</span>';
                    }
                } catch(e) {
                    resDiv.innerHTML = '<span style="color:#ff6b6b">Erreur de connexion</span>';
                }
            }

            async function generateApiKey() {
                const nameInput = document.getElementById('newKeyName');
                const name = nameInput.value.trim() || 'Mon Application';
                const display = document.getElementById('newKeyDisplay');

                const res = await fetch('/api/keys', {
                    method: 'POST',
                    headers: getAuthHeaders(),
                    body: JSON.stringify({name: name})
                });
                const data = await res.json();
                if (res.ok && data.success) {
                    nameInput.value = '';
                    const key = data.data.key;
                    display.style.display = 'block';
                    display.innerHTML = `
                        <div class="key-pill">
                            <span><b>${data.data.name}</b> : ${key}</span>
                            <button class="copy-btn" onclick="navigator.clipboard.writeText('${key}'); alert('Clé copiée dans le presse-papier !');">Copier</button>
                        </div>
                    `;
                    loadKeys();
                } else {
                    alert('Erreur: ' + (data.detail || data.message));
                }
            }

            async function loadKeys() {
                const res = await fetch('/api/keys', { headers: getAuthHeaders() });
                const container = document.getElementById('keysTableContainer');
                if (!res.ok) {
                    container.innerHTML = '<span style="color:var(--muted)">Authentification requise pour lister les clés.</span>';
                    return;
                }
                const keys = await res.json();
                if (keys.length === 0) {
                    container.innerHTML = '<span style="color:var(--muted)">Aucune clé API personnalisée générée pour le moment.</span>';
                    return;
                }
                container.innerHTML = `
                    <table>
                        <thead>
                            <tr><th>ID</th><th>Nom de l'application</th><th>Clé API</th><th>Créée le</th><th>Action</th></tr>
                        </thead>
                        <tbody>
                            ${keys.map(k => `
                                <tr>
                                    <td>${k.id}</td>
                                    <td><b>${k.name}</b></td>
                                    <td><code>${k.key.substring(0, 10)}...${k.key.substring(k.key.length - 4)}</code></td>
                                    <td>${k.created_at.substring(0, 10)}</td>
                                    <td><button class="danger" style="width:auto;padding:3px 8px;font-size:11px;" onclick="deleteKey(${k.id})">Révoquer</button></td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            }

            async function deleteKey(id) {
                if (!confirm('Voulez-vous vraiment révoquer cette clé API ?')) return;
                await fetch(`/api/keys/${id}`, { method: 'DELETE', headers: getAuthHeaders() });
                loadKeys();
            }

            async function loadMessages() {
                const res = await fetch('/api/messages', { headers: getAuthHeaders() });
                if (!res.ok) return;
                const list = await res.json();
                const el = document.getElementById('messagesList');
                if (!list || list.length === 0) {
                    el.innerHTML = 'Aucun message pour le moment.';
                    return;
                }
                el.innerHTML = list.map(m => `<div>[${m.created_at.substring(11, 19)}] <b>${m.direction === 'OUT' ? 'Vers ' + m.to_number : 'De ' + m.from_number}:</b> ${m.content} <i>(${m.status})</i></div>`).join('');
            }

            // Démarrage initial : Vérification de la connexion
            checkLogin();
            setInterval(() => { if (getAuthKey()) loadMessages(); }, 5000);
        </script>
    </body>
    </html>
    """

# --- REST Endpoints ---

@app.get("/health")
def health():
    return {"status": "ok", "service": "pywa-gateway", "database": "neon-postgres" if "postgres" in config.DATABASE_URL else "sqlite", "version": "1.0.0"}

# Auth verification endpoint for login screen
@app.post("/api/auth/verify")
def verify_auth_endpoint(payload: dict):
    key = payload.get("key", "").strip()
    if validate_key(key):
        return {"valid": True, "message": "Authentification réussie"}
    raise HTTPException(status_code=401, detail="Clé API ou mot de passe invalide")

# API Keys Endpoints
@app.post("/api/keys", response_model=StandardResponse)
def generate_key(req: ApiKeyCreateRequest, authorized: bool = Depends(verify_api_key)):
    item = create_api_key(req.name)
    return StandardResponse(success=True, message=f"Clé API '{req.name}' créée avec succès", data=item)

@app.get("/api/keys", response_model=List[ApiKeyItem])
def get_all_keys(authorized: bool = Depends(verify_api_key)):
    return list_api_keys()

@app.delete("/api/keys/{key_id}", response_model=StandardResponse)
def remove_key(key_id: int, authorized: bool = Depends(verify_api_key)):
    deleted = revoke_api_key(key_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Clé API non trouvée")
    return StandardResponse(success=True, message="Clé API révoquée avec succès")

# Sessions Endpoints
@app.post("/api/sessions/start", response_model=StandardResponse)
async def start_session(req: StartSessionRequest, background_tasks: BackgroundTasks, authorized: bool = Depends(verify_api_key)):
    session = await session_mgr.start_session(session_id=req.session_id, name=req.name or "WhatsApp")
    return StandardResponse(
        success=True,
        message=f"Session {req.session_id} démarrée",
        data={"session_id": session.session_id, "status": session.status}
    )

@app.get("/api/sessions", response_model=List[SessionResponse])
def get_all_sessions(authorized: bool = Depends(verify_api_key)):
    return session_mgr.list_sessions()

@app.get("/api/sessions/{session_id}/status")
def get_session_status(session_id: str, authorized: bool = Depends(verify_api_key)):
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
def get_session_qr(session_id: str, authorized: bool = Depends(verify_api_key)):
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
async def terminate_session(session_id: str, authorized: bool = Depends(verify_api_key)):
    await session_mgr.stop_session(session_id)
    delete_session(session_id)
    return StandardResponse(success=True, message=f"Session {session_id} supprimée")

# Messages Endpoints
@app.post("/api/messages/send", response_model=StandardResponse)
async def send_text_message(req: SendTextMessageRequest, authorized: bool = Depends(verify_api_key)):
    session = session_mgr.get_session(req.session_id)
    if not session:
        session = await session_mgr.start_session(req.session_id)
    
    res = await session.send_text(req.to, req.message)
    return StandardResponse(success=True, message="Message envoyé", data=res)

@app.get("/api/messages", response_model=List[MessageItem])
def get_messages_history(session_id: Optional[str] = None, limit: int = 50, authorized: bool = Depends(verify_api_key)):
    return list_messages(session_id=session_id, limit=limit)

# Webhooks Endpoints
@app.post("/api/webhooks", response_model=StandardResponse)
def create_webhook(req: WebhookCreateRequest, authorized: bool = Depends(verify_api_key)):
    wh_id = save_webhook(req.url, req.events or "*", req.secret)
    return StandardResponse(success=True, message="Webhook enregistré", data={"id": wh_id, "url": req.url})

@app.get("/api/webhooks", response_model=List[WebhookResponse])
def get_webhooks(authorized: bool = Depends(verify_api_key)):
    return list_webhooks()

@app.delete("/api/webhooks/{webhook_id}", response_model=StandardResponse)
def remove_webhook(webhook_id: int, authorized: bool = Depends(verify_api_key)):
    deleted = delete_webhook(webhook_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Webhook non trouvé")
    return StandardResponse(success=True, message="Webhook supprimé")

def run():
    """CLI runner entry point."""
    import uvicorn
    print(f"\n[+] Demarrage de PyWAGate sur http://{config.HOST}:{config.PORT}")
    print(f"[*] Swagger Docs sur http://localhost:{config.PORT}/docs\n")
    uvicorn.run(app, host=config.HOST, port=config.PORT)

if __name__ == "__main__":
    run()
