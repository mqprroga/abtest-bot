from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Experiment, Assignment, Event
import schemas
import json
from datetime import datetime
import random

class ExperimentCRUD:
    
    @staticmethod
    def create_experiment(db: Session, experiment: schemas.ExperimentCreate):
        """Создает новый эксперимент"""
        db_exp = Experiment(
            name=experiment.name,
            description=experiment.description,
            variants=json.dumps(experiment.variants),
            created_by=experiment.created_by
        )
        db.add(db_exp)
        db.commit()
        db.refresh(db_exp)
        return db_exp
    
    @staticmethod
    def get_experiment(db: Session, experiment_id: int):
        """Получает эксперимент по ID"""
        return db.query(Experiment).filter(Experiment.id == experiment_id).first()
    
    @staticmethod
    def get_user_experiments(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        """Получает эксперименты пользователя"""
        return db.query(Experiment).filter(
            Experiment.created_by == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_all_experiments(db: Session, skip: int = 0, limit: int = 100):
        """Получает все эксперименты (для админа)"""
        return db.query(Experiment).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_experiment(db: Session, experiment_id: int, update_data: schemas.ExperimentUpdate):
        """Обновляет эксперимент"""
        db_exp = ExperimentCRUD.get_experiment(db, experiment_id)
        if db_exp:
            update_dict = update_data.dict(exclude_unset=True)
            for key, value in update_dict.items():
                setattr(db_exp, key, value)
            db.commit()
            db.refresh(db_exp)
        return db_exp
    
    @staticmethod
    def delete_experiment(db: Session, experiment_id: int):
        """Удаляет эксперимент"""
        db_exp = ExperimentCRUD.get_experiment(db, experiment_id)
        if db_exp:
            db.delete(db_exp)
            db.commit()
            return True
        return False

class AssignmentCRUD:
    
    @staticmethod
    def get_assignment(db: Session, experiment_id: int, user_id: int):
        """Получает назначение пользователя"""
        return db.query(Assignment).filter(
            Assignment.experiment_id == experiment_id,
            Assignment.user_id == user_id
        ).first()
    
    @staticmethod
    def create_assignment(db: Session, experiment_id: int, user_id: int):
        """Создает новое назначение"""
        experiment = ExperimentCRUD.get_experiment(db, experiment_id)
        if not experiment or not experiment.is_active:
            return None
        
        variants = json.loads(experiment.variants)
        # Простое случайное распределение
        variant = random.choice(variants)
        
        db_assignment = Assignment(
            user_id=user_id,
            experiment_id=experiment_id,
            variant=variant
        )
        db.add(db_assignment)
        db.commit()
        db.refresh(db_assignment)
        return db_assignment
    
    @staticmethod
    def get_or_create_assignment(db: Session, experiment_id: int, user_id: int):
        """Получает существующее назначение или создает новое"""
        assignment = AssignmentCRUD.get_assignment(db, experiment_id, user_id)
        if assignment:
            return assignment
        
        return AssignmentCRUD.create_assignment(db, experiment_id, user_id)

class EventCRUD:
    
    @staticmethod
    def create_event(db: Session, event: schemas.EventCreate):
        """Создает событие"""
        # Проверяем, что такое назначение существует
        assignment = AssignmentCRUD.get_assignment(
            db, event.experiment_id, event.user_id
        )
        
        if not assignment:
            # Если нет назначения, создаем его
            assignment = AssignmentCRUD.create_assignment(
                db, event.experiment_id, event.user_id
            )
            if not assignment:
                return None
        
        db_event = Event(
            user_id=event.user_id,
            experiment_id=event.experiment_id,
            variant=assignment.variant,
            event_type=event.event_type
        )
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event
    
    @staticmethod
    def get_experiment_stats(db: Session, experiment_id: int):
        """Получает статистику по эксперименту"""
        # Получаем уникальных пользователей по вариантам
        users_by_variant = db.query(
            Event.variant,
            func.count(func.distinct(Event.user_id)).label('users')
        ).filter(Event.experiment_id == experiment_id).group_by(Event.variant).all()
        
        # Получаем просмотры по вариантам
        views_by_variant = db.query(
            Event.variant,
            func.count().label('views')
        ).filter(
            Event.experiment_id == experiment_id,
            Event.event_type == 'view'
        ).group_by(Event.variant).all()
        
        # Получаем клики по вариантам
        clicks_by_variant = db.query(
            Event.variant,
            func.count().label('clicks')
        ).filter(
            Event.experiment_id == experiment_id,
            Event.event_type == 'click'
        ).group_by(Event.variant).all()
        
        # Собираем статистику
        stats = {}
        
        # Словари для быстрого доступа
        users_dict = {v: u for v, u in users_by_variant}
        views_dict = {v: c for v, c in views_by_variant}
        clicks_dict = {v: c for v, c in clicks_by_variant}
        
        # Все уникальные варианты
        all_variants = set(users_dict.keys()) | set(views_dict.keys()) | set(clicks_dict.keys())
        
        for variant in all_variants:
            users = users_dict.get(variant, 0)
            views = views_dict.get(variant, 0)
            clicks = clicks_dict.get(variant, 0)
            
            stats[variant] = {
                'users': users,
                'views': views,
                'clicks': clicks,
                'conversion': round(clicks / views * 100, 2) if views > 0 else 0
            }
        
        return stats