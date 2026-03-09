from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from datetime import datetime

class ExperimentBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    variants: List[str] = Field(..., min_items=2, max_items=10)
    
    @validator('variants')
    def variants_must_be_unique(cls, v):
        if len(v) != len(set(v)):
            raise ValueError('Варианты должны быть уникальными')
        return v

class ExperimentCreate(ExperimentBase):
    created_by: int

class ExperimentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class ExperimentResponse(ExperimentBase):
    id: int
    is_active: bool
    created_at: datetime
    created_by: int
    
    class Config:
        from_attributes = True

class EventCreate(BaseModel):
    user_id: int
    experiment_id: int
    variant: str
    event_type: str = Field(..., pattern='^(view|click|conversion)$')  # ИСПРАВЛЕНО!
    
class EventResponse(BaseModel):
    id: int
    user_id: int
    experiment_id: int
    variant: str
    event_type: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class AssignmentResponse(BaseModel):
    user_id: int
    experiment_id: int
    variant: str
    assigned_at: datetime

class VariantStats(BaseModel):
    users: int
    views: int
    clicks: int
    conversion: float

class ExperimentStats(BaseModel):
    experiment_id: int
    total_users: int
    variants: Dict[str, VariantStats]