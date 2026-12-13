# DataSearch

Plateforme d'exploration de donnees en langage naturel.
Interroger une base de donnees aussi simplement qu'on pose une question, sans ecrire une ligne de SQL.

Version 1.0 - Document de conception initiale
Projet collaboratif Data & Engineering

## Description

DataSearch permet a un utilisateur non technique de formuler une question metier en langage naturel,
de la voir traduite en SQL, validee, executee en lecture seule sur PostgreSQL, et restituee sous
forme de tableau ou de graphique.

Un dictionnaire semantique configurable fait le lien entre les concepts metier et la structure
technique de la base de donnees.

## Fonctionnalites MVP

- Connexion a une base PostgreSQL
- Decouverte automatique du schema
- Dictionnaire technique et dictionnaire metier (edition, import/export YAML)
- Traduction question naturelle -> SQL avec explication de comprehension
- Validation SQL (lecture seule uniquement) via SQLGlot
- Explication de la comprehension et gestion des ambiguites
- Affichage des resultats (tableau, graphiques Plotly)
- Export Excel et CSV
- Enregistrement des requetes et des resultats
- Historique des explorations et questions complementaires
- Authentification utilisateurs

## Stack technique

| Domaine | Technologie |
|---------|-------------|
| Backend | Python, FastAPI |
| Frontend | Streamlit |
| Base interne | PostgreSQL |
| Accès bases externes | SQLAlchemy |
| Validation SQL | SQLGlot |
| Modelisation | Pydantic |
| LLM | Google Gemini |
| Visualisation | Plotly |
| Export | Pandas, openpyxl |
| Tests | pytest |
| Conteneurisation | Docker, Docker Compose |

## Organisation du depot

```
datasearch/
├── backend/           # API FastAPI (connecteurs, semantique, llm, query_engine, security...)
├── frontend/          # Interface Streamlit
├── docs/              # Architecture, specifications, decisions
├── examples/          # Données fictives
├── school_database/   # Base scolaire fictive pour demonstration
├── semantic_dictionary.yaml
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Installation et lancement

### Prérequis
- Docker et Docker Compose installés
- Une cle API Google Gemini

### 1. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Editez le fichier `.env` et renseignez votre `GEMINI_API_KEY` ainsi qu'une `SECRET_KEY` et `ENCRYPTION_KEY` securisees.

### 2. Lancer l'environnement

```bash
docker-compose up --build
```

### 3. Acceder aux applications

- Backend API : http://localhost:8000
- Documentation API (Swagger) : http://localhost:8000/docs
- Interface utilisateur (Streamlit) : http://localhost:8501
- Base de donnees interne : localhost:5432

## Arret

```bash
docker-compose down
```

## Securite

- Aucun secret dans le depot GitHub
- Mots de passe des bases sources chiffres en base interne
- Execution SQL en lecture seule uniquement
- Aucune donnee personnelle envoyee inutilement au LLM

## Licence

Projet collaboratif interne.