from db.database import SessionLocal
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas.taskCreation import TaskCreation
from schemas.taskUpdate import TaskUpdate
from sqlalchemy.orm import Session
from crud.task import *
import logging

logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI(
    title="API de gestion des tâches",
    description="""
        Cette application permet de :
        - Lister les tâches
        - Récupérer les détails d'une tâche
        - Ajouter une tâche
        - Mettre à jour une tâche
        - Supprimer une tâche
    """,
)

origins = [
    'http://127.0.0.1:5500'
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

@app.get(
    "/taches/",
    summary="Récupérer toutes les tâches",
    description="Toutes les tâche de la BDD se retrouve dans un JSON",
    response_description="Liste de toutes les tâche au format JSON",
)
def getAllTache(db: Session = Depends(get_db)):
    try:
        tasks = getAllTask(db)
        return tasks
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.get("/taches/{tache_id}")
def getTache(tache_id: int, db: Session = Depends(get_db)):
    try:
        task = getTaskById(db, tache_id)
        if not task:
            raise HTTPException(status_code=404, detail="Tache non trouvée")
        return task
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.post("/taches/")
def createTache(t: TaskCreation, db: Session = Depends(get_db)):
    try:
        created_task = createTask(db, t)
        return created_task
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")

@app.put("/taches/{tache_id}")
def updateTache(tache_id: int, t: TaskUpdate, db: Session = Depends(get_db)):
    try:
        updated_task = updateTask(db, tache_id, t)
    except Exception:
        db.rollback()
        logger.exception("Erreur pendant la modification de la tâche %s", tache_id)
        raise HTTPException(status_code=500, detail="Erreur interne")

    if not updated_task:
        raise HTTPException(status_code=404, detail="Tache non trouvée")
    return updated_task

@app.delete("/taches/{tache_id}")
def deleteTache(tache_id: int, db: Session = Depends(get_db)):
    try:
        deleted = deleteTask(db, tache_id)
    except Exception:
        raise HTTPException(status_code=500, detail="Erreur interne")
    if not deleted:
        raise HTTPException(status_code=404, detail="Tâche non trouvée")
    return {"message": "La tache a été supprimée avec succès", "id": tache_id}

