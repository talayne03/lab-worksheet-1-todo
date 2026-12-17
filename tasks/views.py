from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from .forms import TodoForm
from .models import Todo


@require_safe
def task_list(request):
    """Show every task, in the order set by Todo.Meta.ordering."""
    return render(request, "tasks/task_list.html", {"tasks": Todo.objects.all()})


@require_safe
def task_detail(request, pk):
    """Show one task, or a 404 page if it does not exist."""
    task = get_object_or_404(Todo, pk=pk)
    return render(request, "tasks/task_detail.html", {"task": task})


@require_http_methods(["GET", "POST"])
def task_create(request):
    """GET shows an empty form. POST validates it and saves a new task."""
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            task = form.save()
            messages.success(request, f'Task "{task.title}" was added.')
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm()
    # An invalid form reaches this line still holding its values and errors.
    return render(request, "tasks/task_form.html", {"form": form})


@require_http_methods(["GET", "POST"])
def task_update(request, pk):
    """GET shows the form with current values. POST saves to the same record."""
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        # instance=task makes save() update this row instead of adding one.
        form = TodoForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, f'Task "{task.title}" was updated.')
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm(instance=task)
    return render(request, "tasks/task_form.html", {"form": form, "task_pk": pk})


@require_http_methods(["GET", "POST"])
def task_delete(request, pk):
    """GET only asks for confirmation. POST deletes the task."""
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        title = task.title
        task.delete()
        messages.success(request, f'Task "{title}" was deleted.')
        return redirect("tasks:list")
    return render(request, "tasks/task_confirm_delete.html", {"task": task})
