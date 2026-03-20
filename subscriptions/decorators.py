from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse
from functools import wraps

def subscription_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'subscription') or not request.user.subscription.is_active():
            messages.warning(request, "Esta funcionalidad requiere una suscripción activa.")
            return redirect('pricing')
        return view_func(request, *args, **kwargs)
    return _wrapped_view
