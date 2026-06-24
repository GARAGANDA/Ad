#Импорты
from db import engine
from sqlmodel import Session
from models import User, Category, Advert, Response, Favorite, UserRole
from auth import AuthHandler


def seed_db():

    #экземпляр для хеширования паролей
    auth_handler = AuthHandler()

    with Session(engine) as s:
#=========================Создание юзеров с разными ролями=========================#
        user_admin = User(
            name="admin",
            password=auth_handler.get_password_hash("admin"),
            role=UserRole.admin.value
        )
        user_moderator = User(
            name="moderator",
            password=auth_handler.get_password_hash("moderator"),
            role=UserRole.moderator.value
        )
        user_user = User(
            name="user1",
            password=auth_handler.get_password_hash("user1"),
            role=UserRole.user.value
        )

        s.add(user_admin)
        s.add(user_moderator)
        s.add(user_user)
        s.commit()
#=========================Создание категорий=========================#
        category_cars = Category(name="cars")
        category_electronics = Category(name="electronics")
        category_real_estate = Category(name="real estate")
        category_jobs = Category(name="work")

        s.add(category_cars)
        s.add(category_electronics)
        s.add(category_real_estate)
        s.add(category_jobs)
        s.commit()
#=========================Создание объявлений=========================#
        advert1 = Advert(
            author_id=user_user.id,
            title="Продам Toyota Camry",
            description="2020 год, пробег 30 000 км, отличное состояние",
            category_id=category_cars.id,
            price=500000.0
        )
        advert2 = Advert(
            author_id=user_user.id,
            title="iPhone 15 Pro Max",
            description="Новый, в коробке, гарантия 1 год",
            category_id=category_electronics.id,
            price=120000.0
        )
        advert3 = Advert(
            author_id=user_user.id,
            title="Сдам квартиру",
            description="2-комнатная, центр города, ремонт",
            category_id=category_real_estate.id,
            price=35000.0
        )

        s.add(advert1)
        s.add(advert2)
        s.add(advert3)
        s.commit()
#=========================Создание отклика=========================#
        response1 = Response(
            advert_id=advert1.id,
            user_id=user_admin.id,
            message="Здравствуйте, могу посмотреть завтра в 18:00"
        )
        s.add(response1)
        s.commit()
#=========================Создание избранного=========================#
        favorite = Favorite(
            user_id=user_admin.id,
            advert_id=advert2.id
        )
        s.add(favorite)
        s.commit()
#=========================Уведомление об успехе=========================#
        print("Seed завершён!")       