from db.database import SessionLocal
from fastapi import Depends, FastAPI, HTTPException
from schemas.taskCreation import TaskCreation
from schemas.taskUpdate import TaskUpdate
from sqlalchemy.orm import Session
from crud.task import *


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
        updated_task = updateTask(t, tache_id, db)
        if not updated_task:
            raise HTTPException(status_code=404, detail="Tache non trouvée")
        return updated_task
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.delete("/taches/{tache_id}")
def deleteTache(tache_id: int, db: Session = Depends(get_db)):
    try:
        deleted = deleteTask(db, tache_id)
    except Exception:
        raise HTTPException(status_code=500, detail="Erreur interne")
    if not deleted:
        raise HTTPException(status_code=404, detail="Tâche non trouvée")
    return {"message": "La tache a été supprimée avec succès", "id": tache_id}

