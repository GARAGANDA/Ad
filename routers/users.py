#Импорты
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select
from db import SessionDep
from models import *
from auth import AuthHandler

router = APIRouter(prefix="/api/users", tags=["Users"])
auth_handler = AuthHandler()

#Получение текущего пользователя
@router.get("/me", response_model=UserPublic)
def get_me(session: SessionDep, token=Depends(auth_handler.auth_wrapper)):
    user_id = token.get('sub')
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    return user

#Регистрация
@router.post("/register", response_model=UserPublic)
def register(session: SessionDep, new_user: UserCreate):
    if session.exec(select(User).where(User.name == new_user.name)).first():
        raise HTTPException(400, "Пользователь с таким именем уже существует")
    hashed = auth_handler.get_password_hash(new_user.password)
    user = User(name=new_user.name, password=hashed, role=new_user.role.value if new_user.role else "user")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

#Логин
@router.post("/login")
def login(user_input: Login, session: SessionDep):
    user = session.exec(select(User).where(User.name == user_input.login)).first()
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    if not auth_handler.verify_password(user_input.password, user.password):
        raise HTTPException(401, "Ошибка аутентификации")
    token = auth_handler.encode_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer"}

#Обновление данных о пользователе
@router.patch("/{user_id}", response_model=UserPublic)
def update_user(session: SessionDep, user_id: int, update_data: UserUpdate, token=Depends(auth_handler.auth_wrapper)):
    current_user_id = token.get('sub')
    role = token.get('rol')
    if current_user_id != user_id and role != "Администратор":
        raise HTTPException(403, "Недостаточно прав")
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    if update_data.name:
        if session.exec(select(User).where(User.name == update_data.name)).first():
            raise HTTPException(400, "Имя уже используется")
        user.name = update_data.name
    if update_data.password:
        user.password = auth_handler.get_password_hash(update_data.password)
    if update_data.role and role == "Администратор":
        user.role = update_data.role.value
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

#Удаление пользователя
@router.delete("/{user_id}")
def delete_user(session: SessionDep, user_id: int, token=Depends(auth_handler.auth_wrapper)):
    current_user_id = token.get('sub')
    role = token.get('rol')
    if current_user_id != user_id and role != "Администратор":
        raise HTTPException(403, "Недостаточно прав")
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    session.delete(user)
    session.commit()
    return {"msg": "Успех"}