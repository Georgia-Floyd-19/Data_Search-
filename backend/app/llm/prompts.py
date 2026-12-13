from typing import Any, Dict


def build_translation_prompt(
    question: str,
    dictionary_context: Dict[str, Any],
    dialect: str = "PostgreSQL",
) -> str:
    """Construit le prompt de traduction question naturelle -> SQL.

    Le dictionnaire_context contient les tables, colonnes, concepts et indicateurs
    pertinents pour la question.
    """
    tables_json = dictionary_context.get("tables", [])
    concepts_json = dictionary_context.get("concepts", [])
    indicators_json = dictionary_context.get("indicateurs", [])

    prompt = f"""Tu es un expert SQL. Ta tâche est de traduire une question métier en langage naturel en une requête SQL valide pour une base {dialect}.

RÈGLES STRICTES :
1. Génère UNIQUEMENT du SQL en lecture seule (SELECT). Aucun INSERT, UPDATE, DELETE, DROP, ALTER, CREATE.
2. Utilise uniquement les tables et colonnes listées dans le dictionnaire ci-dessous.
3. Respecte les jointures définies par les relations entre tables.
4. N'invente pas de table, colonne ou fonction qui n'existe pas dans le dictionnaire.
5. Si la question contient une ambiguïté majeure, indique-le dans le champ "ambiguite" plutôt que d'inventer une réponse.
6. La requête doit inclure une LIMIT de sécurité (ex: LIMIT 1000) sauf si un COUNT ou agrégation est utilisé.
7. Retourne UNIQUEMENT un objet JSON avec les clés : sql, explication, ambiguite (null si aucune), tables_utilisees, colonnes_utilisees, filtres_appliques, periods_interpretes.

DICTIONNAIRE SÉMANTIQUE :
Tables :
{tables_json}

Concepts métier :
{concepts_json}

Indicateurs métier :
{indicators_json}

QUESTION UTILISATEUR :
{question}

RÉPONSE JSON attendue :
{{
  "sql": "SELECT ...",
  "explication": "Explication claire de ce que fait la requête",
  "ambiguite": null ou {{"question": "...", "options": ["A", "B", "C"]}},
  "tables_utilisees": ["nom_table"],
  "colonnes_utilisees": ["nom_colonne"],
  "filtres_appliques": ["filtre 1", "filtre 2"],
  "periods_interpretes": ["periode 1", "periode 2"]
}}
"""
    return prompt


def build_explanation_prompt(
    question: str,
    sql: str,
    dictionary_context: Dict[str, Any],
) -> str:
    """Construit le prompt pour expliquer la compréhension de la question."""
    prompt = f"""Tu es un assistant d'explication de requêtes SQL. Ta tâche est d'expliquer comment tu as interprété une question métier pour produire la requête SQL ci-dessous.

QUESTION UTILISATEUR :
{question}

REQUÊTE SQL GÉNÉRÉE :
{sql}

DICTIONNAIRE CONTEXTE :
{dictionary_context}

Retourne UNIQUEMENT un objet JSON avec les clés suivantes :
{{
  "concepts_identifies": ["concept 1", "concept 2"],
  "tables_selectionnees": ["table 1"],
  "relations_utilisees": ["relation 1"],
  "filtres_appliques": ["filtre 1"],
  "periodes_interpretees": ["periode 1"],
  "regles_calcul": ["regle 1"],
  "hypotheses": ["hypothese 1"] ou [],
  "resume": "Explication courte en français pour un utilisateur non technique"
}}
"""
    return prompt


def build_ambiguity_detection_prompt(
    question: str,
    dictionary_context: Dict[str, Any],
) -> str:
    """Construit le prompt pour détecter si une question est ambigüe."""
    prompt = f"""Analyse si la question suivante contient une ambiguïté métier qui nécessite une clarification avant de générer du SQL.

QUESTION :
{question}

DICTIONNAIRE DISPONIBLE :
{dictionary_context}

Si la question est claire et peut être traduite sans hypothèse importante, retourne {{
  "ambiguë": false,
  "message": null
}}.

Si la question est ambigüe (ex: "élèves à jour" sans définition claire, "dernier mois" sans précision), retourne {{
  "ambiguë": true,
  "message": "Explication de l'ambiguïté",
  "options": ["Option A : ...", "Option B : ...", "Option C : ...]
}}.

Retourne UNIQUEMENT l'objet JSON.
"""
    return prompt