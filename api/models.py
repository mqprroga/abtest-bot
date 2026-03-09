from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Experiment(Base):
    __tablename__ = 'experiments'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String)
    variants = Column(JSON)  # ['red_button', 'green_button', 'blue_button']
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer)  # Telegram user_id
    
    # Связи
    assignments = relationship("Assignment", back_populates="experiment", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="experiment", cascade="all, delete-orphan")

class Assignment(Base):
    __tablename__ = 'assignments'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)  # ID пользователя в вашей системе
    experiment_id = Column(Integer, ForeignKey('experiments.id'))
    variant = Column(String, nullable=False)
    assigned_at = Column(DateTime, default=datetime.utcnow)
    
    experiment = relationship("Experiment", back_populates="assignments")

class Event(Base):
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    experiment_id = Column(Integer, ForeignKey('experiments.id'))
    variant = Column(String, nullable=False)
    event_type = Column(String)  # 'click', 'view', 'conversion'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    experiment = relationship("Experiment", back_populates="events")