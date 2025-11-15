from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from tasks.views import home_redirect, custom_logout  # Добавляем custom_logout

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),

    # Home page redirect
    path('', home_redirect, name='home'),

    # Tasks app URLs
    path('tasks/', include('tasks.urls')),

    # Authentication URLs
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='tasks/login.html',
        redirect_authenticated_user=True
    ), name='login'),

    # Custom logout
    path('accounts/logout/', custom_logout, name='logout'),

    # Registration is in tasks.urls
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)