from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Queue

router = APIRouter(
    prefix="/api/queues",
    tags=["Queues"]
)


@router.get("/")
def get_queues(db: Session = Depends(get_db)):
    queues = db.query(Queue).order_by(Queue.id.asc()).all()

    return [
        {
            "id": queue.id,
            "name": queue.name
        }
        for queue in queues
    ]