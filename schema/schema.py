from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class CategorySerializer(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class TagSerializer(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class TaskShortSerializer(BaseModel):
    id: int
    title: str = Field(..., max_length=100)
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TaskDetailSerializer(BaseModel):
    id: int
    title: str = Field(..., max_length=100)
    description: Optional[str] = None
    is_completed: bool
    created_at: datetime


    category: Optional[CategorySerializer] = None
    tags: List[TagSerializer] = []

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str = Field(..., max_length=100)
    description: Optional[str] = None
    category_id: Optional[int] = None
    tag_ids: List[int] = []


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    is_completed: Optional[bool] = None
    category_id: Optional[int] = None
    tag_ids: Optional[List[int]] = None