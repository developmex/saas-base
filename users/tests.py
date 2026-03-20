from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(username="testuser", password="password123")
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.role, User.Roles.USER)
        self.assertFalse(user.is_admin())

    def test_create_admin_role(self):
        admin = User.objects.create_user(username="adminuser", password="password123", role=User.Roles.ADMIN)
        self.assertTrue(admin.is_admin())
        self.assertEqual(admin.get_role_display(), "Administrador")

    def test_is_staff_member(self):
        staff = User.objects.create_user(username="staffuser", password="password123", role=User.Roles.STAFF)
        self.assertTrue(staff.is_staff_member())
        self.assertFalse(staff.is_admin())
