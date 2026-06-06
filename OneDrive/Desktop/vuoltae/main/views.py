from django.http import HttpResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .content_generator import refresh_all_content

@csrf_exempt
def trigger_refresh(request):
    if request.GET.get('secret') != settings.CRON_SECRET:
        return HttpResponseForbidden('Invalid secret')
    refresh_all_content()
    return HttpResponse('OK')
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import TodoItem, NewsItem, WeirdKnowledge, MotivationalQuote
from django.http import HttpResponse
from django.template.loader import render_to_string

def index(request):
    todos = TodoItem.objects.order_by('-created_at')
    news = NewsItem.objects.order_by('id')
    knowledge = WeirdKnowledge.objects.first()   # single fact set
    quotes = MotivationalQuote.objects.order_by('id')
    return render(request, 'index.html', {
        'todos': todos,
        'news': news,
        'knowledge': knowledge,
        'quotes': quotes,
    })

# HTMX endpoints for TODO
@require_POST
def add_todo(request):
    text = request.POST.get('text', '').strip()
    if text:
        TodoItem.objects.create(text=text)
    todos = TodoItem.objects.order_by('-created_at')
    html = render_to_string('partials/todo_list.html', {'todos': todos})
    return HttpResponse(html)

@require_POST
def toggle_todo(request, pk):
    item = get_object_or_404(TodoItem, pk=pk)
    item.completed = not item.completed
    item.save()
    todos = TodoItem.objects.order_by('-created_at')
    html = render_to_string('partials/todo_list.html', {'todos': todos})
    return HttpResponse(html)

@require_POST
def delete_todo(request, pk):
    item = get_object_or_404(TodoItem, pk=pk)
    item.delete()
    todos = TodoItem.objects.order_by('-created_at')
    html = render_to_string('partials/todo_list.html', {'todos': todos})
    return HttpResponse(html)

# Trigger refresh (already defined above)