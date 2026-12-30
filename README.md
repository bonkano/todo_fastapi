# Todo List API (FastAPI + PostgreSQL + Frontend HTML/JS)

Application complète de gestion de tâches avec authentification JWT par cookies HttpOnly, autorisation par rôle (`USER` / `ADMIN`), migrations Alembic, journalisation structurée et interface web moderne et responsive.

## Structure du projet

```text
todo_api/
├── backend/
│   ├── alembic/            # Migrations de base de données
│   ├── auth/               # Hashing, JWT, dépendances et routes d'authentification
│   ├── core/               # Configuration (.env) et journalisation (logging)
│   ├── crud/               # Opérations base de données pour les tâches
│   ├── db/                 # Connexion SQLAlchemy
│   ├── models/             # Modèles ORM (User, Task)
│   ├── schemas/            # Schémas Pydantic v2
│   ├── alembic.ini
│   ├── main.py             # Point d'entrée FastAPI et middleware de logs
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── js/                 # Logique des pages (index, detail, inscription)
    ├── services/           # Appels API centralisés (config, auth, tâches)
    ├── style/              # Feuilles de style CSS (normalize + design system)
    ├── index.html          # Connexion et tableau de bord des tâches
    ├── detail.html         # Création et modification d'une tâche
    └── inscription.html    # Inscription utilisateur
```

## Installation rapide

### 1. Backend

```bash
cd backend
python -m venv ../venv
# Windows
..\venv\Scripts\activate
# Linux / macOS
source ../venv/bin/activate

pip install -r requirements.txt
```

### 2. Variables d'environnement

Copiez `backend/.env.example` vers `backend/.env` et renseignez vos valeurs :

```bash
cp .env.example .env
```

Pensez à définir une `SECRET_KEY` forte (par exemple via `python -c "import secrets; print(secrets.token_urlsafe(48))"`).

### 3. Migrations de base de données

```bash
cd backend
alembic upgrade head
```

### 4. Lancement de l'API

```bash
cd backend
uvicorn main:app --reload
```

La documentation interactive est accessible sur `http://127.0.0.1:8000/docs`.

### 5. Frontend

Servez le dossier `frontend/` avec Live Server (port `5500`) ou avec Python :

```bash
cd frontend
python -m http.server 5500
```

Ouvrez ensuite `http://127.0.0.1:5500/index.html`.
Si l'API est hébergée sur une autre URL, mettez à jour `frontend/services/config.js`.

## Journalisation (Logging)

L'API backend configure un logger `todo_api` qui écrit :
- dans la console (`stdout`),
- dans un fichier rotatif (`backend/logs/api.log`, 5 Mo max, 3 sauvegardes).

Chaque requête HTTP est journalisée avec la méthode, la route, le code statut, la durée en ms et l'adresse IP cliente (sans exposer les mots de passe, tokens ou cookies).
Le niveau est configurable via `LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR`).

## Checklist avant déploiement sur GitHub / Production

- Ne commitez jamais `backend/.env` ni de clés secrètes (déjà ignorés par `.gitignore`).
- Vérifiez que `CORS_ORIGINS` contient uniquement le domaine du frontend déployé.
- Passez `COOKIE_SECURE=true` lorsque l'API est servie en HTTPS.
- Ajustez `API_BASE_URL` dans `frontend/services/config.js`.
