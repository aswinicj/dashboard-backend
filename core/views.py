from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json
from rest_framework.decorators import api_view
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import Task
from .serializers import TaskSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated




# =========================
# AUTH APIs
# =========================

@csrf_exempt
def login_api(request):
    if request.method == "POST":
        data = json.loads(request.body)

        user = authenticate(
            username=data.get("username"),
            password=data.get("password")
        )

        if user:
            return JsonResponse({
                "user_id": user.id,
                "username": user.username
            })

        return JsonResponse({"error": "Invalid login"}, status=400)


def logout_view(request):
    logout(request)
    return redirect("login")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        User.objects.create_user(username=username, password=password)
        return redirect("login")

    return render(request, "core/register.html")


# =========================
# HTML LOGIN
# =========================

def admin_login(request):
    error = None

    if request.method == "POST":
        user = authenticate(
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )

        if user:
            login(request, user)
            return redirect("dashboard")
        else:
            error = "Invalid credentials"

    return render(request, "core/login.html", {"error": error})


# =========================
# DASHBOARD HTML
# =========================

@login_required
def dashboard(request):
    user = request.user

    if user.is_staff:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(user=user)

    return render(request, "core/dashboard.html", {
        "tasks": tasks,
        "total_users": User.objects.count(),
        "total_tasks": Task.objects.count(),
        "completed_tasks": Task.objects.filter(status="completed").count(),
        "pending_tasks": Task.objects.filter(status="pending").count(),
    })


# =========================
# TASK MANAGEMENT (HTML)
# =========================

@login_required
def add_task(request):
    users = User.objects.filter(is_active=True)

    if request.method == "POST":
        Task.objects.create(
            title=request.POST.get("title"),
            description=request.POST.get("description"),
            user_id=request.POST.get("user_id"),
            status="pending"
        )
        return redirect("dashboard")

    return render(request, "core/add_task.html", {"users": users})


@login_required
def manage_users(request):
    users = User.objects.all()

    if request.method == "POST":
        User.objects.filter(id=request.POST.get("user_id")).delete()
        return redirect("manage_users")

    return render(request, "core/manage-users.html", {"users": users})


@login_required
def manage_tasks(request):
    tasks = Task.objects.all()
    return render(request, "core/manage-tasks.html", {"tasks": tasks})


@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.method == "POST":
        task.title = request.POST.get("title")
        task.description = request.POST.get("description")
        task.status = request.POST.get("status")
        task.save()
        return redirect("manage_tasks")

    return render(request, "core/edit-task.html", {"task": task})


@login_required
def delete_task(request, task_id):
    Task.objects.filter(id=task_id).delete()
    return redirect("manage_tasks")


# =========================
# API SECTION
# =========================

@login_required
def dashboard_api(request):
    user = request.user

    if user.is_staff:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(user=user)

    return JsonResponse({
        "username": user.username,
        "total": tasks.count(),
        "pending": tasks.filter(status="pending").count(),
        "completed": tasks.filter(status="completed").count(),
        "tasks": list(tasks.values(
            "id",
            "title",
            "description",
            "status",
            "user__username"
        ))
    })


def tasks_api(request):
    tasks = Task.objects.all().values(
        "id",
        "title",
        "description",
        "status",
        "user__username"
    )
    return JsonResponse(list(tasks), safe=False)


def users_api(request):
    users = User.objects.all().values("id", "username")
    return JsonResponse(list(users), safe=False)


def user_stats(request):
    data = []

    for u in User.objects.all():
        tasks = Task.objects.filter(user=u)

        data.append({
            "username": u.username,
            "total": tasks.count(),
            "completed": tasks.filter(status="completed").count(),
            "pending": tasks.filter(status="pending").count(),
        })

    return JsonResponse(data, safe=False)


# =========================
# ADD TASK API
# =========================

@csrf_exempt
def add_task_api(request):
    if request.method == "POST":
        data = json.loads(request.body)

        Task.objects.create(
            title=data.get("title"),
            description=data.get("description"),
            user_id=data.get("user_id"),
            status="pending"
        )

        return JsonResponse({"message": "Task created successfully"})

    return JsonResponse({"error": "Invalid method"}, status=400)


# =========================
# SIMPLE TASK API
# =========================

@csrf_exempt
def tasks(request):
    if request.method == "POST":
        data = json.loads(request.body)

        task = Task.objects.create(
            title=data["title"],
            description=data["description"],
            status="pending"
        )

        return JsonResponse({
            "id": task.id,
            "title": task.title,
            "description": task.description
        })


# =========================
# DRF API
# =========================

class TaskListCreate(generics.ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Login required")

        serializer.save(
            user=user,
            manager=user
        )




@api_view(['GET'])
def dashboard_api(request):
    tasks = Task.objects.all()
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_api(request):
    user = request.user

    tasks = Task.objects.filter(user=user)

    serializer = TaskSerializer(tasks, many=True)

    return Response(serializer.data)

# GET TASKS (USER ONLY)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_api(request):
    tasks = Task.objects.filter(user=request.user)
    serializer = TaskSerializer(tasks, many=True)
    return Response({"tasks": serializer.data})


# UPDATE STATUS
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
        task.status = request.data.get("status")
        task.save()
        return Response({"message": "Updated", "status": task.status})
    except:
        return Response({"error": "Task not found"})