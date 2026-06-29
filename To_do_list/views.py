from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from .models import Task, ToDoUser

def login_view(request):
    if request.user.is_authenticated:
        return redirect("my_page")

    if request.method == "POST":
        action = request.POST.get("action", "login")
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            return render(request, "Login.html", {"error": "Username and password are required."})

        if action == "signup":
            if ToDoUser.objects.filter(username=username).exists():
                return render(request, "Login.html", {"error": "Username already exists."})

            user = ToDoUser.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect("my_page")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("my_page")
        else:
            return render(request, "Login.html", {"error": "Invalid username or password."})

    return render(request, "Login.html")

@login_required(login_url="/login/")
def my_page_view(request):
    user = request.user
    todo_tasks = user.tasks.filter(status=Task.Status.PENDING)
    inprogress_tasks = user.tasks.filter(status=Task.Status.IN_PROGRESS)
    done_tasks = user.tasks.filter(status=Task.Status.DONE)

    context = {
        "user": user,
        "todo_tasks": todo_tasks,
        "inprogress_tasks": inprogress_tasks,
        "done_tasks": done_tasks,
    }
    return render(request, "my.html", context)

@login_required(login_url="/login/")
def add_task_view(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        status = request.POST.get("status", Task.Status.PENDING)
        
        try:
            weight = int(request.POST.get("weight", 1))
        except (TypeError, ValueError):
            weight = 1

        task = Task.objects.create(
            title=title,
            description=description,
            status=status,
            weight=weight,
        )
        request.user.add_task(task)
        
    return redirect("my_page")


@login_required(login_url="/login/")
def update_task_status_view(request, task_id, new_status):
    task = get_object_or_404(Task, id=task_id)

    if task not in request.user.tasks.all():
        return redirect("my_page")

    if new_status == Task.Status.PENDING:
        task.status = Task.Status.PENDING
    elif new_status == Task.Status.IN_PROGRESS:
        task.start()
    elif new_status == Task.Status.DONE:
        task.mark_as_done()

    task.save()
    return redirect("my_page")

@login_required(login_url="/login/")
def delete_task_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if task in request.user.tasks.all():
        request.user.remove_task(task)
        task.remove()

    return redirect("my_page")

def root_redirect_view(request):
    if request.user.is_authenticated:
        return redirect("my_page")
    return redirect("login")