#Импорты
from typing import Annotated
from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

#Настройка подключения к бд
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

#Пересоздание таблиц
def create_db_and_tables():
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

#Функция для получения сессии бд
def get_session():
    with Session(engine) as session:
        yield session

#Создание типа зависимости
SessionDep = Annotated[Session, Depends(get_session)]