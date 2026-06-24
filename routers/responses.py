#Импорты
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select
from db import SessionDep
from models import *
from auth import AuthHandler

router = APIRouter(prefix="/api/responses", tags=["Responses"])
auth_handler = AuthHandler()

#Получение всех откликов на объявление
@router.get("/advert/{advert_id}", response_model=list[ResponsePublic])
def get_responses_for_advert(advert_id: int, session: SessionDep):
    if not session.get(Advert, advert_id):
        raise HTTPException(404, "Объявление не найдено")
    return session.exec(select(Response).where(Response.advert_id == advert_id)).all()

#Создание отклика на объявление
@router.post("/", response_model=ResponsePublic, status_code=201)
def create_response(resp_in: ResponseCreate, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    if not user_id:
        raise HTTPException(401, "Токен неверен")
    if not session.get(Advert, resp_in.advert_id):
        raise HTTPException(404, "Объявление не найдено")
    db_resp = Response(**resp_in.model_dump(), user_id=user_id)
    session.add(db_resp)
    session.commit()
    session.refresh(db_resp)
    return db_resp

#Удаление отклика
@router.delete("/{response_id}", status_code=204)
def delete_response(response_id: int, session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    role = token.get('rol')
    db_resp = session.get(Response, response_id)
    if not db_resp:
        raise HTTPException(404, "Отклик не найден")
    if db_resp.user_id != user_id and role not in ["Модератор", "Администратор"]:
        raise HTTPException(403, "Недостаточно прав")
    session.delete(db_resp)
    session.commit()
    return