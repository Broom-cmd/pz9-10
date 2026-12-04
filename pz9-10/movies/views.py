from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from django.contrib import messages
from .models import Movie, Session, Ticket
from .forms import MovieFilterForm, MovieForm


# --- ЧАСТЬ 2: GET Фильтрация и ListView ---
class MovieListView(ListView):
    model = Movie
    template_name = 'movies/movie_list.html'
    context_object_name = 'movies'
    paginate_by = 4

    def get_queryset(self):
        qs = super().get_queryset()
        self.form = MovieFilterForm(self.request.GET or None)

        if self.form.is_valid():
            q = self.form.cleaned_data.get('q')
            genre = self.form.cleaned_data.get('genre')
            rating_from = self.form.cleaned_data.get('rating_from')
            rating_to = self.form.cleaned_data.get('rating_to')

            # Объединяем поиск через Q (ИЛИ)
            if q:
                qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
            if genre:
                qs = qs.filter(genre__icontains=genre)
            if rating_from is not None:
                qs = qs.filter(rating__gte=rating_from)
            if rating_to is not None:
                qs = qs.filter(rating__lte=rating_to)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form

        # Сохраняем GET-параметры для пагинации (исключая page)
        get_copy = self.request.GET.copy()
        if 'page' in get_copy:
            del get_copy['page']
        context['querystring'] = get_copy.urlencode()
        return context


# --- ЧАСТЬ 3: POST Формы (CRUD) ---
class MovieCreateView(CreateView):
    model = Movie
    form_class = MovieForm
    template_name = 'movies/movie_form.html'
    success_url = reverse_lazy('movies:movie_list')

    def form_valid(self, form):
        messages.success(self.request, "Фильм успешно добавлен в базу!")
        return super().form_valid(form)


class MovieUpdateView(UpdateView):
    model = Movie
    form_class = MovieForm
    template_name = 'movies/movie_form.html'
    success_url = reverse_lazy('movies:movie_list')

    def form_valid(self, form):
        messages.success(self.request, "Фильм успешно обновлен!")
        return super().form_valid(form)


class MovieDeleteView(DeleteView):
    model = Movie
    template_name = 'movies/confirm_delete.html'
    success_url = reverse_lazy('movies:movie_list')

    def form_valid(self, form):
        messages.success(self.request, "Фильм успешно удален!")
        return super().form_valid(form)


# --- ОСТАЛЬНЫЕ VIEW (Без изменений) ---
class MovieDetailView(DetailView):
    model = Movie
    template_name = 'movies/movie_detail.html'
    context_object_name = 'movie'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sessions'] = self.object.sessions.select_related('hall').order_by('date', 'time')
        return context


def session_list(request):
    date_str = request.GET.get('date')
    sessions = Session.objects.select_related('movie', 'hall')
    if date_str:
        sessions = sessions.filter(date=date_str)
    else:
        sessions = sessions.filter(date__gte=timezone.now().date())
    return render(request, 'movies/session_list.html', {'sessions': sessions, 'date': date_str})


def ticket_create(request):
    if request.method == 'POST':
        session_id = request.POST.get('session')
        seat_row = request.POST.get('seat_row')
        seat = request.POST.get('seat')

        errors = {}
        try:
            session = Session.objects.get(pk=session_id)
        except Session.DoesNotExist:
            errors['session'] = 'Сеанс не найден'

        if not seat_row or not seat_row.isdigit() or int(seat_row) < 1:
            errors['seat_row'] = 'Укажите корректный ряд'
        if not seat or not seat.isdigit() or int(seat) < 1:
            errors['seat'] = 'Укажите корректное место'

        if not errors:
            with transaction.atomic():
                ticket, created = Ticket.objects.get_or_create(
                    session=session, seat_row=int(seat_row), seat=int(seat),
                    defaults={'status': 'продан'}
                )
                if not created:
                    if ticket.status == 'продан':
                        errors['general'] = 'Это место уже занято!'
                    else:
                        ticket.status = 'продан'
                        ticket.save()

            if not errors:
                messages.success(request, "Билет успешно куплен!")
                return redirect('movies:movie_detail', pk=session.movie.pk)

        sessions = Session.objects.select_related('movie', 'hall').filter(date__gte=timezone.now().date())
        return render(request, 'movies/ticket_form.html', {
            'sessions': sessions, 'errors': errors, 'values': request.POST
        })

    sessions = Session.objects.select_related('movie', 'hall').filter(date__gte=timezone.now().date())
    return render(request, 'movies/ticket_form.html', {'sessions': sessions})