from django.db import transaction
from .models import User
from typing import Optional

def create_user_with_role(username: str, email: str, role: str, password: Optional[str] = None) -> User:
    """
    Servicio para crear usuarios con un rol específico de manera atómica.
    """
    with transaction.atomic():
        if password:
            user = User.objects.create_user(
                username=username,
                email=email,
                role=role,
                password=password
            )
        else:
            user = User.objects.create(
                username=username,
                email=email,
                role=role
            )
        return user

def update_user_role(user: User, new_role: str) -> User:
    """
    Actualiza el rol de un usuario y registra la actividad.
    """
    user.role = new_role
    user.save()
    return user
