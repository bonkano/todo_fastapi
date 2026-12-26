from schemas.taskDto import TaskDto
from db.database import SessionLocal
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas.taskCreation import TaskCreation
from schemas.taskUpdate import TaskUpdate
from models.user import User
from db.database import get_db
from sqlalchemy.orm import Session
from crud.task import *
import logging
from auth.routes import router as auth_router
from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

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
app.include_router(auth_router, prefix='/auth', tags=['auth'])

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
    response_model=list[TaskDto]
)
def getAllTache(current_user : User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        tasks = getAllTask(db, current_user)
        return tasks
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.get("/taches/{tache_id}")
def getTache(tache_id: int, current_user : User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        task = getTaskById(db, tache_id, current_user)
        if not task:
            raise HTTPException(status_code=404, detail="Tache non trouvée")
        return task
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.post("/taches/", response_model=TaskDto)
def createTache(t: TaskCreation, current_user : User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        created_task = createTask(db, t, current_user)
        return created_task
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne")

@app.put("/taches/{tache_id}")
def updateTache(tache_id: int, t: TaskUpdate, current_user : User = Depends(get_current_user),  db: Session = Depends(get_db)):
    try:
        updated_task = updateTask(db, tache_id, t, current_user)
    except Exception:
        db.rollback()
        logger.exception("Erreur pendant la modification de la tâche %s", tache_id)
        raise HTTPException(status_code=500, detail="Erreur interne")

    if not updated_task:
        raise HTTPException(status_code=404, detail="Tache non trouvée")
    return updated_task

@app.delete("/taches/{tache_id}")
def deleteTache(tache_id: int, current_user : User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        deleted = deleteTask(db, tache_id, current_user)
    except Exception:
        raise HTTPException(status_code=500, detail="Erreur interne")
    if not deleted:
        raise HTTPException(status_code=404, detail="Tâche non trouvée")
    return {"message": "La tache a été supprimée avec succès", "id": tache_id}

