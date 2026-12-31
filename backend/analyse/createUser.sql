-- Création de la base de données
CREATE DATABASE apitask;
\c apitask;

-- Création de l'utilisateur (remplacer le mot de passe en production)
CREATE USER apitask WITH PASSWORD 'apitask';

-- Droit de connexion à la base de données
GRANT CONNECT ON DATABASE apitask TO apitask;

-- Privilèges pour l'utilisateur
GRANT USAGE ON SCHEMA public TO apitask;
GRANT CREATE ON SCHEMA public TO apitask;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO apitask;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO apitask;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO apitask;

-- Privilèges par défaut pour les prochains éléments créés
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO apitask;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON SEQUENCES TO apitask;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON FUNCTIONS TO apitask;
