#Иморты
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import select
from db import SessionDep
from models import *
from auth import AuthHandler


router = APIRouter(prefix="/api/ads", tags=["Adverts"])
auth_handler = AuthHandler()

#Список всех объявлений
@router.get("/", response_model=list[AdvertPublic])
def get_adverts(
    session: SessionDep,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    category: str | None = None,
    max_price: float | None = Query(None, ge=0)
):
    query = select(Advert)
    if category:
        query = query.join(Category).where(Category.name == category)
    if max_price is not None:
        query = query.where(Advert.price <= max_price)
    offset = (page - 1) * limit
    ads = session.exec(query.offset(offset).limit(limit)).all()
    return ads

#Получение одного объявления
@router.get("/{advert_id}", response_model=AdvertPublic)
def get_ad(advert_id: int, session: SessionDep):
    ad = session.get(Advert, advert_id)
    if not ad:
        raise HTTPException(404, "Объявление не найдено")
    return ad

#Создание объявления
@router.post("/", response_model=AdvertPublic, status_code=status.HTTP_201_CREATED)
def create_ad(ad_in: AdvertCreate, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    if not user_id:
        raise HTTPException(401, "Токен неверен")
    db_ad = Advert(**ad_in.model_dump(), author_id=user_id)
    session.add(db_ad)
    session.commit()
    session.refresh(db_ad)
    return db_ad

#Обновление объявления
@router.put("/{advert_id}", response_model=AdvertPublic)
def update_ad(advert_id: int, ad_in: AdvertUpdate, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    db_ad = session.get(Advert, advert_id)
    if not db_ad:
        raise HTTPException(404, "Объявление не найдено")
    user_id = token.get('sub')
    role = token.get('rol')
    if db_ad.author_id != user_id and role not in ["Модератор", "Администратор"]:
        raise HTTPException(403, "Недостаточно прав")
    update_data = ad_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_ad, key, value)
    session.add(db_ad)
    session.commit()
    session.refresh(db_ad)
    return db_ad

#Удаление объявления
@router.delete("/{advert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ad(advert_id: int, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    role = token.get('rol')
    if role not in ["Модератор", "Администратор"]:
        raise HTTPException(403, "Недостаточно прав")
    db_ad = session.get(Advert, advert_id)
    if not db_ad:
        raise HTTPException(404, "Объявление не найдено")
    session.delete(db_ad)
    session.commit()
    return