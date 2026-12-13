# Registre de decisions techniques

Projet : DataSearch
Version : 1.0
Date : 13 decembre 2026

Ce document consigne l'ensemble des decisions validées avant demarrage du developpement.

| # | Decision | Choix retenu | Date | Valide par |
|---|----------|--------------|------|------------|
| 1 | Nom definitif du projet | DataSearch | 13/12/2026 | Contributeurs |
| 2 | Frontend MVP | Streamlit | 13/12/2026 | Contributeurs |
| 3 | Stockage des identifiants de connexion | Chiffre dans la base interne PostgreSQL (jamais en clair, jamais dans Git) | 13/12/2026 | Contributeurs |
| 4 | Gestion des utilisateurs MVP | Oui, inscription + connexion, mot de passe hashe (bcrypt), role simple, isolation par utilisateur | 13/12/2026 | Contributeurs |
| 5 | Format du dictionnaire semantique | YAML pour import/export ; stockage interne en PostgreSQL | 13/12/2026 | Contributeurs |
| 6 | Stockage des resultats historiques | Table PostgreSQL interne | 13/12/2026 | Contributeurs |
| 7 | Fournisseur / modele LLM | Google Gemini (modele a preciser dans .env, par defaut gemini-1.5-flash) | 13/12/2026 | Contributeurs |
| 8 | Mode de deploiement | Docker local uniquement | 13/12/2026 | Contributeurs |
| 9 | Niveau de securite premiere demo | Lecture seule stricte, colonnes sensibles marquees, pas de donnees sensibles au LLM, logs sans secrets | 13/12/2026 | Contributeurs |
| 10 | Repartition des responsabilites | Data & Product : cas d'usage, dictionnaire, concepts, indicateurs, tests metier, doc functionnelle. Engineering & Architecture : backend, connecteurs, API, pipeline SQL, securite, deploiement, tests techniques. | 13/12/2026 | Contributeurs |

## Conventions de developpement

- Une fonctionnalite par branche Git
- Commit explicites
- Pull Request avant integration sur main
- Tests avant fusion
- Documentation des decisions importantes
- Aucun secret dans le depot

## Responsabilites (chapitre 10.4 du cahier de cadrage)

### Responsable Data & Product
- Definition des cas d'usage metier
- Conception du dictionnaire semantique
- Definition des concepts et indicateurs
- Tests de qualite des requetes
- Conception des visualisations
- Documentation functionnelle
- Presentation des resultats

### Responsable Engineering & Architecture
- Architecture backend
- Connexion aux bases
- API
- Pipeline de generation SQL
- Validation et securite
- Tests techniques
- Deploiement
- Integration des composants

Les decisions importantes sont prises conjointement.