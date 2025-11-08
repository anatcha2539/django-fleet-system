from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.generic.base import RedirectView

urlpatterns = [
    path('', RedirectView.as_view(url='/dashboard/', permanent=True)),
    path('admin/', admin.site.urls),
    path('', include('fleet.urls')), 

    path('login/', 
         auth_views.LoginView.as_view(template_name='fleet/login.html'), 
         name='login'),
    
    path('logout/', 
         auth_views.LogoutView.as_view(next_page='fleet:dashboard'), 
         name='logout'),
]