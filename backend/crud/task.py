from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.logging_config import get_logger
from models.task import Task
from models.user import Role, User
from schemas.taskCreation import TaskCreation
from schemas.taskUpdate import TaskUpdate

logger = get_logger("crud.task")


def createTask(db: Session, task: TaskCreation, current_user: User) -> Task:
    try:
        db_task = Task(
            titre=task.titre,
            description=task.description,
            etat=task.etat.value,
            dateEch=task.dateEch,
            dateCre=task.dateCre,
            dateMaj=task.dateMaj,
            user_id=current_user.id,
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        logger.info("Tâche créée : id=%s user_id=%s", db_task.id, current_user.id)
        return db_task
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erreur BDD lors de la création d'une tâche pour user_id=%s", current_user.id)
        raise


def getAllTask(db: Session, current_user: User) -> list[Task]:
    query = db.query(Task)
    if current_user.role != Role.ADMIN:
        query = query.filter(Task.user_id == current_user.id)
    tasks = query.order_by(Task.id).all()
    logger.debug("Liste des tâches récupérée : count=%s user_id=%s role=%s", len(tasks), current_user.id, current_user.role)
    return tasks


def getTaskById(db: Session, task_id: int, current_user: User) -> Task | None:
    db_task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )
    logger.debug("Lecture tâche id=%s user_id=%s trouvée=%s", task_id, current_user.id, bool(db_task))
    return db_task


def updateTask(db: Session, task_id: int, task: TaskUpdate, current_user: User) -> Task | None:
    try:
        db_tache = (
            db.query(Task)
            .filter(Task.id == task_id, Task.user_id == current_user.id)
            .first()
        )
        if not db_tache:
            return None

        for cle, valeur in task.model_dump(exclude_unset=True).items():
            setattr(db_tache, cle, valeur.value if cle == "etat" else valeur)

        db.commit()
        db.refresh(db_tache)
        logger.info("Tâche modifiée : id=%s user_id=%s", db_tache.id, current_user.id)
        return db_tache
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erreur BDD lors de la modification de la tâche id=%s", task_id)
        raise


def deleteTask(db: Session, task_id: int, current_user: User) -> bool | None:
    try:
        db_task = (
            db.query(Task)
            .filter(Task.id == task_id, Task.user_id == current_user.id)
            .first()
        )
        if not db_task:
            return None

        db.delete(db_task)
        db.commit()
        logger.info("Tâche supprimée : id=%s user_id=%s", task_id, current_user.id)
        return True
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erreur BDD lors de la suppression de la tâche id=%s", task_id)
        raise
