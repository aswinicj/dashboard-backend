from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView
from core import views
from .views import dashboard_api, update_task

from .views import TaskListCreate

urlpatterns = [
    # redirect
    path('', RedirectView.as_view(url='/dashboard/')),
    

    # admin
    path('admin/', admin.site.urls),

    # auth
    path('login/', views.admin_login, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # html pages
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-task/', views.add_task, name='add_task'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('manage-tasks/', views.manage_tasks, name='manage_tasks'),

    # edit / delete
    path('edit-task/<int:task_id>/', views.edit_task, name='edit_task'),
    path('delete-task/<int:task_id>/', views.delete_task, name='delete_task'),

    # ✅ MAIN API (ONLY ONE - FIXED)
    path('api/tasks/', TaskListCreate.as_view(), name='task-list-create'),
    path('api/dashboard/', views.dashboard_api),
    

    # other APIs
    path("dashboard-api/", views.dashboard_api),
    path('api/login/', views.login_api),
    path('api/users/', views.users_api),
    path('api/dashboard/', views.dashboard_api),
    path('api/user-stats/', views.user_stats),
    path('update-task/<int:pk>/', update_task),

    path("api/login/", views.login_api),
    path("api/dashboard/", views.dashboard_api),
]