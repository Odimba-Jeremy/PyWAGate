# PyWAGate

PyWAGate est une passerelle WhatsApp en Python basée sur FastAPI. Elle permet de démarrer des sessions WhatsApp, générer des QR codes pour l’authentification, envoyer des messages, gérer des webhooks, créer des clés API et administrer l’accès via une interface web locale.

Auteur : Jeremih JR Odimba (jokair)

## Aperçu

PyWAGate est conçu pour servir de couche d’intégration entre une application Python et WhatsApp, avec une API REST sécurisée et un tableau de bord administrateur intégré. Le projet combine une architecture modulaire, une persistance de données flexible (SQLite ou PostgreSQL) et une interface web qui permet de gérer les sessions, les messages, les comptes utilisateurs et les clés d’accès.

## Objectif du projet

L’objectif principal de PyWAGate est de fournir une solution simple et personnalisable pour :

- connecter automatiquement un compte WhatsApp
- scanner un QR code pour l’appairage
- envoyer des messages textuels
- enregistrer et consulter l’historique des messages
- sécuriser l’accès via API keys et comptes utilisateurs
- exposer des événements via des webhooks
- gérer le système via un tableau de bord web

## Fonctionnalités principales

- Gestion de sessions WhatsApp avec QR code
- Appairage et connexion sécurisée
- Envoi de messages texte
- Historique des messages enregistré en base de données
- Support SQLite par défaut et PostgreSQL via `DATABASE_URL`
- Création, liste et révocation des clés API
- Authentification utilisateur avec mot de passe et clé de récupération
- Activation/désactivation des inscriptions via le tableau de bord
- Gestion des webhooks avec signature HMAC
- Interface web administrateur intégrée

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
├── data/
│   ├── sessions/
│   └── openwa.db
├── .env                  # optionnel
├── .gitignore
└── __pycache__/          # généré localement
```

## Fichiers clés

- `main.py` : point d’entrée de l’application FastAPI, routes API et écran web d’administration
- `config.py` : chargement des variables d’environnement et paramètres globaux du système
- `database.py` : création des tables, persistance SQLite/PostgreSQL, gestion des sessions, messages, clés API, webhooks et utilisateurs
- `whatsapp.py` : gestion des sessions WhatsApp, QR code, événements de connexion et envoi de messages
- `schemas.py` : modèles Pydantic pour les requêtes et réponses API
- `requirements.txt` : dépendances du projet

## Prérequis

- Python 3.10 ou plus
- `pip`
- Accès réseau pour installer les dépendances
- Un compte WhatsApp utilisable pour l’appairage QR

## Installation

```bash
git clone https://github.com/Odimba-Jeremy/PyWAGate.git
cd PyWAGate
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# ou sous Windows
.venv\Scripts\activate
pip install -r requirements.txt
```

## Variables d’environnement

Le projet charge automatiquement un fichier `.env` s’il est présent.

Exemple :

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

- Si `DATABASE_URL` est définie avec `postgres://` ou `postgresql://`, l’application utilise PostgreSQL.
- Sinon, elle utilise SQLite et crée automatiquement le fichier `data/openwa.db`.

## Lancement

```bash
python main.py
```

Le service démarre ensuite sur :

- http://localhost:3000
- Swagger UI : http://localhost:3000/docs
- Dashboard principal : http://localhost:3000/

## Interface web

L’application expose un dashboard intégré qui permet de :

- démarrer une session WhatsApp
- afficher le QR code de connexion
- envoyer un message texte
- consulter l’historique des messages
- générer des clés API
- activer ou désactiver les inscriptions
- gérer les paramètres administrateur

## API REST

### Authentification

- `POST /api/auth/register` : créer un compte administrateur
- `POST /api/auth/login` : connexion via mot de passe ou clé API
- `POST /api/auth/recover` : réinitialiser le mot de passe via la clé de récupération
- `POST /api/auth/verify` : vérifier une clé API ou une session
- `GET /api/auth/status` : afficher le statut des inscriptions

### Sessions WhatsApp

- `POST /api/sessions/start` : démarrer une session WhatsApp
- `GET /api/sessions` : lister les sessions
- `GET /api/sessions/{session_id}/status` : obtenir le statut d’une session
- `GET /api/sessions/{session_id}/qr` : récupérer le QR code d’une session
- `DELETE /api/sessions/{session_id}` : arrêter et supprimer une session

### Messages

- `POST /api/messages/send` : envoyer un message WhatsApp
- `GET /api/messages` : récupérer l’historique des messages

### Clés API

- `POST /api/keys` : générer une clé API
- `GET /api/keys` : lister les clés API
- `DELETE /api/keys/{key_id}` : révoquer une clé API

### Webhooks

- `POST /api/webhooks` : enregistrer un webhook
- `GET /api/webhooks` : lister les webhooks actifs
- `DELETE /api/webhooks/{webhook_id}` : supprimer un webhook

### Paramètres et sécurité

- `POST /api/settings/toggle-registration` : autoriser ou bloquer les nouvelles inscriptions

## Base de données

Le projet utilise les tables suivantes :

- `sessions`
- `messages`
- `webhooks`
- `api_keys`
- `users`
- `settings`

## Sécurité

Le système intègre plusieurs mécanismes de sécurité :

- validation des clés API via `X-API-Key` ou header `Authorization`
- mot de passe administrateur configurable via `ADMIN_PASSWORD`
- stockage sécurisé des mots de passe avec PBKDF2
- génération de clés de récupération `REC-XXXX-...`
- signature HMAC SHA256 sur les webhooks
- contrôle des inscriptions depuis l’interface administrateur

## Dépendances principales

Le fichier `requirements.txt` contient notamment :

- `fastapi`
- `uvicorn`
- `pydantic`
- `httpx`
- `segno`
- `neonize`
- `psycopg[binary]`

## Exemple d’utilisation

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

response = requests.post(
    "http://localhost:3000/api/messages/send",
    json=payload,
    headers=headers
)

print(response.json())
```

## Mode de développement

Pour travailler en local :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Licence

Le projet contient un fichier `LICENSE` dans le dépôt. Veuillez le consulter pour connaître les conditions d’utilisation officielles.

## Remarque finale

PyWAGate est un projet orienté gateway WhatsApp, API REST et tableau de bord d’administration. Il est conçu pour être extensible selon les besoins métier, que ce soit pour une automatisation commerciale, un système de messagerie, un CRM, un chatbot, ou une passerelle d’intégration WhatsApp.

Merci d’utiliser PyWAGate.

Développé par Jeremih JR Odimba (jokair).
