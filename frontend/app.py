import os
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional, Any
import json

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="DataSearch",
    page_icon=None,
    layout="wide",
)

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

# ---------------------------------------------------------------------------
# Vérification de santé du backend au démarrage
# ---------------------------------------------------------------------------
def check_backend_health() -> bool:
    try:
        resp = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return resp.status_code == 200
    except Exception:
        return False

if "backend_ok" not in st.session_state:
    st.session_state.backend_ok = check_backend_health()

# ---------------------------------------------------------------------------
# État de session
# ---------------------------------------------------------------------------
if "connected" not in st.session_state:
    st.session_state.connected = False
if "connection_id" not in st.session_state:
    st.session_state.connection_id = None
if "dictionary_context" not in st.session_state:
    st.session_state.dictionary_context = {"tables": [], "concepts": [], "indicateurs": []}
if "last_translation" not in st.session_state:
    st.session_state.last_translation = None
if "last_results" not in st.session_state:
    st.session_state.last_results = None
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------------------------------------------------------------------
# Helpers API
# ---------------------------------------------------------------------------
def api_get(path: str, params: Optional[Dict] = None) -> Optional[Dict]:
    try:
        resp = requests.get(f"{BACKEND_URL}{path}", params=params, timeout=10)
        if resp.status_code == 200:
            return resp.json()
        st.error(f"Erreur API ({resp.status_code}): {resp.text}")
    except Exception as e:
        st.error(f"Impossible de contacter le backend : {e}")
    return None


def api_post(path: str, payload: Dict) -> Optional[Dict]:
    try:
        resp = requests.post(f"{BACKEND_URL}{path}", json=payload, timeout=30)
        if resp.status_code in (200, 201):
            return resp.json()
        st.error(f"Erreur API ({resp.status_code}): {resp.text}")
    except Exception as e:
        st.error(f"Impossible de contacter le backend : {e}")
    return None


# ---------------------------------------------------------------------------
# Sidebar : navigation
# ---------------------------------------------------------------------------
st.sidebar.title("DataSearch")
st.sidebar.caption("Exploration de données en langage naturel")

page = st.sidebar.radio(
    "Navigation",
    [
        "Accueil",
        "Connexion base de données",
        "Traducteur SQL",
        "Dictionnaire sémantique",
        "Historique",
    ],
    index=0,
)

st.sidebar.divider()
if st.session_state.connected:
    st.sidebar.success("Base de données connectée")
    if st.sidebar.button("Déconnecter"):
        st.session_state.connected = False
        st.session_state.connection_id = None
        st.rerun()
else:
    st.sidebar.error("Aucune base connectée")

# ---------------------------------------------------------------------------
# Page : Accueil
# ---------------------------------------------------------------------------
if page == "Accueil":
    st.title("DataSearch")
    st.subheader("Interrogez votre base de données en langage naturel")

    if not st.session_state.backend_ok:
        st.error(
            "🔴 **Backend inaccessible** sur `" + BACKEND_URL + "`.\n\n"
            "Vérifiez que le conteneur backend est lancé :\n"
            "1. `docker-compose down`\n"
            "2. `docker-compose up --build`\n"
            "3. Testez `http://localhost:8000/health` dans votre navigateur."
        )
        st.stop()

    st.markdown(
        """
        Bienvenue sur **DataSearch**.

        Cette plateforme vous permet de poser des questions métier en langage naturel
        sans écrire une ligne de SQL. Le système :

        1. Interprète votre question
        2. S'appuie sur un dictionnaire sémantique configuré
        3. Génère une requête SQL validée
        4. L'exécute en lecture seule sur votre base PostgreSQL
        5. Restitue les résultats sous forme de tableau ou de graphique

        ### Démarrer

        1. Connectez votre base PostgreSQL depuis le menu latéral.
        2. Configurez ou importez votre dictionnaire sémantique.
        3. Posez votre première question dans le traducteur.
        """
    )

    if not st.session_state.connected:
        st.info("Commencez par connecter une base de données.")

