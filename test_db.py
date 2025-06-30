print("Début du script test_db.py")

from sqlalchemy import create_engine, text

MYSQL_USER = "root"
MYSQL_PASSWORD = ""
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = "3306"
MYSQL_DB = "production"

DATABASE_URL = f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
print(f"Connexion à la base avec URL : {DATABASE_URL}")

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        print("Connexion à la base réussie")
        result = connection.execute(text("SELECT * FROM production_data LIMIT 5"))
        rows = list(result)
        print(f"Nombre de lignes récupérées : {len(rows)}")
        if rows:
            for row in rows:
                print(dict(row))
        else:
            print("Aucune donnée trouvée dans la table 'production_data'.")
except Exception as e:
    print("Erreur base de données:", e)
