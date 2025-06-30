import pymysql

print("Début du test de connexion avec PyMySQL")

try:
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="production",
        port=3306,
        connect_timeout=5
    )
    print("✅ Connexion réussie avec PyMySQL")
    conn.close()
except Exception as e:
    print("❌ Erreur connexion PyMySQL:", e)

print("Fin du test PyMySQL")