# ---------------------------------------------------------------------------
# Page : Connexion base de données
# ---------------------------------------------------------------------------
elif page == "Connexion base de données":
    st.title("Connexion à une base de données")

    with st.form("connexion_form"):
        st.subheader("Configuration de la connexion")
        col1, col2 = st.columns(2)
        with col1:
            host = st.text_input("Hôte", value="localhost")
            port = st.number_input("Port", value=5432, min_value=1, max_value=65535)
            database = st.text_input("Nom de la base de données", value="ecole_demo")
        with col2:
            user = st.text_input("Utilisateur", value="postgres")
            password = st.text_input("Mot de passe", type="password", value="")
            schema = st.text_input("Schéma (optionnel)", value="public")

        submit = st.form_submit_button("Tester et se connecter")

    if submit:
        config = {
            "host": host,
            "port": int(port),
            "database": database,
            "user": user,
            "password": password,
            "schema": schema,
        }

        # Test de connexion
        with st.spinner("Test de la connexion..."):
            test_result = api_post("/connectors/test", config)

        if test_result and test_result.get("valid"):
            st.success("Connexion validée !")

            # Inspection du schéma
            with st.spinner("Inspection du schéma..."):
                inspect_result = api_post("/connectors/inspect", config)

            if inspect_result:
                st.session_state.dictionary_context = {
                    "tables": inspect_result.get("tables", []),
                    "concepts": [],
                    "indicateurs": [],
                }
                st.session_state.connected = True
                st.session_state.connection_id = f"{host}:{port}/{database}"
                st.success("Schéma découvert et dictionnaire technique initialisé.")
                st.rerun()
        else:
            st.error("Échec de la connexion. Vérifiez vos identifiants.")

    # Affichage du schéma découvert
    if st.session_state.connected and st.session_state.dictionary_context.get("tables"):
        st.divider()
        st.subheader("Schéma découvert")
        tables = st.session_state.dictionary_context["tables"]
        for t in tables:
            with st.expander(f"📋 {t['name']} ({len(t.get('columns', []))} colonnes)"):
                cols = t.get("columns", [])
                df_cols = pd.DataFrame(cols)
                if not df_cols.empty:
                    st.dataframe(df_cols[["name", "type", "nullable"]], use_container_width=True)
                fks = t.get("foreign_keys", [])
                if fks:
                    st.caption("Clés étrangères :")
                    for fk in fks:
                        st.write(f"• {fk.get('constrained_columns')} → {fk.get('referred_table')}.{fk.get('referred_columns')}")

