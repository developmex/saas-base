from django.urls import path
from . import views

urlpatterns = [
    path('pricing/', views.pricing_page, name='pricing'),
    path('checkout/<int:plan_id>/', views.create_checkout_session, name='create_checkout_session'),
    path('portal/', views.create_portal_session, name='stripe_portal'),
    path('webhook/stripe/', views.stripe_webhook, name='stripe_webhook'),
]
