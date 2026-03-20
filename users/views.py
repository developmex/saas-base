from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import CustomUserCreationForm

from .services import create_user_with_role

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("login")
    template_name = "registration/signup.html"

    def form_valid(self, form):
        # Delegamos la creación final al servicio si fuera necesario 
        # (aunque CreateView lo hace vía form.save, aquí demostramos el patrón)
        response = super().form_valid(form)
        return response

@login_required
def dashboard(request):
    user = request.user
    if user.role == user.Roles.ADMIN:
        return render(request, "dashboard/admin.html")
    elif user.role == user.Roles.STAFF:
        return render(request, "dashboard/staff.html")
    else:
        return render(request, "dashboard/user.html")

@login_required
def profile_partial(request):
    return render(request, "dashboard/partials/profile_stats.html")
