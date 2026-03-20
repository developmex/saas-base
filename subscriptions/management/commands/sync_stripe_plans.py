import stripe
from django.core.management.base import BaseCommand
from django.conf import settings
from subscriptions.models import Plan

stripe.api_key = settings.STRIPE_SECRET_KEY

class Command(BaseCommand):
    help = 'Crea los productos y precios en Stripe y los sincroniza con la base de datos local'

    def handle(self, *args, **kwargs):
        plans_data = [
            {'name': 'Plan Mensual', 'price': 199, 'interval': 'month', 'features': ['Acceso Total', 'Soporte 24/7']},
            {'name': 'Plan Trimestral', 'price': 499, 'interval': 'month', 'interval_count': 3, 'features': ['Ahorro 15%', 'Acceso Total']},
            {'name': 'Plan 6 Meses', 'price': 899, 'interval': 'month', 'interval_count': 6, 'features': ['Ahorro 25%', 'Acceso Premium']},
            {'name': 'Plan Anual', 'price': 1599, 'interval': 'year', 'features': ['Ahorro 33%', 'Soporte Prioritario']},
        ]

        for data in plans_data:
            self.stdout.write(f"Sincronizando {data['name']}...")
            
            # Create Stripe Product
            product = stripe.Product.create(
                name=data['name'],
                description=f"Suscripción {data['name']}"
            )
            
            # Create Stripe Price
            price_params = {
                'unit_amount': int(data['price'] * 100),
                'currency': 'mxn',
                'recurring': {'interval': data['interval']},
                'product': product.id,
            }
            if 'interval_count' in data:
                price_params['recurring']['interval_count'] = data['interval_count']
            
            stripe_price = stripe.Price.create(**price_params)
            
            # Save to DB
            Plan.objects.update_or_create(
                stripe_price_id=stripe_price.id,
                defaults={
                    'name': data['name'],
                    'price': data['price'],
                    'interval': data['interval'] if 'interval_count' not in data else 'quarter' if data['interval_count'] == 3 else 'semester' if data['interval_count'] == 6 else 'month',
                    'features': data['features']
                }
            )
            self.stdout.write(self.style.SUCCESS(f"Éxito: {data['name']} (ID: {stripe_price.id})"))
