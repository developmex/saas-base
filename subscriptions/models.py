from django.db import models
from django.conf import settings
from django.utils import timezone

class Plan(models.Model):
    INTERVAL_CHOICES = [
        ('month', 'Mensual'),
        ('quarter', 'Trimestral'),
        ('semester', 'Semestral'),
        ('year', 'Anual'),
    ]
    
    name = models.CharField(max_length=100)
    stripe_price_id = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='mxn')
    interval = models.CharField(max_length=20, choices=INTERVAL_CHOICES)
    is_active = models.BooleanField(default=True)
    features = models.JSONField(default=list, help_text="List of features included in this plan")

    def __str__(self):
        return f"{self.name} ({self.get_interval_display()})"

class Subscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Activa'),
        ('canceled', 'Cancelada'),
        ('incomplete', 'Incompleta'),
        ('past_due', 'Vencida'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True)
    stripe_subscription_id = models.CharField(max_length=100, unique=True)
    stripe_customer_id = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='incomplete')
    current_period_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_active(self):
        return self.status == 'active' and (self.current_period_end is None or self.current_period_end > timezone.now())

    def __str__(self):
        return f"{self.user.username} - {self.plan.name if self.plan else 'Sin Plan'}"
