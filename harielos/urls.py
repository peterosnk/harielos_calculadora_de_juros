from app_juros import views
from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LogoutView

#rota, view responsável, nome de referência (NÃO ESQUECER)
urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', views.login, name='login'),
    path('', views.juros_compostos, name='home'),
    path('registro/', views.registro, name='registro'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout')
]
