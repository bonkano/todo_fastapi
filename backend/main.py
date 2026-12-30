import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.routes import router as auth_router
from core.config import settings
from core.logging_config import get_logger, setup_logging
from crud.task import (
    createTask,
    deleteTask,
    getAllTask,
    getTaskById,
    updateTask,
)
from db.database import get_db
from models.user import User
from schemas.taskCreation import TaskCreation
from schemas.taskDto import TaskDto
from schemas.taskUpdate import TaskUpdate

setup_logging()
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Démarrage de l'API (%s)", settings.APP_TITLE)
    yield
    logger.info("Arrêt de l'API")


app = FastAPI(
    title=settings.APP_TITLE,
    description="""
        Cette application permet de :
        - Lister les tâches
        - Récupérer les détails d'une tâche
        - Ajouter une tâche
        - Mettre à jour une tâche
        - Supprimer une tâche
    """,
    lifespan=lifespan,
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Journalise chaque requête HTTP avec son statut et sa durée d'exécution."""
    start_time = time.perf_counter()
    client_host = request.client.host if request.client else "-"
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "%s %s | 500 | %.2f ms | client=%s",
            request.method,
            request.url.path,
            duration_ms,
            client_host,
        )
        return JSONResponse(status_code=500, content={"detail": "Erreur interne"})

    duration_ms = (time.perf_counter() - start_time) * 1000
    log_level = logger.warning if response.status_code >= 400 else logger.info
    log_level(
        "%s %s | %s | %.2f ms | client=%s",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
        client_host,
    )
    return response


# Ajouté après log_requests pour être le middleware le plus externe
# et garantir la présence des en-têtes CORS même en cas d'erreur 500.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router, prefix="/auth", tags=["auth"])


@app.get(
    "/taches/",
    summary="Récupérer toutes les tâches",
    description="Toutes les tâche de la BDD se retrouve dans un JSON",
    response_description="Liste de toutes les tâche au format JSON",
    response_model=list[TaskDto],
)
def getAllTache(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return getAllTask(db, current_user)
    except Exception:
        logger.exception("Erreur lors de la récupération des tâches pour user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.get("/taches/{tache_id}", response_model=TaskDto)
def getTache(
    tache_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        task = getTaskById(db, tache_id, current_user)
    except Exception:
        logger.exception("Erreur lors de la récupération de la tâche id=%s", tache_id)
        raise HTTPException(status_code=500, detail="Erreur interne")

    if not task:
        raise HTTPException(status_code=404, detail="Tache non trouvée")
    return task


@app.post("/taches/", response_model=TaskDto)
def createTache(
    t: TaskCreation,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return createTask(db, t, current_user)
    except Exception:
        logger.exception("Erreur lors de la création de tâche pour user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Erreur interne")


@app.put("/taches/{tache_id}", response_model=TaskDto)
def updateTache(
    tache_id: int,
    t: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        updated_task = updateTask(db, tache_id, t, current_user)
    except Exception:
        db.rollback()
        logger.exception("Erreur pendant la modification de la tâche id=%s", tache_id)
        raise HTTPException(status_code=500, detail="Erreur interne")

    if not updated_task:
        raise HTTPException(status_code=404, detail="Tache non trouvée")
    return updated_task


@app.delete("/taches/{tache_id}")
def deleteTache(
    tache_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        deleted = deleteTask(db, tache_id, current_user)
    except Exception:
        logger.exception("Erreur pendant la suppression de la tâche id=%s", tache_id)
        raise HTTPException(status_code=500, detail="Erreur interne")

    if not deleted:
        raise HTTPException(status_code=404, detail="Tâche non trouvée")
    return {"message": "La tache a été supprimée avec succès", "id": tache_id}
