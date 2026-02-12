import mysql.connector

print("Début du test de connexion MySQL")

try:
    conn = mysql.connector.connect(
        user="root",
        password="",
        host="localhost",      
        port=3306,
        database="production",
        connection_timeout=5  
    )
    print("✅ Connexion MySQL réussie via Python")
    conn.close()
except Exception as e:
    print("❌ Erreur connexion MySQL:", e)

print("Fin du test")
