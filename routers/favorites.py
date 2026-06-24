#Импорты
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select
from db import SessionDep
from models import *
from auth import AuthHandler

router = APIRouter(prefix="/api/favorites", tags=["Favorites"])
auth_handler = AuthHandler()

#Получение всех избранных объявлений текущего пользователя
@router.get("/me", response_model=list[AdvertPublic])
def get_my_favorites(session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    if not user_id:
        raise HTTPException(401, "Токен неверен")
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    return user.favorites
 
#Добавление избранного объявления
@router.post("/{advert_id}", status_code=201)
def add_favorite(advert_id: int, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    if not user_id:
        raise HTTPException(401, "Токен неверен")
    if not session.get(Advert, advert_id):
        raise HTTPException(404, "Объявление не найдено")
    if session.exec(select(Favorite).where(Favorite.user_id == user_id, Favorite.advert_id == advert_id)).first():
        raise HTTPException(400, "Уже в избранном")
    fav = Favorite(user_id=user_id, advert_id=advert_id)
    session.add(fav)
    session.commit()
    return {"msg": "added"}

#Удаление объявления из избранных
@router.delete("/{advert_id}", status_code=204)
def remove_favorite(advert_id: int, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    if not user_id:
        raise HTTPException(401, "Токен неверен")
    fav = session.exec(select(Favorite).where(Favorite.user_id == user_id, Favorite.advert_id == advert_id)).first()
    if not fav:
        raise HTTPException(404, "Избранное объявление не найдено")
    session.delete(fav)
    session.commit()
    return