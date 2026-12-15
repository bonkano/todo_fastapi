from models.task import Task
from schemas.taskCreation import TaskCreation
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

def createTask(db: Session, task: TaskCreation):
    try:
        db_task = Task(titre = task.titre,
                    description = task.description,
                    etat = task.etat.value,
                    dateEch = task.dateEch,
                    dateCre = task.dateCre,
                    dateMaj = task.dateMaj
                    )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task
    except SQLAlchemyError as e:
        db.rollback()
        raise

def getAllTask(db: Session):
    try:
        tasks = db.query(Task).all()
        return tasks
    except SQLAlchemyError:
        raise
def getTaskById(db: Session, task_id: int):
    try:
        db_task = db.query(Task).filter(Task.id == task_id).first()
        return db_task
    except SQLAlchemyError:
        raise

def updateTask(db: Session, task_id: int, task: TaskCreation):
    try:
        db_tache = db.query(Tache).filter(Tache.id == task_id).first()
        if not db_tache:
            return None
        for cle, valeur in task.dict(exclude_unset=True).items():
            if cle == "etat":
                setattr(db_tache, cle, valeur.value)
            else:
                setattr(db_tache, cle, valeur)

        db.commit()
        db.refresh(db_tache)
        return db_tache
    except SQLAlchemyError:
        db.rollback()
        raise

def deleteTask(db: Session, task_id: int):
    try:
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            return None
        db.delete(db_task)
        db.commit()
        return True
    except SQLAlchemyError:
        db.rollback()
        raise

