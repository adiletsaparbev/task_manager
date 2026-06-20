from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from data_base.database import get_db
from models.models import Task, Tag, Category
from schema.schema import TaskShortSerializer, TaskDetailSerializer, TaskCreate, TaskUpdate


router = APIRouter(prefix="/tasks", tags=["Tasks"])



@router.get("/", response_model=List[TaskShortSerializer])
async def get_all_tasks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task))
    return result.scalars().all()



@router.get("/{task_id}", response_model=TaskDetailSerializer)
async def get_task_detail(task_id: int, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Task)
        .options(selectinload(Task.category), selectinload(Task.tags))
        .where(Task.id == task_id)
    )
    result = await db.execute(stmt)
    task = result.scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task



@router.post("/", response_model=TaskDetailSerializer, status_code=status.HTTP_201_CREATED)
async def create_task(payload: TaskCreate, db: AsyncSession = Depends(get_db)):
    if payload.category_id:
        category_result = await db.execute(select(Category).where(Category.id == payload.category_id))
        if not category_result.scalars().first():
            raise HTTPException(status_code=400, detail="Указанная категория не существует")


    new_task = Task(
        title=payload.title,
        description=payload.description,
        category_id=payload.category_id
    )


    if payload.tag_ids:
        tag_result = await db.execute(select(Tag).where(Tag.id.in_(payload.tag_ids)))
        existing_tags = tag_result.scalars().all()
        new_task.tags = list(existing_tags)

    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)


    stmt = select(Task).options(selectinload(Task.category), selectinload(Task.tags)).where(Task.id == new_task.id)
    res = await db.execute(stmt)
    return res.scalars().first()



@router.put("/{task_id}", response_model=TaskDetailSerializer)
async def update_task(task_id: int, payload: TaskUpdate, db: AsyncSession = Depends(get_db)):
    stmt = select(Task).options(selectinload(Task.tags)).where(Task.id == task_id)
    result = await db.execute(stmt)
    task = result.scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")


    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.is_completed is not None:
        task.is_completed = payload.is_completed
    if payload.category_id is not None:
        task.category_id = payload.category_id



    if payload.tag_ids is not None:
        tag_result = await db.execute(select(Tag).where(Tag.id.in_(payload.tag_ids)))
        task.tags = list(tag_result.scalars().all())

    await db.commit()
    await db.refresh(task)


    stmt_full = select(Task).options(selectinload(Task.category), selectinload(Task.tags)).where(Task.id == task.id)
    res = await db.execute(stmt_full)
    return res.scalars().first()


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    await db.delete(task)
    await db.commit()
    return None