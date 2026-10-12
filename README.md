# PyWAGate

PyWAGate est une passerelle WhatsApp en Python basée sur FastAPI. Elle permet de démarrer des sessions WhatsApp, générer des QR codes pour l'authentification, envoyer des messages, gérer des webhooks, créer des clés API et administrer l'accès via une interface web locale.

## Aperçu

Ce projet fournit à la fois :

- une API REST sécurisée
- un tableau de bord web interactif
- la gestion des sessions WhatsApp
- la persistance SQLite/PostgreSQL des sessions et messages
- la gestion des utilisateurs, clés API et webhooks
- la génération de QR code pour l'appairage WhatsApp

## Fonctionnalités principales

- Démarrage et gestion de sessions WhatsApp
- Génération de QR code pour l'appairage
- Envoi de messages texte
- Historique des messages enregistré en base
- Gestion des webhooks
- Création et révocation de clés API
- Authentification utilisateur avec compte + clé de récupération
- Interface d'administration locale via navigateur
- Support SQLite par défaut et PostgreSQL via `DATABASE_URL`

## Architecture du projet

```text
PyWAGate/
├── README.md
├── LICENSE
├── main.py
├── config.py
├── database.py
├── schemas.py
├── whatsapp.py
├── requirements.txt
├── data/                  # créé automatiquement si absent
│   ├── sessions/
│   └── openwa.db
└── .env                   # optionnel, pour les variables d'environnement
```

## Fichiers clés

- `main.py` : application FastAPI, routes API et dashboard web
- `config.py` : chargement des variables d'environnement et paramètres globaux
- `database.py` : initialisation des tables SQLite/PostgreSQL et accès aux données
- `whatsapp.py` : logique des sessions WhatsApp, QR code, envoi et gestion des événements
- `schemas.py` : modèles Pydantic pour les requêtes/réponses API

## Prérequis

- Python 3.10 ou plus
- pip
- accès à internet pour télécharger les dépendances

## Installation

```bash
git clone https://github.com/Odimba-Jeremy/PyWAGate.git
cd PyWAGate
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# ou sur Windows
.venv\Scripts\activate
pip install -r requirements.txt
```

## Variables d'environnement

Le projet charge automatiquement un fichier `.env` s'il est présent.

Variables supportées :

```env
DATABASE_URL=postgresql://user:password@host:5432/dbname
OPENWA_DATA_DIR=./data
OPENWA_DB_NAME=openwa.db
OPENWA_HOST=0.0.0.0
OPENWA_PORT=3000
OPENWA_DEBUG=true
OPENWA_API_KEY=
ADMIN_PASSWORD=admin123
OPENWA_WEBHOOK_SECRET=openwa-secret-key
```

### Comportement

- Si `DATABASE_URL` est définie et commence par `postgres://` ou `postgresql://`, le projet utilise PostgreSQL.
- Sinon, il utilise SQLite avec le fichier `data/openwa.db`.

## Lancement

```bash
python main.py
```

Le serveur démarre ensuite sur :

- http://localhost:3000
- Swagger UI : http://localhost:3000/docs
- Dashboard principal : http://localhost:3000/

## Interface web

La racine du projet affiche un dashboard interactif permettant de :

- démarrer une session WhatsApp
- scanner le QR code
- envoyer des messages
- gérer les clés API
- activer ou désactiver l'inscription
- consulter l'historique des messages

## API REST

### Authentification

- `POST /api/auth/register` : création d'un compte utilisateur
- `POST /api/auth/login` : connexion avec nom d'utilisateur + mot de passe ou clé API
- `POST /api/auth/recover` : récupération du compte via la clé de récupération
- `POST /api/auth/verify` : vérification d'une clé API
- `GET /api/auth/status` : statut des inscriptions

### Sessions

- `POST /api/sessions/start` : démarrer une session WhatsApp
- `GET /api/sessions` : lister les sessions
- `GET /api/sessions/{session_id}/status` : status d'une session
- `GET /api/sessions/{session_id}/qr` : QR code d'une session
- `DELETE /api/sessions/{session_id}` : arrêter et supprimer une session

### Messages

- `POST /api/messages/send` : envoyer un message WhatsApp
- `GET /api/messages` : historique des messages

### API keys

- `POST /api/keys` : générer une clé API
- `GET /api/keys` : lister les clés API
- `DELETE /api/keys/{key_id}` : révoquer une clé API

### Webhooks

- `POST /api/webhooks` : enregistrer un webhook
- `GET /api/webhooks` : lister les webhooks actifs
- `DELETE /api/webhooks/{webhook_id}` : supprimer un webhook

### Paramètres

- `POST /api/settings/toggle-registration` : activer ou désactiver les inscriptions

## Authentification et sécurité

Le projet utilise plusieurs mécanismes :

- clé API maître via `OPENWA_API_KEY`
- mot de passe administrateur via `ADMIN_PASSWORD`
- stockage des comptes utilisateurs avec hash PBKDF2
- clé de récupération générée lors de l'inscription
- signature HMAC SHA256 sur les webhooks (`X-OpenWA-Signature-256`)

## Base de données

La base de données contient les tables suivantes :

- `sessions`
- `messages`
- `webhooks`
- `api_keys`
- `users`
- `settings`

## Développement

Pour développer localement :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Dépendances principales

Le fichier `requirements.txt` contient :

- fastapi
- uvicorn
- pydantic
- httpx
- segno
- neonize
- psycopg[binary]

## Exemple d'utilisation

```python
import requests

headers = {
    "X-API-Key": "VOTRE_CLE_API",
    "Content-Type": "application/json",
}

payload = {
    "session_id": "default",
    "to": "243979462270",
    "message": "Bonjour depuis PyWAGate !"
}

response = requests.post("http://localhost:3000/api/messages/send", json=payload, headers=headers)
print(response.json())
```

## Licence

Ce projet inclut un fichier `LICENSE` dans le dépôt. Consultez-le pour connaître les termes de licence officiels.

## Notes

PyWAGate est un projet orienté gateway WhatsApp avec administration locale et API sécurisée. Il est conçu pour être étendu facilement selon vos besoins métier (CRM, automatisation, bots, etc.).
