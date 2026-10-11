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
        create_api_key, list_api_keys, revoke_api_key,
        create_user, authenticate_user, recover_password, is_registration_allowed,
        toggle_registration, count_users, get_setting, set_setting
    )
    from .schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse,
        ApiKeyCreateRequest, ApiKeyItem,
        RegisterRequest, LoginRequest, RecoveryRequest, ToggleRegistrationRequest
    )
    from .whatsapp import SessionManager
except ImportError:
    import config
    from database import (
        init_db, list_sessions, get_session, delete_session,
        list_messages, save_webhook, list_webhooks, delete_webhook, validate_key,
        create_api_key, list_api_keys, revoke_api_key,
        create_user, authenticate_user, recover_password, is_registration_allowed,
        toggle_registration, count_users, get_setting, set_setting
    )
    from schemas import (
        StandardResponse, StartSessionRequest, SessionResponse,
        QRCodeResponse, SendTextMessageRequest, MessageItem,
        WebhookCreateRequest, WebhookResponse,
        ApiKeyCreateRequest, ApiKeyItem,
        RegisterRequest, LoginRequest, RecoveryRequest, ToggleRegistrationRequest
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
    logger.info("PyWAGate base de données initialisée.")
    yield
    for sess in list(session_mgr.sessions.values()):
        await sess.stop()
    logger.info("PyWAGate arrêté.")

app = FastAPI(
    title="PyWAGate - WhatsApp API Gateway",
    description="Passerelle WhatsApp en Python avec inscription, récupération de compte et clés API.",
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

    if not config.API_KEY and not config.ADMIN_PASSWORD and len(list_api_keys()) == 0 and count_users() == 0:
        return True

    if validate_key(key):
        return True

    raise HTTPException(
        status_code=401,
        detail="Clé API ou session invalide. Ajoutez l'en-tête 'X-API-Key: votre_clé'."
    )

# --- Interactive Web Dashboard ---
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
                --danger: #ff5252;
                --warning: #ffb703;
            }
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 20px; }
            .container { max-width: 1050px; margin: 0 auto; }
            header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 15px; margin-bottom: 25px; flex-wrap: wrap; gap: 10px; }
            h1 { margin: 0; color: var(--primary); font-size: 24px; display: flex; align-items: center; gap: 10px; }
            .badge { background: #233138; padding: 4px 10px; border-radius: 12px; font-size: 12px; color: var(--primary); border: 1px solid var(--primary); }
            .badge-danger { color: var(--danger); border-color: var(--danger); background: #331f24; }
            .badge-warning { color: var(--warning); border-color: var(--warning); background: #332b1f; }
            .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
            @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
            .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 20px; margin-bottom: 20px; }
            h2 { font-size: 18px; margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
            input, textarea, button, select { width: 100%; box-sizing: border-box; padding: 10px; border-radius: 6px; border: 1px solid var(--border); background: #111b21; color: #fff; margin-bottom: 10px; font-size: 14px; }
            button { background: var(--primary); color: #000; font-weight: 600; cursor: pointer; border: none; transition: 0.2s; }
            button:hover { background: #1ebd5b; }
            button.danger { background: var(--danger); color: #fff; }
            button.danger:hover { background: #e04848; }
            button.outline { background: transparent; color: var(--muted); border: 1px solid var(--border); }
            button.outline:hover { background: #111b21; color: #fff; }
            button:disabled { opacity: 0.4; cursor: not-allowed; }
            .qr-box { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 220px; background: #111b21; border-radius: 8px; border: 1px dashed var(--border); }
            .logs { max-height: 220px; overflow-y: auto; background: #111b21; padding: 10px; font-family: monospace; font-size: 12px; border-radius: 6px; color: #aebac1; }
            .nav-links a { color: var(--primary); text-decoration: none; margin-left: 15px; font-size: 14px; }
            .key-pill { background: #111b21; padding: 10px 14px; border-radius: 6px; border: 1px solid var(--primary); font-family: monospace; color: var(--primary); display: flex; justify-content: space-between; align-items: center; word-break: break-all; margin-top: 10px; }
            .copy-btn { width: auto; padding: 5px 12px; font-size: 12px; margin: 0 0 0 10px; }
            pre { background: #111b21; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 12px; color: #58a6ff; }
            table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }
            th, td { text-align: left; padding: 8px; border-bottom: 1px solid var(--border); }
            th { color: var(--muted); }

            /* Auth Screen Tabs & Cards */
            #authSection { max-width: 440px; margin: 60px auto; }
            .auth-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
            .auth-tabs { display: flex; border-bottom: 1px solid var(--border); margin-bottom: 20px; }
            .auth-tab { flex: 1; text-align: center; padding: 10px; cursor: pointer; color: var(--muted); font-size: 14px; font-weight: 500; border-bottom: 2px solid transparent; }
            .auth-tab.active { color: var(--primary); border-bottom-color: var(--primary); font-weight: 600; }
            .auth-link { color: var(--primary); cursor: pointer; text-decoration: underline; font-size: 13px; }
            .banner { padding: 10px; border-radius: 6px; font-size: 13px; margin-bottom: 15px; text-align: center; }
            .banner-error { background: #331f24; color: var(--danger); border: 1px solid var(--danger); }
            .banner-success { background: #1a3326; color: var(--primary); border: 1px solid var(--primary); }
            .banner-warning { background: #332b1f; color: var(--warning); border: 1px solid var(--warning); }
        </style>
    </head>
    <body>
        <!-- 1. Authentication Portal (Connexion / Inscription / Récupération) -->
        <div id="authSection" style="display: none;">
            <div class="auth-card">
                <div style="text-align: center; margin-bottom: 15px;">
                    <span style="font-size: 38px;">⚡</span>
                    <h2 style="border: none; margin: 5px 0; color: var(--primary);">PyWAGate</h2>
                    <p style="color: var(--muted); font-size: 13px; margin: 0;">Passerelle API WhatsApp & Messagerie</p>
                </div>

                <div class="auth-tabs">
                    <div class="auth-tab active" id="tabLogin" onclick="switchAuthTab('login')">Connexion</div>
                    <div class="auth-tab" id="tabRegister" onclick="switchAuthTab('register')">Créer un compte</div>
                    <div class="auth-tab" id="tabRecover" onclick="switchAuthTab('recover')">Récupération</div>
                </div>

                <div id="authAlert" style="display: none;"></div>

                <!-- Formulaire 1: Connexion -->
                <div id="formLogin">
                    <input type="text" id="loginUsername" placeholder="Nom d'utilisateur ou Clé API">
                    <input type="password" id="loginPassword" placeholder="Mot de passe (optionnel si clé)" onkeypress="if(event.key==='Enter') submitLogin()">
                    <button onclick="submitLogin()" style="padding: 12px;">Se connecter</button>
                    <div style="display: flex; justify-content: space-between; margin-top: 15px; font-size: 13px;">
                        <span class="auth-link" onclick="switchAuthTab('recover')">Mot de passe oublié ?</span>
                        <span class="auth-link" onclick="switchAuthTab('register')">Créer un compte →</span>
                    </div>
                </div>

                <!-- Formulaire 2: Création de compte -->
                <div id="formRegister" style="display: none;">
                    <div id="regClosedNotice" class="banner banner-warning" style="display: none;">
                        🔒 Les nouvelles inscriptions sont actuellement fermées par l'administrateur.
                    </div>
                    <input type="text" id="regUsername" placeholder="Nom d'utilisateur (min 3 caractères)">
                    <input type="email" id="regEmail" placeholder="Adresse email (optionnel)">
                    <input type="password" id="regPassword" placeholder="Mot de passe (min 4 caractères)" onkeypress="if(event.key==='Enter') submitRegister()">
                    <button id="btnRegister" onclick="submitRegister()" style="padding: 12px;">Créer mon compte administrateur</button>
                    <div style="text-align: center; margin-top: 15px; font-size: 13px;">
                        <span class="auth-link" onclick="switchAuthTab('login')">← Déjà un compte ? Se connecter</span>
                    </div>
                </div>

                <!-- Formulaire 3: Récupération de compte -->
                <div id="formRecover" style="display: none;">
                    <p style="font-size: 12px; color: var(--muted); margin-top: 0;">
                        Utilisez la <b>Clé de Récupération (REC-XXXX-...)</b> reçue lors de votre inscription pour réinitialiser votre accès.
                    </p>
                    <input type="text" id="recIdentifier" placeholder="Nom d'utilisateur ou Email">
                    <input type="text" id="recKey" placeholder="Clé de récupération (ex: REC-A1B2-C3D4-...)">
                    <input type="password" id="recNewPassword" placeholder="Nouveau mot de passe" onkeypress="if(event.key==='Enter') submitRecovery()">
                    <button onclick="submitRecovery()" style="padding: 12px;">Réinitialiser mon mot de passe</button>
                    <div style="text-align: center; margin-top: 15px; font-size: 13px;">
                        <span class="auth-link" onclick="switchAuthTab('login')">← Retour à la connexion</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- 2. Modal Succès Création Compte (Affichage Clé de Récupération) -->
        <div id="recoveryModal" style="display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.85); z-index: 999; display: none; align-items: center; justify-content: center; padding: 20px;">
            <div class="card" style="max-width: 500px; width: 100%; text-align: center; border-color: var(--primary);">
                <span style="font-size: 40px;">🎉</span>
                <h2 style="border: none; color: var(--primary); margin: 10px 0;">Compte créé avec succès !</h2>
                <p style="font-size: 13px; color: #fff;">
                    Voici votre <b>Clé de Récupération Unique</b>. Conservez-la précieusement ! Elle est indispensable pour réinitialiser votre mot de passe si vous l'oubliez :
                </p>
                <div class="key-pill" id="modalRecoveryKeyDisplay">
                    <span id="modalRecoveryKeyText" style="font-weight: bold; font-size: 15px;">REC-XXXX</span>
                    <button class="copy-btn" onclick="copyRecoveryKey()">Copier</button>
                </div>
                <button onclick="closeRecoveryModalAndEnter()" style="margin-top: 20px; padding: 12px;">J'ai bien noté ma clé → Accéder au Dashboard</button>
            </div>
        </div>

        <!-- 3. Dashboard Principal (Une fois connecté) -->
        <div id="dashboardSection" class="container" style="display: none;">
            <header>
                <h1>PyWAGate <span>⚡ WhatsApp Gateway</span></h1>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span class="badge" id="userBadge">Connecté</span>
                    <span class="nav-links"><a href="/docs" target="_blank">Swagger Docs →</a></span>
                    <button class="outline" style="width: auto; padding: 4px 10px; font-size: 12px; margin: 0 0 0 10px;" onclick="doLogout()">Déconnexion 🚪</button>
                </div>
            </header>

            <div class="grid">
                <!-- Session WhatsApp & QR Code -->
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

                <h3 style="font-size: 14px; margin-top: 25px; color: var(--muted);">Exemple d'intégration dans vos applications externes :</h3>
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

            <!-- Paramètres de Sécurité & Toggle Inscriptions -->
            <div class="card">
                <h2>4. ⚙️ Contrôle des Inscriptions & Sécurité</h2>
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px;">
                    <div>
                        <div style="font-weight: 600; font-size: 15px;">Autoriser les nouvelles inscriptions</div>
                        <div style="font-size: 13px; color: var(--muted); margin-top: 4px;">
                            Désactivez cette option pour empêcher toute autre personne de créer un compte sur votre passerelle.
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span id="regStatusBadge" class="badge">Actif</span>
                        <button id="btnToggleReg" style="width: auto; padding: 8px 16px;" onclick="toggleRegistrationState()">
                            Désactiver les inscriptions
                        </button>
                    </div>
                </div>
            </div>

            <!-- Messages Log -->
            <div class="card">
                <h2>5. Historique des messages</h2>
                <div class="logs" id="messagesList">Chargement des messages...</div>
            </div>
        </div>

        <script>
            let statusPoller = null;
            let currentRegAllowed = true;

            function getAuthKey() { return localStorage.getItem('pywa_auth_key') || ''; }
            function setAuthKey(k) { localStorage.setItem('pywa_auth_key', k); }
            function getAuthHeaders() {
                const k = getAuthKey();
                const h = {'Content-Type': 'application/json'};
                if (k) h['X-API-Key'] = k;
                return h;
            }

            function showAlert(msg, type='error') {
                const el = document.getElementById('authAlert');
                el.className = 'banner banner-' + (type === 'error' ? 'error' : (type === 'success' ? 'success' : 'warning'));
                el.innerText = msg;
                el.style.display = 'block';
            }

            function hideAlert() {
                document.getElementById('authAlert').style.display = 'none';
            }

            function switchAuthTab(tab) {
                hideAlert();
                document.getElementById('tabLogin').classList.toggle('active', tab === 'login');
                document.getElementById('tabRegister').classList.toggle('active', tab === 'register');
                document.getElementById('tabRecover').classList.toggle('active', tab === 'recover');

                document.getElementById('formLogin').style.display = tab === 'login' ? 'block' : 'none';
                document.getElementById('formRegister').style.display = tab === 'register' ? 'block' : 'none';
                document.getElementById('formRecover').style.display = tab === 'recover' ? 'block' : 'none';

                if (tab === 'register') {
                    checkRegistrationStatus();
                }
            }

            async function checkRegistrationStatus() {
                try {
                    const res = await fetch('/api/auth/status');
                    if (res.ok) {
                        const data = await res.json();
                        currentRegAllowed = data.registration_allowed;
                        const notice = document.getElementById('regClosedNotice');
                        const btn = document.getElementById('btnRegister');
                        if (!currentRegAllowed) {
                            notice.style.display = 'block';
                            btn.disabled = true;
                            btn.innerText = 'Inscriptions fermées';
                        } else {
                            notice.style.display = 'none';
                            btn.disabled = false;
                            btn.innerText = 'Créer mon compte administrateur';
                        }
                    }
                } catch(e) {}
            }

            async function submitLogin() {
                hideAlert();
                const u = document.getElementById('loginUsername').value.trim();
                const p = document.getElementById('loginPassword').value.trim();
                if (!u) { showAlert('Veuillez renseigner un nom d utilisateur ou une clé.'); return; }

                try {
                    const res = await fetch('/api/auth/login', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({username: u, password: p})
                    });
                    const data = await res.json();
                    if (res.ok && data.success) {
                        setAuthKey(data.data.token);
                        localStorage.setItem('pywa_user', data.data.username);
                        showDashboard();
                    } else {
                        showAlert(data.detail || data.message || 'Identifiants invalides');
                    }
                } catch(e) {
                    showAlert('Erreur de connexion au serveur');
                }
            }

            async function submitRegister() {
                hideAlert();
                const u = document.getElementById('regUsername').value.trim();
                const e = document.getElementById('regEmail').value.trim();
                const p = document.getElementById('regPassword').value.trim();

                if (!u || u.length < 3) { showAlert('Nom d utilisateur requis (min 3 caractères)'); return; }
                if (!p || p.length < 4) { showAlert('Mot de passe requis (min 4 caractères)'); return; }

                try {
                    const res = await fetch('/api/auth/register', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({username: u, email: e, password: p})
                    });
                    const data = await res.json();
                    if (res.ok && data.success) {
                        setAuthKey(data.data.token);
                        localStorage.setItem('pywa_user', data.data.username);
                        // Afficher le modal avec la clé de récupération
                        document.getElementById('modalRecoveryKeyText').innerText = data.data.recovery_key;
                        document.getElementById('recoveryModal').style.display = 'flex';
                    } else {
                        showAlert(data.detail || data.message || 'Erreur lors de l inscription');
                    }
                } catch(err) {
                    showAlert('Erreur lors de la création du compte');
                }
            }

            function copyRecoveryKey() {
                const k = document.getElementById('modalRecoveryKeyText').innerText;
                navigator.clipboard.writeText(k);
                alert('Clé de récupération copiée dans le presse-papier ! Conservez-la en lieu sûr.');
            }

            function closeRecoveryModalAndEnter() {
                document.getElementById('recoveryModal').style.display = 'none';
                showDashboard();
            }

            async function submitRecovery() {
                hideAlert();
                const id = document.getElementById('recIdentifier').value.trim();
                const key = document.getElementById('recKey').value.trim();
                const newP = document.getElementById('recNewPassword').value.trim();

                if (!id || !key || !newP) { showAlert('Tous les champs sont requis pour la récupération.'); return; }

                try {
                    const res = await fetch('/api/auth/recover', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({identifier: id, recovery_key: key, new_password: newP})
                    });
                    const data = await res.json();
                    if (res.ok && data.success) {
                        showAlert('Mot de passe réinitialisé ! Vous pouvez vous connecter.', 'success');
                        setTimeout(() => switchAuthTab('login'), 1500);
                    } else {
                        showAlert(data.detail || data.message || 'Clé de récupération invalide');
                    }
                } catch(e) {
                    showAlert('Erreur de réinitialisation');
                }
            }

            async function checkLogin() {
                const k = getAuthKey();
                if (!k) {
                    showAuthScreen();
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
                        showAuthScreen();
                    }
                } catch(e) {
                    showDashboard();
                }
            }

            function showAuthScreen() {
                document.getElementById('authSection').style.display = 'block';
                document.getElementById('dashboardSection').style.display = 'none';
                switchAuthTab('login');
            }

            function showDashboard() {
                document.getElementById('authSection').style.display = 'none';
                document.getElementById('dashboardSection').style.display = 'block';
                const user = localStorage.getItem('pywa_user') || 'Admin';
                document.getElementById('userBadge').innerText = '👤 ' + user;
                checkStatus();
                loadMessages();
                loadKeys();
                fetchSettings();
            }

            function doLogout() {
                localStorage.removeItem('pywa_auth_key');
                localStorage.removeItem('pywa_user');
                if (statusPoller) clearInterval(statusPoller);
                showAuthScreen();
            }

            async function fetchSettings() {
                try {
                    const res = await fetch('/api/auth/status');
                    if (res.ok) {
                        const data = await res.json();
                        currentRegAllowed = data.registration_allowed;
                        updateSettingsUI();
                    }
                } catch(e) {}
            }

            function updateSettingsUI() {
                const badge = document.getElementById('regStatusBadge');
                const btn = document.getElementById('btnToggleReg');
                if (currentRegAllowed) {
                    badge.className = 'badge';
                    badge.innerText = 'Inscriptions Ouvertes';
                    btn.className = 'danger';
                    btn.innerText = 'Désactiver les inscriptions';
                } else {
                    badge.className = 'badge badge-danger';
                    badge.innerText = 'Inscriptions Fermées';
                    btn.className = '';
                    btn.innerText = 'Activer les inscriptions';
                }
            }

            async function toggleRegistrationState() {
                const newState = !currentRegAllowed;
                try {
                    const res = await fetch('/api/settings/toggle-registration', {
                        method: 'POST',
                        headers: getAuthHeaders(),
                        body: JSON.stringify({allow: newState})
                    });
                    if (res.ok) {
                        currentRegAllowed = newState;
                        updateSettingsUI();
                        alert(newState ? 'Inscriptions désormais autorisées.' : 'Inscriptions désormais fermées aux nouveaux utilisateurs.');
                    } else {
                        alert('Erreur lors du changement du paramètre');
                    }
                } catch(e) {
                    alert('Erreur réseau');
                }
            }

            // --- WhatsApp & Messages Logic ---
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
                } catch(e) {}
                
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
                } catch(e) {}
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

# Auth verification & Account Management Endpoints
@app.get("/api/auth/status")
def auth_status():
    return {
        "registration_allowed": is_registration_allowed(),
        "has_users": count_users() > 0
    }

@app.post("/api/auth/register", response_model=StandardResponse)
def register_endpoint(req: RegisterRequest):
    # Si des utilisateurs existent déjà et que l'inscription est désactivée, interdire
    if count_users() > 0 and not is_registration_allowed():
        raise HTTPException(status_code=403, detail="Les inscriptions sont actuellement fermées par l'administrateur.")
    
    try:
        user = create_user(req.username, req.password, req.email or "")
        return StandardResponse(
            success=True,
            message="Compte créé avec succès",
            data={
                "username": user["username"],
                "recovery_key": user["recovery_key"],
                "token": user["recovery_key"]
            }
        )
    except Exception as e:
        logger.error(f"Erreur d'inscription: {e}")
        raise HTTPException(status_code=400, detail="Ce nom d'utilisateur ou email est déjà utilisé.")

@app.post("/api/auth/login", response_model=StandardResponse)
def login_endpoint(req: LoginRequest):
    # 1. Vérification par compte utilisateur (username + mot de passe)
    if req.password:
        user = authenticate_user(req.username, req.password)
        if user:
            return StandardResponse(
                success=True,
                message="Connexion réussie",
                data={"username": user["username"], "token": user.get("recovery_key") or req.username}
            )

    # 2. Vérification par Clé API maître ou mot de passe maître
    if validate_key(req.username) or (req.password and validate_key(req.password)):
        token = req.username if validate_key(req.username) else req.password
        return StandardResponse(
            success=True,
            message="Connexion maître réussie",
            data={"username": "Admin", "token": token}
        )

    raise HTTPException(status_code=401, detail="Identifiants ou mot de passe invalides.")

@app.post("/api/auth/recover", response_model=StandardResponse)
def recover_endpoint(req: RecoveryRequest):
    success = recover_password(req.identifier, req.recovery_key, req.new_password)
    if not success:
        raise HTTPException(status_code=400, detail="Identifiant ou clé de récupération invalide.")
    return StandardResponse(success=True, message="Mot de passe réinitialisé avec succès.")

@app.post("/api/auth/verify")
def verify_auth_endpoint(payload: dict):
    key = payload.get("key", "").strip()
    if validate_key(key):
        return {"valid": True, "message": "Authentification réussie"}
    raise HTTPException(status_code=401, detail="Clé API ou session invalide.")

# Settings Endpoints
@app.post("/api/settings/toggle-registration")
def toggle_reg_endpoint(req: ToggleRegistrationRequest, authorized: bool = Depends(verify_api_key)):
    toggle_registration(req.allow)
    return {"success": True, "registration_allowed": req.allow}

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