# ---------------------------------------------------------------------------
# Page : Traducteur SQL
# ---------------------------------------------------------------------------
elif page == "Traducteur SQL":
    st.title("Traducteur de données")

    if not st.session_state.connected:
        st.warning("Veuillez d'abord connecter une base de données.")
        st.stop()

    # Deux panneaux côte à côte
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Question en langage naturel")
        question = st.text_area(
            "Posez votre question métier",
            height=150,
            placeholder="Ex: Combien d'élèves ont payé leur dernière mensualité et validé les sessions du semestre précédent ?",
        )

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            translate_btn = st.button("Traduire en SQL", type="primary", use_container_width=True)
        with col_btn2:
            explain_btn = st.button("Expliquer la compréhension", use_container_width=True)

        if translate_btn and question:
            with st.spinner("Traduction en cours..."):
                payload = {
                    "question": question,
                    "source_id": st.session_state.connection_id or "default",
                    "dictionary_context": st.session_state.dictionary_context,
                }
                result = api_post("/translation/translate", payload)

            if result:
                st.session_state.last_translation = result
                if result.get("ambiguite"):
                    st.warning("⚠️ Ambiguïté détectée")
                    amb = result["ambiguite"]
                    st.write(amb.get("message", ""))
                    for opt in amb.get("options", []):
                        st.write(f"• {opt}")
                else:
                    st.success("Traduction générée")

        if explain_btn and question and st.session_state.last_translation:
            with st.spinner("Génération de l'explication..."):
                payload = {
                    "question": question,
                    "sql": st.session_state.last_translation.get("sql", ""),
                    "dictionary_context": st.session_state.dictionary_context,
                }
                expl = api_post("/translation/explain", payload)
                if expl:
                    st.session_state.last_explanation = expl

    with col_right:
        st.subheader("SQL généré")

        if st.session_state.last_translation:
            sql = st.session_state.last_translation.get("sql", "")
            st.code(sql, language="sql")

            if st.session_state.last_translation.get("explication"):
                st.info(f"Compréhension : {st.session_state.last_translation['explication']}")

            if st.button("Valider et exécuter", type="primary"):
                with st.spinner("Validation et exécution..."):
                    # Validation
                    val_payload = {
                        "sql": sql,
                        "allowed_tables": [t["name"] for t in st.session_state.dictionary_context.get("tables", [])],
                        "allowed_columns": {},
                    }
                    val_result = api_post("/security/validate", val_payload)

                    if val_result and val_result.get("valid"):
                        # Exécution
                        exec_payload = {
                            "sql": sql,
                            "allowed_tables": [t["name"] for t in st.session_state.dictionary_context.get("tables", [])],
                            "allowed_columns": {},
                            "max_rows": 1000,
                        }
                        exec_result = api_post("/security/execute", exec_payload)

                        if exec_result and exec_result.get("success"):
                            st.session_state.last_results = exec_result
                            st.success(f"{exec_result['row_count']} ligne(s) retournée(s) en {exec_result['execution_time_ms']} ms")
                            st.rerun()
                        else:
                            st.error("Échec de l'exécution")
                            if exec_result:
                                for e in exec_result.get("errors", []):
                                    st.write(f"• {e}")
                    else:
                        st.error("Requête non valide")
                        if val_result:
                            for e in val_result.get("errors", []):
                                st.write(f"• {e}")
        else:
            st.info("Aucun SQL généré pour le moment.")

    # Affichage de l'explication
    if st.session_state.get("last_explanation"):
        st.divider()
        st.subheader("Explication de la compréhension")
        expl = st.session_state.last_explanation
        st.write(f"**Résumé :** {expl.get('resume', '')}")
        if expl.get("concepts_identifies"):
            st.write(f"**Concepts identifiés :** {', '.join(expl['concepts_identifies'])}")
        if expl.get("tables_selectionnees"):
            st.write(f"**Tables sélectionnées :** {', '.join(expl['tables_selectionnees'])}")
        if expl.get("filtres_appliques"):
            st.write(f"**Filtres appliqués :** {', '.join(expl['filtres_appliques'])}")
        if expl.get("periodes_interpretees"):
            st.write(f"**Périodes interprétées :** {', '.join(expl['periodes_interpretees'])}")
        if expl.get("hypotheses"):
            st.write(f"**Hypothèses :** {', '.join(expl['hypotheses'])}")

    # Affichage des résultats
    if st.session_state.last_results and st.session_state.last_results.get("success"):
        st.divider()
        st.subheader("Résultats")

        results = st.session_state.last_results
        data = results.get("data", [])
        row_count = results.get("row_count", 0)
        exec_time = results.get("execution_time_ms", 0)

        st.caption(f"{row_count} ligne(s) • {exec_time} ms")

        if data:
            df = pd.DataFrame(data)

            # Onglets pour tableau et graphique
            tab_table, tab_graph = st.tabs(["Tableau", "Graphique"])

            with tab_table:
                st.dataframe(df, use_container_width=True)

                col_exp1, col_exp2 = st.columns(2)
                with col_exp1:
                    csv = df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "Exporter CSV",
                        data=csv,
                        file_name="resultats.csv",
                        mime="text/csv",
                    )
                with col_exp2:
                    if st.button("Enregistrer l'exploration"):
                        st.session_state.history.append(
                            {
                                "question": question if 'question' in locals() else "",
                                "sql": st.session_state.last_translation.get("sql", "") if st.session_state.last_translation else "",
                                "result_count": row_count,
                                "date": pd.Timestamp.now().isoformat(),
                            }
                        )
                        st.success("Exploration enregistrée")

            with tab_graph:
                st.subheader("Visualisation")
                if len(df.columns) >= 2:
                    x_col = st.selectbox("Colonne X", df.columns, key="graph_x")
                    y_col = st.selectbox("Colonne Y", df.columns, key="graph_y")
                    graph_type = st.selectbox("Type de graphique", ["Barres", "Courbe", "Circulaire"])

                    try:
                        if graph_type == "Barres":
                            fig = px.bar(df, x=x_col, y=y_col)
                        elif graph_type == "Courbe":
                            fig = px.line(df, x=x_col, y=y_col)
                        else:
                            fig = px.pie(df, names=x_col, values=y_col)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Impossible de générer le graphique : {e}")
                else:
                    st.info("Le résultat ne contient pas assez de colonnes pour un graphique.")
        else:
            st.info("La requête n'a retourné aucune ligne.")

