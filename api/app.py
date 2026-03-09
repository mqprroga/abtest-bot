from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import schemas
import crud
from database import SessionLocal, get_db, engine
from models import Base, Experiment, Event
import os
from datetime import datetime, timedelta
import logging
from sqlalchemy.orm import Session

# Создаем таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AB Test API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============= ЭКСПЕРИМЕНТЫ =============

@app.post("/api/experiments", response_model=schemas.ExperimentResponse)
async def create_experiment(
    experiment: schemas.ExperimentCreate,
    db: Session = Depends(get_db)
):
    """Создает новый эксперимент"""
    logger.info(f"Creating experiment: {experiment.name} by user {experiment.created_by}")
    return crud.ExperimentCRUD.create_experiment(db, experiment)

@app.get("/api/experiments/{experiment_id}", response_model=schemas.ExperimentResponse)
async def get_experiment(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    """Получает эксперимент по ID"""
    experiment = crud.ExperimentCRUD.get_experiment(db, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment

@app.get("/api/users/{user_id}/experiments", response_model=List[schemas.ExperimentResponse])
async def get_user_experiments(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Получает эксперименты пользователя"""
    return crud.ExperimentCRUD.get_user_experiments(db, user_id, skip, limit)

@app.patch("/api/experiments/{experiment_id}", response_model=schemas.ExperimentResponse)
async def update_experiment(
    experiment_id: int,
    update_data: schemas.ExperimentUpdate,
    db: Session = Depends(get_db)
):
    """Обновляет эксперимент"""
    experiment = crud.ExperimentCRUD.update_experiment(db, experiment_id, update_data)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment

@app.delete("/api/experiments/{experiment_id}")
async def delete_experiment(
    experiment_id: int,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """Удаляет эксперимент (проверка прав владельца)"""
    experiment = crud.ExperimentCRUD.get_experiment(db, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    # Проверяем права (владелец или админ - упрощенно)
    if experiment.created_by != user_id:
        # В реальном приложении тут проверка на админа
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    success = crud.ExperimentCRUD.delete_experiment(db, experiment_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete experiment")
    
    return {"status": "deleted"}

# ============= НАЗНАЧЕНИЯ =============

@app.get("/api/experiments/{experiment_id}/assign/{user_id}")
async def assign_variant(
    experiment_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Назначает вариант пользователю или возвращает существующий"""
    assignment = crud.AssignmentCRUD.get_or_create_assignment(db, experiment_id, user_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Experiment not active or not found")
    
    return {"variant": assignment.variant}

# ============= СОБЫТИЯ =============

@app.post("/api/events", response_model=schemas.EventResponse)
async def track_event(
    event: schemas.EventCreate,
    db: Session = Depends(get_db)
):
    """Отслеживает событие (просмотр, клик и т.д.)"""
    db_event = crud.EventCRUD.create_event(db, event)
    if not db_event:
        raise HTTPException(status_code=400, detail="Failed to track event")
    return db_event

@app.get("/api/experiments/{experiment_id}/stats")
async def get_experiment_stats(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    """Получает статистику эксперимента"""
    # Проверяем существование эксперимента
    experiment = crud.ExperimentCRUD.get_experiment(db, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    stats = crud.EventCRUD.get_experiment_stats(db, experiment_id)
    return stats

# ============= АДМИНКА =============

@app.get("/api/admin/experiments", response_model=List[schemas.ExperimentResponse])
async def get_all_experiments(
    admin_key: str = Query(...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Получает все эксперименты (для админа)"""
    # Простая проверка админ-ключа
    if admin_key != os.getenv("ADMIN_KEY", "secret"):
        raise HTTPException(status_code=403, detail="Invalid admin key")
    
    return crud.ExperimentCRUD.get_all_experiments(db, skip, limit)

@app.get("/api/admin/system/stats")
async def get_system_stats(
    admin_key: str = Query(...),
    db: Session = Depends(get_db)
):
    """Получает системную статистику"""
    if admin_key != os.getenv("ADMIN_KEY", "secret"):
        raise HTTPException(status_code=403, detail="Invalid admin key")
    
    # Общая статистика
    total_experiments = db.query(Experiment).count()
    total_events = db.query(Event).count()
    total_users = db.query(Event.user_id).distinct().count()
    
    # Активность за последние 24 часа
    day_ago = datetime.utcnow() - timedelta(days=1)
    events_24h = db.query(Event).filter(Event.created_at > day_ago).count()
    
    return {
        "total_experiments": total_experiments,
        "total_events": total_events,
        "total_users": total_users,
        "events_last_24h": events_24h,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.on_event("startup")
async def startup():
    logger.info("API started")

@app.on_event("shutdown")
async def shutdown():
    logger.info("API shutting down")