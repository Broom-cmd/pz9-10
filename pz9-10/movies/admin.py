from django.contrib import admin
from .models import Movie, Hall, Session, Ticket


# Кастомное действие (Action)
@admin.action(description="Установить рейтинг 5.0")
def set_rating_five(modeladmin, request, queryset):
    queryset.update(rating=5.0)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'duration', 'rating')
    list_filter = ('genre', 'rating')
    search_fields = ('title', 'description')
    ordering = ('title',)
    actions = [set_rating_five]

    # Группировка полей
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'genre', 'duration')
        }),
        ('Дополнительно', {
            'fields': ('rating', 'description'),
            'classes': ('collapse',),  # Сворачиваемый блок
        }),
    )


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ('number', 'hall_type', 'seats_count')
    list_filter = ('hall_type',)
    search_fields = ('number', 'hall_type')  # Обязательно для autocomplete


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('movie', 'hall', 'date', 'time', 'price')
    list_filter = ('date', 'hall')
    search_fields = ('movie__title',)
    # Автодополнение для FK
    autocomplete_fields = ('movie', 'hall')
    # Оптимизация запросов
    list_select_related = ('movie', 'hall')


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('session', 'seat_row', 'seat', 'status')
    list_filter = ('status', 'session__date')
    search_fields = ('session__movie__title',)
    list_select_related = ('session',)