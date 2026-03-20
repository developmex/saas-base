import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.contrib import messages
from .models import Plan, Subscription
from django.urls import reverse

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def pricing_page(request):
    plans = Plan.objects.filter(is_active=True).order_by('price')
    return render(request, 'subscriptions/pricing.html', {'plans': plans})

@login_required
def create_checkout_session(request, plan_id):
    plan = Plan.objects.get(id=plan_id)
    
    try:
        checkout_session = stripe.checkout.Session.create(
            customer_email=request.user.email,
            payment_method_types=['card'],
            line_items=[
                {
                    'price': plan.stripe_price_id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=request.build_absolute_uri(reverse('dashboard')) + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri(reverse('pricing')),
            metadata={
                'user_id': request.user.id,
                'plan_id': plan.id
            }
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError as e:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)

    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        handle_checkout_session(session)
    elif event['type'] == 'invoice.paid':
        invoice = event['data']['object']
        handle_invoice_paid(invoice)
    elif event['type'] == 'customer.subscription.deleted':
        stripe_sub = event['data']['object']
        handle_subscription_deleted(stripe_sub)

    return HttpResponse(status=200)

def handle_checkout_session(session):
    user_id = session['metadata']['user_id']
    plan_id = session['metadata']['plan_id']
    stripe_subscription_id = session['subscription']
    stripe_customer_id = session['customer']
    
    from users.models import User
    user = User.objects.get(id=user_id)
    plan = Plan.objects.get(id=plan_id)
    
    # Obtener detalles de la suscripción de Stripe para el periodo final
    stripe_sub = stripe.Subscription.retrieve(stripe_subscription_id)
    
    Subscription.objects.update_or_create(
        user=user,
        defaults={
            'plan': plan,
            'stripe_subscription_id': stripe_subscription_id,
            'stripe_customer_id': stripe_customer_id,
            'status': 'active',
            'current_period_end': timezone.datetime.fromtimestamp(stripe_sub.current_period_end, tz=timezone.get_current_timezone())
        }
    )

def handle_invoice_paid(invoice):
    stripe_subscription_id = invoice.get('subscription')
    if stripe_subscription_id:
        try:
            sub = Subscription.objects.get(stripe_subscription_id=stripe_subscription_id)
            stripe_sub = stripe.Subscription.retrieve(stripe_subscription_id)
            sub.status = 'active'
            sub.current_period_end = timezone.datetime.fromtimestamp(stripe_sub.current_period_end, tz=timezone.get_current_timezone())
            sub.save()
        except Subscription.DoesNotExist:
            pass

def handle_subscription_deleted(stripe_sub):
    try:
        sub = Subscription.objects.get(stripe_subscription_id=stripe_sub.id)
        sub.status = 'canceled'
        sub.save()
    except Subscription.DoesNotExist:
        pass

@login_required
def create_portal_session(request):
    try:
        subscription = request.user.subscription
        portal_session = stripe.billing_portal.Session.create(
            customer=subscription.stripe_customer_id,
            return_url=request.build_absolute_uri(reverse('dashboard')),
        )
        return redirect(portal_session.url, code=303)
    except Exception as e:
        messages.error(request, f"No se pudo acceder al portal de facturación: {str(e)}")
        return redirect('dashboard')
