from django import template
from django.db.models import Count, Avg
from movies.models import Movie

register = template.Library()

# 1. Simple Tag (возвращает число)
@register.simple_tag
def total_movies():
    return Movie.objects.count()

@register.simple_tag
def average_rating():
    result = Movie.objects.aggregate(avg=Avg('rating'))
    return round(result['avg'], 1) if result['avg'] else 0

# 2. Inclusion Tag (рендерит отдельный шаблон)
@register.inclusion_tag('movies/tags/popular_movies.html')
def show_popular_movies(count=3):
    # Популярные = те, у которых больше всего сеансов
    movies = Movie.objects.annotate(sessions_count=Count('sessions')).order_by('-sessions_count')[:count]
    return {'movies': movies}

# 3. Custom Filter (преобразует значение)
@register.filter
def currency(value):
    """Форматирует цену: 350.00 -> 350.00 ₽"""
    try:
        return f"{float(value):.2f} ₽"
    except (ValueError, TypeError):
        return value

@register.filter
def duration_label(value):
    """Текстовое описание длительности"""
    try:
        v = int(value)
        if v < 90:
            return "Короткометражка"
        elif v < 150:
            return "Стандарт"
        else:
            return "Эпичный фильм"
    except (ValueError, TypeError):
        return ""