#Импорты
from enum import Enum
from pydantic import BaseModel, Field as PydanticField
from sqlmodel import Field as SqlField, SQLModel, Relationship
from datetime import datetime, timezone
from typing import List

#=========================Модели базы данных=========================#
class Favorite(SQLModel, table=True):
    user_id: int = SqlField(foreign_key="user.id", primary_key=True)
    advert_id: int = SqlField(foreign_key="advert.id", primary_key=True)

class User(SQLModel, table=True):
    id: int | None = SqlField(default=None, primary_key=True)
    name: str = SqlField(unique=True)
    password: str
    role: str

    adverts: List["Advert"] = Relationship(back_populates="author")
    responses: List["Response"] = Relationship(back_populates="user")
    favorites: List["Advert"] = Relationship(
        back_populates="favorited_users",
        link_model=Favorite
    )

class Category(SQLModel, table=True):
    id: int | None = SqlField(default=None, primary_key=True)
    name: str = SqlField(index=True, unique=True)

    adverts: List["Advert"] = Relationship(back_populates="category_ad")   

class Advert(SQLModel, table=True):
    id: int | None = SqlField(default=None, primary_key=True)
    author_id: int = SqlField(foreign_key="user.id")
    title: str = SqlField(index=True)
    description: str
    category_id: int = SqlField(foreign_key="category.id")
    price: float
    date: datetime = SqlField(default_factory=lambda: datetime.now(timezone.utc))

    author: User = Relationship(back_populates="adverts")
    category_ad: Category = Relationship(back_populates="adverts")
    responses: List["Response"] = Relationship(back_populates="advert")
    favorited_users: List["User"] = Relationship(
        back_populates="favorites",
        link_model=Favorite
    )    

class Response(SQLModel, table=True):
    id: int | None = SqlField(default=None, primary_key=True)
    advert_id: int = SqlField(foreign_key="advert.id")
    user_id: int = SqlField(foreign_key="user.id")
    message: str

    advert: Advert = Relationship(back_populates="responses")
    user: User = Relationship(back_populates="responses")    
  
#=========================Роли для пользователей=========================#
class UserRole(str, Enum):
    user = "Пользователь"
    moderator = "Модератор"
    admin = "Администратор"

#=========================Схемы для пользователей=========================#
class Login(BaseModel):
    login: str = PydanticField(example="admin")
    password: str = PydanticField(example="admin")

class UserCreate(BaseModel):
    name: str = PydanticField(min_length=3, max_length=30, example="username")
    password: str = PydanticField(min_length=6, example="userpass")
    role: UserRole | None = PydanticField(default=UserRole.user)

class UserUpdate(BaseModel):
    name: str | None = PydanticField(default=None, min_length=3, max_length=30)
    password: str | None = PydanticField(default=None, min_length=6)
    role: UserRole | None = None

class UserPublic(BaseModel):
    id: int
    name: str
    role: str
    class Config:
        from_attributes = True

#=========================Схемы для объявлений=========================#        
class AdvertBase(BaseModel):
    title: str = PydanticField(min_length=1, max_length=100, example="Продам Toyota")
    description: str = PydanticField(min_length=1, example="Отличное состояние")
    category_id: int
    price: float = PydanticField(ge=0, example=1500000.0)

class AdvertCreate(AdvertBase):
    pass

class AdvertUpdate(BaseModel):
    title: str | None = PydanticField(default=None, min_length=1, max_length=100)
    description: str | None = PydanticField(default=None, min_length=1)
    category_id: int | None = None
    price: float | None = PydanticField(default=None, ge=0)

class AdvertPublic(AdvertBase):
    id: int
    author_id: int
    date: datetime
    class Config:
        from_attributes = True

#=========================Схемы для категорий=========================#
class CategoryPublic(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class CategoryCreate(BaseModel):
    name: str = PydanticField(min_length=1, max_length=50, example="cars")

class CategoryUpdate(BaseModel):
    name: str | None = PydanticField(default=None, min_length=1, max_length=50)

#=========================Схемы для отклика=========================#
class ResponsePublic(BaseModel):
    id: int
    advert_id: int
    user_id: int
    message: str

    class Config:
        from_attributes = True

class ResponseUpdate(BaseModel):
    message: str | None = PydanticField(default=None, min_length=1)

class ResponseCreate(BaseModel):
    advert_id: int
    message: str = PydanticField(min_length=1, example="Здравствуйте, могу посмотреть")