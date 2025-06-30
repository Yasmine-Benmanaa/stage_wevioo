from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pymysql

app = FastAPI()

MYSQL_USER = "root"
MYSQL_PASSWORD = ""
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = "3306"
MYSQL_DB = "production"

DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

last_update_time = None  # Variable globale pour suivre la dernière mise à jour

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
    except Exception as e:
        print(f"❌ Erreur pendant la mise à jour : {e}")
    finally:
        db.close()

scheduler = BackgroundScheduler()
# ✅ Déclenche tous les jours à minuit
scheduler.add_job(update_dataset, trigger=CronTrigger(hour=0, minute=0))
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
