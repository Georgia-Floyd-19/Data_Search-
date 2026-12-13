"""
Script de vérification de la base interne de DataSearch.
Liste toutes les tables et leur contenu sans nécessiter psql.
"""
import psycopg2
import sys


def main():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            dbname="datasearch",
            user="datasearch",
            password="datasearch",
        )
    except psycopg2.OperationalError as e:
        print("ERREUR : Impossible de se connecter à la base de données interne.")
        print("Vérifiez que Docker est lance et que le conteneur db tourne :")
        print("  docker-compose up -d db")
        print(f"\nDetaille de l'erreur : {e}")
        sys.exit(1)

    cur = conn.cursor()

    # Lister toutes les tables
    cur.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema='public' ORDER BY table_name;"
    )
    tables = cur.fetchall()

    if not tables:
        print("Aucune table trouvee dans la base 'datasearch'.")
        cur.close()
        conn.close()
        return

    print(f"\n{len(tables)} table(s) trouvee(s) dans la base 'datasearch' :\n")

    for (table_name,) in tables:
        # Compter les enregistrements
        cur.execute(f'SELECT COUNT(*) FROM "{table_name}";')
        count = cur.fetchone()[0]
        print(f"--- {table_name} ({count} enregistrement(s)) ---")

        # Afficher les colonnes
        cur.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            f"WHERE table_name='{table_name}' ORDER BY ordinal_position;"
        )
        columns = cur.fetchall()
        if columns:
            col_names = [c[0] for c in columns]
            print("  Colonnes :", ", ".join(col_names))

        # Afficher les 5 premiers enregistrements
        if count > 0:
            cur.execute(f'SELECT * FROM "{table_name}" LIMIT 5;')
            rows = cur.fetchall()
            for row in rows:
                print("  ", row)
        print()

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()