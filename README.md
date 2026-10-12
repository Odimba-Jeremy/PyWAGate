PyWAGate

"Python" (https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
"FastAPI" (https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi&logoColor=white)
"Uvicorn" (https://img.shields.io/badge/Uvicorn-ASGI-499848?style=for-the-badge)
"Pydantic" (https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
"SQLite" (https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
"PostgreSQL" (https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
"License" (https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
"Status" (https://img.shields.io/badge/Status-Experimental-orange?style=for-the-badge)

"GitHub stars" (https://img.shields.io/github/stars/Odimba-Jeremy/PyWAGate?style=social)
"GitHub forks" (https://img.shields.io/github/forks/Odimba-Jeremy/PyWAGate?style=social)
"GitHub issues" (https://img.shields.io/github/issues/Odimba-Jeremy/PyWAGate?style=social)
"GitHub last commit" (https://img.shields.io/github/last-commit/Odimba-Jeremy/PyWAGate?style=social)

PyWAGate est une passerelle WhatsApp développée en Python avec FastAPI. Elle permet de gérer des sessions WhatsApp, d'envoyer des messages, de consulter l'historique, de gérer des clés API et de configurer des webhooks depuis une API REST et un tableau de bord web.

Le projet utilise un système de connexion par QR code similaire à celui de WhatsApp Web.

«Statut : projet expérimental. Avant toute utilisation en production, vérifiez la sécurité, la stabilité des sessions et la compatibilité avec les règles applicables à WhatsApp.»

---

📑 Sommaire

- "Auteur" (#-auteur)
- "Fonctionnalités" (#-fonctionnalités)
- "Technologies utilisées" (#-technologies-utilisées)
- "Structure du projet" (#-structure-du-projet)
- "Prérequis" (#-prérequis)
- "Installation" (#-installation)
- "Configuration" (#-configuration)
- "Lancement" (#-lancement)
- "API" (#-api)
- "Exemple d'envoi d'un message" (#-exemple-denvoi-dun-message)
- "Base de données" (#-base-de-données)
- "Sécurité" (#-sécurité)
- "À propos de la connexion WhatsApp" (#-à-propos-de-la-connexion-whatsapp)
- "Tests et vérifications" (#-tests-et-vérifications)
- "Dépannage" (#-dépannage)
- "Licence" (#-licence)
- "Contributions" (#-contributions)
- "Développé par" (#-développé-par)

---

👨‍💻 Auteur

Jeremih JR Odimba (Jokair)

Structure : Neptune Code

""GitHub" (https://img.shields.io/badge/GitHub-Odimba--Jeremy-181717?style=flat-square&logo=github&logoColor=white)" (https://github.com/Odimba-Jeremy)
""Repository" (https://img.shields.io/badge/Repository-PyWAGate-181717?style=flat-square&logo=github&logoColor=white)" (https://github.com/Odimba-Jeremy/PyWAGate)

---

✨ Fonctionnalités

Badge| Fonctionnalité
"QR Code" (https://img.shields.io/badge/QR%20Code-25D366?style=flat-square)| Connexion à WhatsApp par QR code.
"Sessions" (https://img.shields.io/badge/Sessions-25D366?style=flat-square)| Gestion des sessions WhatsApp.
"Messages" (https://img.shields.io/badge/Messages-25D366?style=flat-square)| Envoi de messages par API.
"Historique" (https://img.shields.io/badge/Historique-25D366?style=flat-square)| Consultation de l'historique des messages.
"Clés API" (https://img.shields.io/badge/Cl%C3%A9s%20API-25D366?style=flat-square)| Création, consultation et révocation de clés API.
"Utilisateurs" (https://img.shields.io/badge/Utilisateurs-25D366?style=flat-square)| Inscription et authentification des utilisateurs.
"Récupération" (https://img.shields.io/badge/R%C3%A9cup%C3%A9ration-25D366?style=flat-square)| Gestion de la récupération de compte.
"Webhooks" (https://img.shields.io/badge/Webhooks-25D366?style=flat-square)| Création et gestion de webhooks.
"HMAC" (https://img.shields.io/badge/HMAC--SHA256-25D366?style=flat-square)| Signature HMAC-SHA256 des événements envoyés aux webhooks.
"Paramètres" (https://img.shields.io/badge/Param%C3%A8tres-25D366?style=flat-square)| Activation ou désactivation des inscriptions.
"Dashboard" (https://img.shields.io/badge/Dashboard-25D366?style=flat-square)| Tableau de bord web pour gérer les fonctionnalités disponibles.
"Swagger" (https://img.shields.io/badge/Swagger-85EA2D?style=flat-square&logo=swagger&logoColor=black)| Documentation interactive de l'API avec Swagger.
"Base de données" (https://img.shields.io/badge/Base%20de%20donn%C3%A9es-25D366?style=flat-square)| Stockage des données avec SQLite ou PostgreSQL, selon la configuration.
"Health" (https://img.shields.io/badge/Health-25D366?style=flat-square)| Endpoint de vérification de l'état du service.

---

🧰 Technologies utilisées

Technologie| Utilisation
"Python" (https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)| Langage principal
"FastAPI" (https://img.shields.io/badge/FastAPI-005571?style=flat-square&logo=fastapi&logoColor=white)| Création de l'API REST
"Uvicorn" (https://img.shields.io/badge/Uvicorn-499848?style=flat-square)| Serveur ASGI
"Pydantic" (https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)| Validation des données
"HTTPX" (https://img.shields.io/badge/HTTPX-2C5BB4?style=flat-square)| Requêtes HTTP
"Segno" (https://img.shields.io/badge/Segno-000000?style=flat-square)| Génération de QR codes
"Neonize" (https://img.shields.io/badge/Neonize-25D366?style=flat-square&logo=whatsapp&logoColor=white)| Intégration WhatsApp utilisée par le projet
"SQLite" (https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)| Base de données locale
"PostgreSQL" (https://img.shields.io/badge/PostgreSQL-316192?style=flat-square&logo=postgresql&logoColor=white)| Base de données distante
"psycopg" (https://img.shields.io/badge/psycopg-316192?style=flat-square)| Connexion à PostgreSQL

Les dépendances exactes sont définies dans "requirements.txt".

---

📁 Structure du projet

PyWAGate/
├── README.md
├── LICENSE
├── main.py
├── config.py
├── database.py
├── schemas.py
├── whatsapp.py
├── requirements.txt
├── .env.example
├── .gitignore
└── data/
    └── sessions/

Description des fichiers

Fichier| Rôle
"main.py"| Application FastAPI et routes de l'API.
"config.py"| Paramètres de configuration du service.
"database.py"| Accès à la base de données.
"schemas.py"| Schémas et validation des données.
"whatsapp.py"| Gestion de l'intégration WhatsApp.
"requirements.txt"| Dépendances Python.
".env.example"| Exemple de configuration.
".gitignore"| Fichiers et données à exclure de Git.
"data/"| Répertoire destiné aux données locales et aux sessions, selon la configuration.

La structure réelle peut évoluer avec les versions du projet.

---

📋 Prérequis

Avant l'installation, assurez-vous de disposer de :

- Python 3.10 ou une version compatible avec les dépendances du projet.
- Git.
- pip.
- Une connexion Internet.
- Un téléphone permettant de scanner le QR code WhatsApp.

Pour utiliser PostgreSQL, vous devez également disposer d'une base de données accessible.

---

🚀 Installation

1. Cloner le dépôt

git clone https://github.com/Odimba-Jeremy/PyWAGate.git

2. Entrer dans le répertoire

cd PyWAGate

3. Créer un environnement virtuel

python -m venv venv

Sous Linux ou Termux :

source venv/bin/activate

Sous Windows :

venv\Scripts\activate

4. Installer les dépendances

pip install --upgrade pip
pip install -r requirements.txt

---

⚙️ Configuration

Le projet utilise des variables d'environnement pour configurer le service.

Si la configuration de votre version le prévoit, créez un fichier ".env" à partir de ".env.example".

Exemple de configuration

DATABASE_URL=
OPENWA_DATA_DIR=./data
OPENWA_DB_NAME=openwa.db
OPENWA_HOST=127.0.0.1
OPENWA_PORT=3000
OPENWA_DEBUG=false
OPENWA_API_KEY=
ADMIN_PASSWORD=
OPENWA_WEBHOOK_SECRET=

«Important : les noms exacts des variables doivent correspondre à ceux utilisés dans "config.py". Les variables non prises en charge par le code ne seront pas automatiquement appliquées.»

Configuration de la base de données

SQLite

Pour une installation locale, le projet peut utiliser une base SQLite si cette option est prise en charge par la configuration actuelle.

Exemple de fichier :

data/openwa.db

PostgreSQL

Pour une base PostgreSQL, renseignez l'URL de connexion attendue par l'application :

DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE

Remplacez les valeurs d'exemple par celles de votre propre base de données.

🔐 Sécurité des variables d'environnement

- Ne publiez jamais votre fichier ".env".
- Ne placez aucune véritable clé API ou aucun mot de passe dans le dépôt Git.
- Utilisez un mot de passe administrateur long et unique.
- Générez un secret aléatoire robuste pour les signatures des webhooks.
- Vérifiez que ".env", les bases de données locales et les sessions WhatsApp sont exclus de Git.
- N'activez pas le mode debug sur un service accessible publiquement.

---

▶️ Lancement

Depuis le répertoire du projet, exécutez :

python main.py

Cette commande suppose que "main.py" contient le mécanisme de démarrage du serveur.

Si l'application expose un objet FastAPI nommé "app" dans "main.py", vous pouvez également utiliser Uvicorn :

uvicorn main:app --host 127.0.0.1 --port 3000

Adaptez la commande au nom réel de l'objet et aux paramètres de votre configuration.

Accès au service

Si le serveur écoute sur le port "3000" :

Ressource| Adresse locale
Tableau de bord| "http://127.0.0.1:3000/"
Documentation Swagger| "http://127.0.0.1:3000/docs"
Vérification de santé| "http://127.0.0.1:3000/health"

Ces adresses supposent que les routes correspondantes sont activées dans votre version.

---

📡 API

Les routes suivantes décrivent les fonctionnalités prévues par le projet. Les méthodes HTTP, les paramètres et les permissions exactes doivent être vérifiés dans la documentation Swagger de l'instance exécutée.

🔐 Authentification

"Authentification" (https://img.shields.io/badge/Authentification-005571?style=flat-square)

Fonction| Route
Inscription| "/api/auth/register"
Connexion| "/api/auth/login"
Récupération de compte| "/api/auth/recover"
Vérification| "/api/auth/verify"
État de l'authentification| "/api/auth/status"

📱 Sessions WhatsApp

"Sessions WhatsApp" (https://img.shields.io/badge/Sessions-25D366?style=flat-square&logo=whatsapp&logoColor=white)

Fonction| Route
Démarrer une session| "/api/sessions/start"
Lister les sessions| "/api/sessions"
Consulter l'état d'une session| "/api/sessions/status"
Obtenir le QR code| "/api/sessions/qr"
Supprimer une session| "/api/sessions/{session_id}"

💬 Messages

"Messages" (https://img.shields.io/badge/Messages-25D366?style=flat-square)

Fonction| Route
Envoyer un message| "/api/messages/send"
Consulter les messages| "/api/messages"

🔑 Clés API

"Clés API" (https://img.shields.io/badge/Cl%C3%A9s%20API-25D366?style=flat-square)

Fonction| Route
Créer une clé API| "/api/keys"
Lister les clés API| "/api/keys"
Révoquer une clé API| "/api/keys/{key_id}"

🪝 Webhooks

"Webhooks" (https://img.shields.io/badge/Webhooks-25D366?style=flat-square)

Fonction| Route
Créer un webhook| "/api/webhooks"
Lister les webhooks| "/api/webhooks"
Supprimer un webhook| "/api/webhooks/{webhook_id}"

⚙️ Paramètres

"Paramètres" (https://img.shields.io/badge/Paramètres-25D366?style=flat-square)

La gestion des inscriptions peut également être disponible via une route dédiée permettant d'autoriser ou de bloquer les nouvelles inscriptions.

Pour connaître la route exacte, les méthodes HTTP et les permissions nécessaires, consultez la documentation interactive :

"/docs"

---

💻 Exemple d'envoi d'un message

L'exemple suivant illustre un appel à l'endpoint d'envoi de messages.

Vérifiez le format attendu par votre version avant de l'utiliser.

import httpx

API_URL = "http://127.0.0.1:3000"
API_KEY = "VOTRE_CLE_API"

payload = {
    "session_id": "default",
    "to": "243XXXXXXXXX",
    "message": "Bonjour ! Message envoyé avec PyWAGate."
}

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

response = httpx.post(
    f"{API_URL}/api/messages/send",
    json=payload,
    headers=headers,
    timeout=30
)

print("Statut :", response.status_code)
print("Réponse :", response.text)

Remplacez :

- "VOTRE_CLE_API" par une clé API valide.
- "243XXXXXXXXX" par le numéro du destinataire au format international attendu par l'application.
- "default" par l'identifiant d'une session existante, si nécessaire.

Une réponse HTTP réussie ne garantit pas à elle seule que le message a été remis au destinataire. Vérifiez le résultat retourné par l'API et l'état du message.

Authentification des requêtes

Selon l'implémentation, les requêtes protégées peuvent utiliser un en-tête "X-API-Key" ou une authentification "Bearer".

Exemple avec une clé API :

X-API-Key: VOTRE_CLE_API

Ou avec un jeton Bearer :

Authorization: Bearer VOTRE_JETON

Utilisez le mécanisme réellement pris en charge par la route concernée. Évitez de transmettre des clés API dans les paramètres d'URL, car elles peuvent être conservées dans les journaux et l'historique du navigateur.

---

🗄️ Base de données

Selon la version et la configuration, les données peuvent être réparties entre plusieurs tables.

Table| Rôle
"sessions"| Informations liées aux sessions
"messages"| Historique des messages
"webhooks"| Configuration des webhooks
"api_keys"| Gestion des clés API
"users"| Comptes utilisateurs
"settings"| Paramètres du service

La présence exacte de ces tables dépend des migrations et du code de la version installée.

«Attention : les sessions WhatsApp et les identifiants associés sont sensibles. Protégez les fichiers de session, les sauvegardes et les accès à la base de données.»

---

🔒 Sécurité

PyWAGate comporte plusieurs mécanismes de sécurité dont la configuration et le fonctionnement doivent être vérifiés avant une mise en production.

Clés API

Les clés API permettent de contrôler l'accès aux routes protégées lorsque leur vérification est correctement activée.

- Utilisez des clés différentes pour les applications et les environnements.
- Révoquez les clés compromises.
- Ne partagez pas une clé dans du code frontend public.
- Vérifiez qu'aucune route sensible ne reste accessible sans authentification.

Mots de passe et comptes

Vérifiez notamment :

- La méthode de hachage des mots de passe.
- La protection contre les tentatives de connexion répétées.
- Les autorisations associées à chaque utilisateur.
- Le fonctionnement réel de la récupération de compte.
- L'expiration et l'invalidation des jetons de session.

Une clé de récupération ne doit pas être réutilisée directement comme jeton de session permanent.

Webhooks

Les webhooks peuvent utiliser une signature HMAC-SHA256 pour vérifier l'authenticité et l'intégrité des événements.

Le destinataire doit vérifier la signature avec le secret partagé, selon le format implémenté par PyWAGate.

Déploiement public

Avant d'exposer le service à Internet :

- Désactivez le mode debug.
- Configurez une authentification obligatoire.
- Limitez les origines CORS aux domaines nécessaires.
- Utilisez HTTPS.
- Protégez les routes d'administration.
- Vérifiez les permissions d'accès aux sessions et aux messages.
- Empêchez l'accès aux données d'un autre utilisateur.
- Ajoutez une limitation des requêtes si nécessaire.
- Protégez les secrets et les journaux.
- Testez les sauvegardes et la restauration de la base de données.

Cette liste constitue une base de vérification ; elle ne garantit pas que tous ces contrôles sont déjà présents dans le code.

---

📱 À propos de la connexion WhatsApp

PyWAGate utilise une intégration WhatsApp reposant sur une session liée à un téléphone et un QR code.

Cette approche peut être sensible aux changements techniques de WhatsApp et entraîner des interruptions de session.

- Ne partagez jamais le QR code de connexion.
- Protégez les données de session.
- Prévoyez une procédure de reconnexion.
- Testez le comportement après un redémarrage du serveur.
- N'utilisez pas le service pour envoyer des messages indésirables ou non sollicités.

PyWAGate est un projet indépendant et n'est pas présenté comme un produit officiel de WhatsApp ou de Meta.

Pour un service commercial destiné à fonctionner durablement, évaluez la WhatsApp Business Platform et son API Cloud officielle.

""WhatsApp Business Platform" (https://img.shields.io/badge/WhatsApp%20Business%20Platform-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)" (https://developers.facebook.com/docs/whatsapp/)

Consultez également les conditions et politiques applicables :

- "Conditions d'utilisation de WhatsApp" (https://www.whatsapp.com/legal/terms-of-service)
- "Politique WhatsApp Business" (https://whatsappbusiness.com/policy/)

---

🧪 Tests et vérifications

Avant de considérer le service comme prêt pour la production, vérifiez au minimum :

1. Le démarrage de l'application.
2. La connexion à SQLite ou PostgreSQL.
3. La création et l'authentification des comptes.
4. La création, l'utilisation et la révocation des clés API.
5. Le démarrage d'une session WhatsApp.
6. La récupération et l'affichage du QR code.
7. L'envoi d'un message.
8. La conservation de l'état de la session après redémarrage.
9. La création et la suppression des webhooks.
10. La vérification des signatures des événements.
11. Le refus des accès non autorisés.
12. L'isolation des données entre les utilisateurs.
13. La gestion des erreurs et des interruptions réseau.

---

🛠️ Dépannage

L'application ne démarre pas

Vérifiez la version de Python, l'installation des dépendances et les messages d'erreur dans le terminal.

pip install -r requirements.txt

Impossible de se connecter à la base de données

Vérifiez l'URL de connexion, les identifiants, les autorisations réseau et l'existence de la base de données.

Le QR code ne s'affiche pas

Vérifiez que la session a bien été démarrée, consultez les journaux et contrôlez la réponse de la route de récupération du QR code.

L'envoi d'un message échoue

Vérifiez la validité de la clé API, l'identifiant de session, le format du numéro et l'état de la connexion WhatsApp.

Les webhooks ne reçoivent rien

Vérifiez l'accessibilité de l'URL de destination, les réponses HTTP, les journaux du serveur et la configuration du webhook.

---

📄 Licence

"License" (https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

PyWAGate est distribué sous la licence MIT.

Cette licence autorise notamment l'utilisation, la copie, la modification, la fusion, la publication, la distribution, la sous-licence et la vente de copies du logiciel, sous réserve du respect de ses conditions.

Copyright (c) 2026 Jeremih Odimba — Neptune Code

Consultez le fichier ""LICENSE"" (LICENSE) pour prendre connaissance du texte intégral de la licence.

---

🤝 Contributions

Les suggestions, rapports de bugs et améliorations sont les bienvenus.

Avant de proposer une modification :

1. Vérifiez que le problème n'a pas déjà été signalé.
2. Décrivez clairement le changement proposé.
3. N'incluez aucun secret, jeton, numéro privé ou fichier de session.
4. Testez les modifications avant de soumettre une contribution.

"Contributions Welcome" (https://img.shields.io/badge/Contributions-Welcome-brightgreen?style=for-the-badge)

---

👨‍💻 Développé par

Jeremih JR Odimba (Jokair)
Neptune Code

""GitHub" (https://img.shields.io/badge/GitHub-Odimba--Jeremy-181717?style=for-the-badge&logo=github&logoColor=white)" (https://github.com/Odimba-Jeremy)

PyWAGate — une passerelle API pour gérer les fonctionnalités WhatsApp prises en charge par le projet.
