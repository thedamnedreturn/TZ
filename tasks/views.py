from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from .models import Task
from .forms import TaskForm


def home_redirect(request):
    """Redirect to task list"""
    return redirect('task_list')


def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Auto login after registration
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('task_list')
    else:
        form = UserCreationForm()
    return render(request, 'tasks/register.html', {'form': form})


def custom_logout(request):
    """Custom logout function"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы!')
    return redirect('login')


@login_required
def task_list(request):
    """Display user's tasks with search and filtering"""
    query = request.GET.get('q', '')
    filter_type = request.GET.get('filter', 'all')

    # Base queryset - only current user's tasks
    tasks = Task.objects.filter(user=request.user)

    # Search functionality
    if query:
        tasks = tasks.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    # Apply filters
    if filter_type == 'active':
        tasks = tasks.filter(completed=False)
    elif filter_type == 'completed':
        tasks = tasks.filter(completed=True)
    elif filter_type == 'high':
        tasks = tasks.filter(priority='high')
    elif filter_type == 'medium':
        tasks = tasks.filter(priority='medium')
    elif filter_type == 'low':
        tasks = tasks.filter(priority='low')

    # Statistics
    total_tasks = Task.objects.filter(user=request.user).count()
    completed_tasks = Task.objects.filter(user=request.user, completed=True).count()
    active_tasks = total_tasks - completed_tasks
    today = timezone.now().date()

    context = {
        'tasks': tasks,
        'query': query,
        'filter_type': filter_type,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'active_tasks': active_tasks,
        'today': today,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    """Create new task"""
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Задача успешно создана!')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Создать задачу'})


@login_required
def task_detail(request, pk):
    """View task details"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required
def task_update(request, pk):
    """Update existing task"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Задача успешно обновлена!')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Редактировать задачу'})


@login_required
def task_delete(request, pk):
    """Delete task"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Задача успешно удалена!')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
def task_toggle_complete(request, pk):
    """Toggle task completion status"""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    status = "выполнена" if task.completed else "активна"
    messages.success(request, f'Задача отмечена как {status}!')
    return redirect('task_list')


# API views for future mobile app
@login_required
def task_list_api(request):
    """API endpoint for tasks (JSON)"""
    tasks = Task.objects.filter(user=request.user).values('id', 'title', 'completed', 'priority')
    return JsonResponse(list(tasks), safe=False)


@login_required
def task_create_api(request):
    """API endpoint to create task"""
    if request.method == 'POST':
        title = request.POST.get('title')
        if title:
            task = Task.objects.create(title=title, user=request.user)
            return JsonResponse({'status': 'success', 'task_id': task.id})
    return JsonResponse({'status': 'error'}, status=400)