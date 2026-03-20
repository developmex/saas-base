from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = "ADMIN", "Administrador"
        STAFF = "STAFF", "Staff"
        USER = "USER", "Usuario"

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.USER
    )

    def is_admin(self):
        return self.role == self.Roles.ADMIN

    def is_staff_member(self):
        return self.role == self.Roles.STAFF or self.is_superuser

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
