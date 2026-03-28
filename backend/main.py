from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2
import os

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fonction pour se connecter à la DB (utilise les variables d'environnement pour AWS)
def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "tododb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "password123"),
        port=os.getenv("DB_PORT", "5432")
    )

class Task(BaseModel):
    title: str

@app.get("/tasks")
def get_tasks():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM tasks ORDER BY id ASC')
        tasks = cur.fetchall()
        cur.close()
        conn.close()
        # Formater les résultats
        return [{"id": t[0], "title": t[1], "completed": t[2]} for t in tasks]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tasks")
def create_task(task: Task):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, completed',
            (task.title,)
        )
        new_task = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        return {"id": new_task[0], "title": new_task[1], "completed": new_task[2]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))