# ---------------------------------------------------------------------------
# Page : Dictionnaire sémantique (simplifié)
# ---------------------------------------------------------------------------
elif page == "Dictionnaire sémantique":
    st.title("Dictionnaire sémantique")

    if not st.session_state.connected:
        st.warning("Veuillez d'abord connecter une base de données.")
        st.stop()

    st.subheader("Configuration métier")

    # Affichage des tables découvertes
    tables = st.session_state.dictionary_context.get("tables", [])
    if not tables:
        st.info("Aucune table découverte. Connectez une base de données d'abord.")
        st.stop()

    selected_table = st.selectbox(
        "Sélectionner une table",
        [t["name"] for t in tables],
    )

    if selected_table:
        table_data = next(t for t in tables if t["name"] == selected_table)

        with st.form("enrich_table_form"):
            st.write(f"### Table : {selected_table}")
            name_metier = st.text_input("Nom métier", value=selected_table)
            description = st.text_area("Description métier", value="")
            synonymes = st.text_input("Synonymes (séparés par des virgules)", value="")
            statut = st.selectbox("Statut de validation", ["brouillon", "validé"])

            if st.form_submit_button("Enregistrer"):
                st.success(f"Table '{selected_table}' enrichie (simulé localement).")

        st.divider()
        st.write("### Colonnes")
        for col in table_data.get("columns", []):
            with st.expander(f"📊 {col['name']} ({col['type']})"):
                with st.form(f"col_form_{col['name']}"):
                    desc_metier = st.text_input("Description métier", key=f"desc_{col['name']}")
                    syn = st.text_input("Synonymes", key=f"syn_{col['name']}")
                    type_sem = st.selectbox(
                        "Type sémantique",
                        ["identifiant", "texte", "nombre", "date", "montant", "statut", "catégorie"],
                        key=f"typesem_{col['name']}",
                    )
                    sensitive = st.checkbox("Colonne sensible", key=f"sens_{col['name']}")
                    autorise = st.checkbox("Autorisée dans les requêtes", value=True, key=f"auth_{col['name']}")

                    if st.form_submit_button("Enregistrer colonne"):
                        st.success(f"Colonne '{col['name']}' enrichie.")

# ---------------------------------------------------------------------------
# Page : Historique
# ---------------------------------------------------------------------------
elif page == "Historique":
    st.title("Historique des explorations")

    if not st.session_state.history:
        st.info("Aucune exploration enregistrée pour le moment.")
    else:
        for i, entry in enumerate(reversed(st.session_state.history)):
            with st.expander(f"Exploration {len(st.session_state.history) - i}"):
                st.write(f"**Question :** {entry.get('question', '')}")
                st.code(entry.get("sql", ""), language="sql")
                st.write(f"**Lignes retournées :** {entry.get('result_count', 0)}")
                st.write(f"**Date :** {entry.get('date', '')}")
                if st.button("Relancer", key=f"relancer_{i}"):
                    st.info("Fonctionnalité de relance à implémenter avec l'API d'historique.")
