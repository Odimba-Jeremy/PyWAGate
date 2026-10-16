# 📖 PyWAGate — Documentation Complète

<div align="center">

![PyWAGate](https://img.shields.io/badge/PyWAGate-⚡_WhatsApp_Gateway-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.143+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**Gateway WhatsApp API auto-hébergé, open source et sécurisé.**

*Envoyez et recevez des messages WhatsApp depuis n'importe quelle application via une API REST simple.*

[Démarrage rapide](#-démarrage-rapide) · [API Reference](#-api-reference) · [Déploiement](#-déploiement) · [Sécurité](#-sécurité)

</div>

---

## 📑 Table des matières

- [Présentation](#-présentation)
- [Architecture](#-architecture)
- [Prérequis](#-prérequis)
- [Démarrage rapide](#-démarrage-rapide)
- [Configuration](#-configuration)
- [Authentification & Sécurité](#-authentification--sécurité)
- [API Reference](#-api-reference)
  - [Authentification](#auth---authentification)
  - [Sessions WhatsApp](#sessions---gestion-whatsapp)
  - [Messages](#messages---envoi--historique)
  - [Clés API](#api-keys---gestion-des-clés)
  - [Paramètres](#settings---paramètres)
  - [Webhooks](#webhooks---notifications)
- [Dashboard Web](#-dashboard-web)
- [Déploiement](#-déploiement)
- [Exemples d'intégration](#-exemples-dintégration)
- [Dépannage](#-dépannage)
- [Licence](#-licence)

---

## 🎯 Présentation

**PyWAGate** (Python WhatsApp Gateway) est une passerelle API REST qui permet d'intégrer WhatsApp dans n'importe quelle application. Basé sur la librairie [neonize](https://github.com/krypton-byte/neonize) (protocole WhatsApp Web), il offre :

- ⚡ **API REST complète** — Envoi de messages, gestion de sessions, webhooks
- 📱 **Connexion QR Code** — Scannez et connectez WhatsApp en 10 secondes
- 🔑 **Système de clés API** — Générez des clés dédiées par application
- 🛡️ **Auth complète** — Inscription, connexion, récupération, verrouillage
- 🐘 **PostgreSQL** — Stockage fiable sur Neon.tech (gratuit)
- ☁️ **Déploiement cloud** — Prêt pour Render.com, Railway, VPS
- 📊 **Dashboard Web** — Interface intégrée pour tout gérer visuellement

### Pourquoi PyWAGate ?

| Fonctionnalité | PyWAGate | Solutions payantes |
|---|:---:|:---:|
| Coût | **Gratuit** | \$0.05+ / message |
| Open source | ✅ | ❌ |
| Auto-hébergé | ✅ | ❌ |
| Contrôle des données | ✅ Total | ❌ Cloud tiers |
| Clés API dédiées | ✅ | ⚠️ Limité |
| Dashboard intégré | ✅ | ⚠️ Payant |

---

## 🏗 Architecture

```
PyWAGate/
├── main.py          # Application FastAPI, routes, dashboard HTML
├── whatsapp.py      # Moteur WhatsApp (neonize), session manager
├── database.py      # ORM PostgreSQL/SQLite, CRUD, auth, settings
├── config.py        # Variables d'environnement
├── schemas.py       # Modèles Pydantic v2
├── requirements.txt # Dépendances Python
├── render.yaml      # Blueprint Render.com
├── Procfile         # Commande de démarrage PaaS
└── README.md        # Documentation
```

### Diagramme de flux

```
┌──────────────┐       HTTPS/REST        ┌──────────────┐
│  Votre App   │ ────────────────────────▸│   PyWAGate   │
│  (Client)    │◂────────────────────────── (FastAPI)    │
└──────────────┘    JSON + API Key        └──────┬───────┘
                                                 │
                                    ┌────────────┼────────────┐
                                    ▼            ▼            ▼
                              ┌──────────┐ ┌──────────┐ ┌──────────┐
                              │ WhatsApp │ │ Neon     │ │ Webhooks │
                              │  (QR)    │ │ Postgres │ │ (HTTP)   │
                              └──────────┘ └──────────┘ └──────────┘
```

### Stack technique

| Composant | Technologie |
|---|---|
| Framework | FastAPI 0.143+ |
| Serveur ASGI | Uvicorn |
| WhatsApp Engine | neonize (protocole WhatsApp Web) |
| Base de données | PostgreSQL (Neon.tech) / SQLite (fallback) |
| ORM | psycopg 3 (PostgreSQL) / sqlite3 |
| Validation | Pydantic v2 |
| HTTP Client | httpx |
| Auth | PBKDF2-SHA256 + clés API |

---

## 📋 Prérequis

- **Python** 3.10 ou supérieur
- **Un numéro WhatsApp** actif
- **PostgreSQL** (recommandé : [Neon.tech](https://neon.tech) — gratuit)
- **Git** (optionnel)

---

## 🚀 Démarrage rapide

### 1. Cloner le projet

```bash
git clone https://github.com/Odimba-Jeremy/PyWAGate.git
cd PyWAGate
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer l'environnement

Créez un fichier `.env` à la racine :

```env
# Base de données PostgreSQL (Neon.tech)
DATABASE_URL=postgresql://user:password@host/dbname?sslmode=require

# Clé API maître (générée aléatoirement)
OPENWA_API_KEY=votre_cle_secrete_ici

# Mot de passe administrateur
ADMIN_PASSWORD=votre_mot_de_passe_admin

# Secret webhook (optionnel)
OPENWA_WEBHOOK_SECRET=votre_secret_webhook

# Port (défaut: 3000)
PORT=3000
```

> **💡 Générer une clé aléatoire :**
> ```bash
> python -c "import secrets; print(secrets.token_hex(16))"
> ```

### 4. Lancer le serveur

```bash
uvicorn main:app --host 0.0.0.0 --port 3000
```

### 5. Ouvrir le Dashboard

Rendez-vous sur `http://localhost:3000` dans votre navigateur.

### 6. Créer un compte et connecter WhatsApp

1. **Créer un compte** sur l'écran de connexion
2. **Sauvegarder la clé de récupération** affichée (format `REC-XXXX-XXXX-XXXX-XXXX`)
3. **Démarrer une session** WhatsApp
4. **Scanner le QR Code** avec votre téléphone (WhatsApp → Appareils liés)
5. ✅ Prêt à envoyer des messages !

---

## ⚙️ Configuration

### Variables d'environnement

| Variable | Obligatoire | Défaut | Description |
|---|:---:|---|---|
| `DATABASE_URL` | ✅ | — | URL de connexion PostgreSQL |
| `OPENWA_API_KEY` | ✅ | — | Clé API maître (accès admin complet) |
| `ADMIN_PASSWORD` | ❌ | `admin` | Mot de passe de connexion admin |
| `OPENWA_WEBHOOK_SECRET` | ❌ | — | Secret pour signer les webhooks |
| `PORT` | ❌ | `3000` | Port du serveur HTTP |

### Base de données

PyWAGate supporte deux backends :

| Backend | Quand l'utiliser |
|---|---|
| **PostgreSQL** (Neon.tech) | Production — recommandé |
| **SQLite** | Développement local, tests |

Si `DATABASE_URL` est défini et commence par `postgresql://`, PostgreSQL est utilisé. Sinon, SQLite est utilisé automatiquement avec un fichier `pywagate.db`.

### Tables créées automatiquement

| Table | Description |
|---|---|
| `sessions` | État des sessions WhatsApp |
| `messages` | Historique des messages envoyés/reçus |
| `webhooks` | URLs de webhook enregistrées |
| `api_keys` | Clés API générées (`pwg_...`) |
| `users` | Comptes utilisateurs (hash + salt) |
| `settings` | Paramètres clé-valeur (ex: `allow_registration`) |

---

## 🔐 Authentification & Sécurité

### Méthodes d'authentification

PyWAGate supporte **3 méthodes** pour s'authentifier sur l'API :

#### 1. Header `X-API-Key`
```http
X-API-Key: pwg_votre_cle_api
```

#### 2. Header `Authorization: Bearer`
```http
Authorization: Bearer pwg_votre_cle_api
```

#### 3. Query parameter
```
GET /api/sessions?api_key=pwg_votre_cle_api
```

### Types de clés acceptées

| Type | Format | Priorité | Description |
|---|---|:---:|---|
| Clé maître | Définie dans `.env` | 1 | `OPENWA_API_KEY` — accès total |
| Mot de passe admin | Définie dans `.env` | 2 | `ADMIN_PASSWORD` — accès dashboard |
| Clé API générée | `pwg_` + 40 hex chars | 3 | Générée depuis le dashboard |
| Clé de récupération | `REC-XXXX-XXXX-XXXX-XXXX` | 4 | Pour récupérer un compte |

### Flux d'authentification

```
Requête entrante
    │
    ├── X-API-Key header ?
    ├── Authorization: Bearer header ?
    └── ?api_key= query param ?
            │
            ▼
    ┌─────────────────────┐
    │   validate_key()    │
    │                     │
    │  1. == OPENWA_API_KEY ? → ✅ Admin
    │  2. == ADMIN_PASSWORD ? → ✅ Admin
    │  3. Existe dans api_keys DB ? → ✅ OK
    │  4. == recovery_key d'un user ? → ✅ OK
    │  5. Aucun match → ❌ 401
    └─────────────────────┘
```

### Hashage des mots de passe

- Algorithme : **PBKDF2-SHA256**
- Salt : **16 bytes aléatoires** (unique par utilisateur)
- Itérations : **100 000**
- Stockage : `salt_hex:hash_hex`

### Contrôle des inscriptions

L'administrateur peut **désactiver les inscriptions** depuis le Dashboard. Quand désactivé :
- Les nouveaux comptes sont **rejetés** (HTTP 403)
- Les comptes existants fonctionnent normalement
- L'admin peut réactiver à tout moment
- Par défaut : **inscriptions fermées** si au moins 1 utilisateur existe

---

## 📡 API Reference

**Base URL :** `https://pywagate.onrender.com`

> Toutes les routes `/api/*` nécessitent une authentification sauf les routes `/api/auth/*`.

---

### Auth — Authentification

#### `POST /api/auth/register`

Créer un nouveau compte utilisateur.

**Corps de la requête :**
```json
{
  "username": "mon_user",
  "email": "user@example.com",
  "password": "mot_de_passe_securise"
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Compte créé avec succès",
  "recovery_key": "REC-A1B2-C3D4-E5F6-G7H8",
  "api_key": "pwg_abc123..."
}
```

**Erreurs :**
| Code | Raison |
|---|---|
| 403 | Inscriptions désactivées |
| 409 | Nom d'utilisateur ou email déjà pris |

> ⚠️ **Important** : Sauvegardez la `recovery_key` ! Elle est affichée **une seule fois** et permet de récupérer votre compte.

---

#### `POST /api/auth/login`

Se connecter à un compte existant.

**Corps de la requête :**
```json
{
  "username": "mon_user",
  "password": "mot_de_passe"
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Connexion réussie",
  "user": {
    "id": 1,
    "username": "mon_user",
    "email": "user@example.com",
    "role": "admin"
  },
  "api_key": "pwg_abc123..."
}
```

**Méthodes de connexion alternatives :**
- Utiliser une **clé API** comme `username` (laisser `password` vide)
- Utiliser le **ADMIN_PASSWORD** comme `username`

---

#### `POST /api/auth/recover`

Récupérer un compte avec la clé de récupération.

**Corps de la requête :**
```json
{
  "username": "mon_user",
  "recovery_key": "REC-A1B2-C3D4-E5F6-G7H8",
  "new_password": "nouveau_mot_de_passe"
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Mot de passe réinitialisé avec succès"
}
```

---

#### `GET /api/auth/verify`

Vérifier la validité d'une clé API.

**Headers :**
```http
X-API-Key: pwg_votre_cle
```

**Réponse (200) :**
```json
{
  "valid": true,
  "type": "api_key"
}
```

---

#### `GET /api/auth/status`

Vérifier le statut d'authentification et les infos du serveur.

**Réponse (200) :**
```json
{
  "authenticated": true,
  "server": "pywa-gateway",
  "version": "1.0.0"
}
```

---

### Sessions — Gestion WhatsApp

#### `GET /api/sessions` 🔒

Lister toutes les sessions WhatsApp.

**Réponse (200) :**
```json
{
  "sessions": [
    {
      "id": "default",
      "status": "CONNECTED",
      "phone": "243979462270",
      "name": "Jeremy"
    }
  ]
}
```

---

#### `POST /api/sessions/start` 🔒

Démarrer une nouvelle session WhatsApp.

**Corps de la requête :**
```json
{
  "session_id": "default"
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Session démarrée",
  "session_id": "default"
}
```

---

#### `GET /api/sessions/{session_id}/qr` 🔒

Obtenir le QR Code pour connecter WhatsApp.

**Réponse (200) :**
```json
{
  "qr": "data:image/png;base64,iVBOR...",
  "status": "SCAN_QR"
}
```

---

#### `DELETE /api/sessions/{session_id}` 🔒

Arrêter et supprimer une session WhatsApp.

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Session supprimée"
}
```

---

### Messages — Envoi & Historique

#### `POST /api/messages/send` 🔒

Envoyer un message WhatsApp.

**Corps de la requête :**
```json
{
  "session_id": "default",
  "to": "243974336700",
  "message": "Bonjour depuis PyWAGate ! ⚡"
}
```

| Champ | Type | Obligatoire | Description |
|---|---|:---:|---|
| `session_id` | string | ❌ | ID de session (défaut: `default`) |
| `to` | string | ✅ | Numéro au format international (sans `+`) |
| `message` | string | ✅ | Contenu du message texte |

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Message envoyé",
  "data": {
    "id": "95ae2e7f-a018-4ae5-8c66-40f1fe99cf5f",
    "status": "SENT",
    "to": "243974336700"
  }
}
```

**Erreurs :**
| Code | Raison |
|---|---|
| 400 | Session non connectée ou numéro invalide |
| 401 | Clé API invalide |
| 500 | Erreur interne WhatsApp |

---

#### `GET /api/messages` 🔒

Récupérer l'historique des messages.

**Paramètres query :**
| Param | Type | Défaut | Description |
|---|---|---|---|
| `session_id` | string | `default` | Filtrer par session |
| `limit` | int | `50` | Nombre max de messages |
| `offset` | int | `0` | Pagination |

**Réponse (200) :**
```json
{
  "messages": [
    {
      "id": "95ae2e7f-...",
      "session_id": "default",
      "to": "243974336700",
      "message": "Bonjour depuis PyWAGate !",
      "status": "SENT",
      "created_at": "2026-10-11T17:35:00Z"
    }
  ],
  "total": 42
}
```

---

### API Keys — Gestion des clés

#### `POST /api/keys/create` 🔒

Générer une nouvelle clé API.

**Corps de la requête :**
```json
{
  "name": "Mon App Mobile"
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "api_key": "pwg_1630b943bada2e5e7d197bb541118333aa67bf0b",
  "name": "Mon App Mobile"
}
```

---

#### `GET /api/keys` 🔒

Lister toutes les clés API.

**Réponse (200) :**
```json
{
  "keys": [
    {
      "id": 1,
      "name": "Mon App Mobile",
      "key": "pwg_1630...f0b",
      "created_at": "2026-10-11T15:30:00Z",
      "active": true
    }
  ]
}
```

---

#### `DELETE /api/keys/{key_id}` 🔒

Révoquer une clé API.

**Réponse (200) :**
```json
{
  "success": true,
  "message": "Clé API révoquée"
}
```

---

### Settings — Paramètres

#### `GET /api/settings/registration-status`

Vérifier si les inscriptions sont ouvertes.

**Réponse (200) :**
```json
{
  "allowed": false,
  "user_count": 1
}
```

---

#### `POST /api/settings/toggle-registration` 🔒

Activer/désactiver les inscriptions.

**Corps de la requête :**
```json
{
  "enabled": true
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "registration_allowed": true
}
```

---

### Webhooks — Notifications

#### `POST /api/webhooks` 🔒

Enregistrer une URL de webhook.

**Corps de la requête :**
```json
{
  "url": "https://votre-app.com/webhook",
  "events": ["message.received", "message.sent", "session.connected"]
}
```

**Réponse (200) :**
```json
{
  "success": true,
  "webhook_id": "wh_abc123"
}
```

---

#### `GET /api/webhooks` 🔒

Lister les webhooks enregistrés.

---

#### `DELETE /api/webhooks/{webhook_id}` 🔒

Supprimer un webhook.

---

### Utilitaires

#### `GET /health`

Health check du service (pas d'auth requise).

**Réponse (200) :**
```json
{
  "status": "ok",
  "service": "pywa-gateway",
  "database": "neon-postgres",
  "version": "1.0.0"
}
```

#### `GET /`

Affiche le Dashboard Web (interface HTML).

---

## 🖥 Dashboard Web

PyWAGate inclut un **Dashboard Web complet** accessible à la racine du serveur.

### Écran de connexion

L'écran de connexion dispose de **3 onglets** :

| Onglet | Fonction |
|---|---|
| **Connexion** | Login avec username + password ou clé API |
| **Créer un compte** | Inscription (si autorisée par l'admin) |
| **Récupération** | Réinitialisation du mot de passe via clé de récupération |

### Sections du Dashboard

| Section | Description |
|---|---|
| 📱 **WhatsApp QR** | Démarrer une session et scanner le QR Code |
| 💬 **Testeur de messages** | Envoyer un message de test depuis l'interface |
| 🔑 **Clés API** | Générer, copier et révoquer des clés |
| 🔒 **Inscriptions** | Activer/désactiver les nouvelles inscriptions |
| 📊 **Historique** | Consulter les messages envoyés |
| 👤 **Utilisateur** | Badge utilisateur connecté + bouton déconnexion |

---

## ☁️ Déploiement

### Render.com (recommandé)

#### 1. Préparer le repo GitHub

Assurez-vous que tous les fichiers sont à la **racine** du repo :
```
main.py, database.py, whatsapp.py, config.py, schemas.py,
requirements.txt, render.yaml, Procfile
```

#### 2. Créer un Web Service sur Render

1. Allez sur [render.com](https://render.com) → **New** → **Web Service**
2. Connectez votre repo GitHub
3. Configurez :

| Paramètre | Valeur |
|---|---|
| **Runtime** | Python |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

#### 3. Variables d'environnement

Dans Render Dashboard → **Environment** :

```
DATABASE_URL = postgresql://...@neon.tech/neondb?sslmode=require
OPENWA_API_KEY = votre_cle_secrete
ADMIN_PASSWORD = votre_mot_de_passe
```

#### 4. Déployer

Render déploie automatiquement à chaque `git push`. URL : `https://votre-app.onrender.com`

### render.yaml (Blueprint)

```yaml
services:
  - type: web
    name: pywagate
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: DATABASE_URL
        sync: false
      - key: OPENWA_API_KEY
        sync: false
      - key: ADMIN_PASSWORD
        sync: false
```

### Railway / Heroku / VPS

```bash
# Procfile
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Docker (optionnel)

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 3000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]
```

---

## 💡 Exemples d'intégration

### Python

```python
import requests

API_URL = "https://pywagate.onrender.com"
API_KEY = "pwg_votre_cle_api"

headers = {"X-API-Key": API_KEY}

# Envoyer un message
response = requests.post(f"{API_URL}/api/messages/send",
    json={
        "to": "243974336700",
        "message": "Commande #1234 confirmée ✅"
    },
    headers=headers
)
print(response.json())
# → {"success": true, "data": {"id": "...", "status": "SENT"}}
```

### JavaScript / Node.js

```javascript
const API_URL = "https://pywagate.onrender.com";
const API_KEY = "pwg_votre_cle_api";

const response = await fetch(`${API_URL}/api/messages/send`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-API-Key": API_KEY,
  },
  body: JSON.stringify({
    to: "243974336700",
    message: "Votre livraison arrive dans 30 min 📦",
  }),
});

const data = await response.json();
console.log(data);
```

### cURL

```bash
curl -X POST https://pywagate.onrender.com/api/messages/send \
  -H "Content-Type: application/json" \
  -H "X-API-Key: pwg_votre_cle_api" \
  -d '{"to": "243974336700", "message": "Hello depuis cURL ! 🚀"}'
```

### PHP

```php
<?php
$url = "https://pywagate.onrender.com/api/messages/send";
$data = [
    "to" => "243974336700",
    "message" => "Notification depuis PHP ⚡"
];

$ch = curl_init($url);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    "Content-Type: application/json",
    "X-API-Key: pwg_votre_cle_api"
]);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);

$response = curl_exec($ch);
echo $response;
?>
```

### Cas d'usage courants

#### 🛒 E-commerce — Confirmation de commande
```python
def on_order_confirmed(order):
    requests.post(f"{API_URL}/api/messages/send",
        json={
            "to": order.customer_phone,
            "message": f"✅ Commande #{order.id} confirmée !\n"
                       f"Total: {order.total}$\n"
                       f"Livraison estimée: {order.delivery_date}"
        },
        headers={"X-API-Key": API_KEY}
    )
```

#### 🏥 Santé — Rappel de rendez-vous
```python
def send_appointment_reminder(patient):
    requests.post(f"{API_URL}/api/messages/send",
        json={
            "to": patient.phone,
            "message": f"📅 Rappel: Votre rendez-vous avec Dr. {patient.doctor}\n"
                       f"Date: {patient.appointment_date}\n"
                       f"Lieu: {patient.clinic_address}"
        },
        headers={"X-API-Key": API_KEY}
    )
```

#### 🔔 Alertes — Monitoring serveur
```python
def alert_server_down(server_name, error):
    requests.post(f"{API_URL}/api/messages/send",
        json={
            "to": "243974336700",
            "message": f"🚨 ALERTE: {server_name} est DOWN !\n"
                       f"Erreur: {error}\n"
                       f"Heure: {datetime.now().isoformat()}"
        },
        headers={"X-API-Key": API_KEY}
    )
```

---

## 🔧 Dépannage

### Problèmes courants

| Problème | Solution |
|---|---|
| QR Code ne s'affiche pas | Vérifiez que la session est démarrée (`POST /api/sessions/start`) |
| Message en mode SIMULATED | WhatsApp n'est pas connecté — scannez le QR Code |
| `401 Unauthorized` | Vérifiez votre clé API (header `X-API-Key`) |
| `403 Registration disabled` | L'admin a désactivé les inscriptions |
| `Poetry not found` (Render) | Changez Start Command en `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| `pip install requirements.txt` | Ajoutez le flag `-r` : `pip install -r requirements.txt` |
| Build failed sur Render | Vérifiez que `requirements.txt` est à la racine |
| Crash WhatsApp / nil pointer | La session n'est pas connectée, attendez le QR scan |
| Encoding errors (Windows) | Normal sur Windows — les emojis s'affichent sur le serveur Linux |

### Vérifier la santé du service

```bash
curl https://pywagate.onrender.com/health
# → {"status": "ok", "service": "pywa-gateway", "database": "neon-postgres", "version": "1.0.0"}
```

### Logs Render

Consultez les logs en temps réel dans le Dashboard Render → votre service → **Logs**.

---

## 📦 Dépendances

```
fastapi>=0.143.0        # Framework web async
uvicorn>=0.54.0         # Serveur ASGI
pydantic>=2.14.0        # Validation de données
httpx>=0.28.1           # Client HTTP async
neonize>=0.5.2          # Moteur WhatsApp Web
psycopg>=3.3.6          # Driver PostgreSQL
segno>=1.6.6            # Générateur QR Code
pillow>=12.3.0          # Traitement d'images
python-magic>=0.4.27    # Détection de types MIME
phonenumbers>=9.0.41    # Validation de numéros
```

---

## 📄 Licence

MIT License — Libre d'utilisation, modification et distribution.

---

<div align="center">

**Made with ⚡ by [Jeremy Odimba](https://github.com/Odimba-Jeremy)**

PyWAGate — Votre passerelle WhatsApp, gratuite et open source.

</div>
