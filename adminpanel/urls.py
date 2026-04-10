from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # 🧑‍💻 Admin Panel
    path('admin/', admin.site.urls),

    # 📦 App URLs
    path('', include('core.urls')),

    # 🔐 JWT Auth APIs
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]