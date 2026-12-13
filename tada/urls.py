from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(
        template_name="tada/login.html",
        authentication_form=LoginForm,
        redirect_authenticated_user=True,
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register_view, name="register"),
    path("", views.bill_list, name="bill_list"),
    path("bill/new/", views.bill_edit, name="bill_new"),
    path("bill/<int:pk>/edit/", views.bill_edit, name="bill_edit"),
    path("bill/<int:pk>/delete/", views.bill_delete, name="bill_delete"),
    path("bill/<int:pk>/report/", views.bill_report, name="bill_report"),
    path("bill/<int:pk>/pdf/", views.bill_pdf, name="bill_pdf"),
]
