#Импорты
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select
from db import SessionDep
from models import *
from auth import AuthHandler

router = APIRouter(prefix="/api/categories", tags=["Categories"])
auth_handler = AuthHandler()

#Получение всех категорий
@router.get("/", response_model=list[CategoryPublic])
def get_categories(session: SessionDep):
    return session.exec(select(Category)).all()

#Получение одной категории
@router.get("/{category_id}", response_model=CategoryPublic)
def get_category(category_id: int, session: SessionDep):
    cat = session.get(Category, category_id)
    if not cat:
        raise HTTPException(404, "Категория не найдена")
    return cat

#Создание категории
@router.post("/", response_model=CategoryPublic, status_code=201)
def create_category(cat_in: CategoryCreate, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    if token.get('rol') != "Администратор":
        raise HTTPException(403, "Недостаточно прав")
    if session.exec(select(Category).where(Category.name == cat_in.name)).first():
        raise HTTPException(400, "ТАкая категория уже существует")
    db_cat = Category(**cat_in.model_dump())
    session.add(db_cat)
    session.commit()
    session.refresh(db_cat)
    return db_cat

#Обновление категории
@router.patch("/{category_id}", response_model=CategoryPublic)
def update_category(category_id: int, cat_in: CategoryUpdate, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    if token.get('rol') != "Администратор":
        raise HTTPException(403, "Недостаточно прав")
    db_cat = session.get(Category, category_id)
    if not db_cat:
        raise HTTPException(404, "Категория не найдена")
    update_data = cat_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_cat, key, value)
    session.add(db_cat)
    session.commit()
    session.refresh(db_cat)
    return db_cat

#Удаление категории
@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    if token.get('rol') != "Администратор":
        raise HTTPException(403, "Недостаточно прав")
    db_cat = session.get(Category, category_id)
    if not db_cat:
        raise HTTPException(404, "Категория не найдена")
    session.delete(db_cat)
    session.commit()
    return