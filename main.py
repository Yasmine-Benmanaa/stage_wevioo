from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pymysql
import yagmail
import pandas as pd

app = FastAPI()

MYSQL_USER = "root"
MYSQL_PASSWORD = ""
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = "3306"
MYSQL_DB = "production"

DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

last_update_time = None  

@app.get("/")
def read_root():
    return {"message": "Bonjour, bienvenue dans mon API FastAPI!"}

@app.get("/data")
def read_data():
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT * FROM production_data"))
        rows = result.mappings().all()
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/ping")
def ping():
    return {"status": "ok"}

def update_dataset():
    global last_update_time
    print("⏳ Mise à jour automatique des données...")
    db = SessionLocal()
    try:
        query = """
        INSERT INTO production_summary (date_reception, physical_state, count)
        SELECT
            DATE(DATE_RECEPTION) AS date_reception,
            PHYSICAL_STATE,
            COUNT(*) AS count
        FROM production_data
        GROUP BY
            DATE(DATE_RECEPTION),
            PHYSICAL_STATE
        ON DUPLICATE KEY UPDATE
            count = VALUES(count);
        """
        print("Exécution de la requête SQL...")
        result = db.execute(text(query))
        db.commit()
        print(f"✅ Mise à jour réussie. Lignes affectées : {result.rowcount}")
        last_update_time = datetime.now()

        # Générer et envoyer le rapport par mail
        filepath = generate_report()
        if filepath:
            send_email_with_report(filepath)

    except Exception as e:
        print(f"❌ Erreur pendant la mise à jour : {e}")
    finally:
        db.close()


scheduler = BackgroundScheduler()
# ✅ Déclenche tous les jours à minuit
scheduler.add_job(update_dataset, trigger=CronTrigger(hour=8, minute=0))
scheduler.start()

@app.api_route("/update", methods=["GET", "POST"])
def force_update():
    update_dataset()
    return {"message": "Mise à jour exécutée."}

@app.get("/last-update")
def get_last_update():
    if last_update_time:
        return {"last_update": last_update_time.strftime("%Y-%m-%d %H:%M:%S")}
    else:
        return {"last_update": "Jamais mise à jour effectuée"}

@app.get("/summary")
def read_summary():
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT * FROM production_summary ORDER BY date_reception DESC"))
        rows = result.mappings().all()
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

def generate_report():
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT * FROM production_summary ORDER BY date_reception DESC"))
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=result.keys())
        filename = "rapport_production.csv"
        df.to_csv(filename, index=False)
        print(f"📄 Rapport généré : {filename}")
        return filename
    except Exception as e:
        print(f"❌ Erreur génération rapport : {e}")
        return None
    finally:
        db.close()
def send_email_with_report(filepath):
    EMAIL_SENDER = "yasminebenmanaa973@gmail.com"       # Remplace par ton email
    EMAIL_PASSWORD = "qods ipgn dymi nfgn"    # Mot de passe application Gmail
    EMAIL_RECEIVER = "yassbenmanaa@gmail.com" # Destinataire du mail

    try:
        yag = yagmail.SMTP(EMAIL_SENDER, EMAIL_PASSWORD)
        subject = "📊 Rapport de Production Automatique"
        contents = "Bonjour,\n\nVeuillez trouver ci-joint le rapport de production.\n\nCordialement."
        yag.send(to=EMAIL_RECEIVER, subject=subject, contents=contents, attachments=filepath)
        print("✅ Rapport envoyé par mail.")
    except Exception as e:
        print(f"❌ Erreur envoi mail : {e}")

@app.get("/send-report")
def send_report_now():
    filepath = generate_report()
    if filepath:
        send_email_with_report(filepath)
        return {"message": "Rapport généré et envoyé par mail."}
    else:
        raise HTTPException(status_code=500, detail="Erreur lors de la génération du rapport")
