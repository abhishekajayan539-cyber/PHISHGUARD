from django.shortcuts import render
from .models import Article

def awareness_home(request):
    category = request.GET.get('category', '').strip()
    articles = Article.objects.order_by('-created_at')
    if category:
        articles = articles.filter(category__iexact=category)
    categories = Article.objects.values_list('category', flat=True).distinct()
    return render(request, 'awareness/awareness.html', {
        'articles': articles,
        'categories': categories,
        'selected_category': category,
    })
