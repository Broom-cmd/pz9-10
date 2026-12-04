from django import forms
from django.core.exceptions import ValidationError
from .models import Movie

# Форма для фильтрации (GET)
class MovieFilterForm(forms.Form):
    q = forms.CharField(
        label='Поиск', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название или описание...'})
    )
    genre = forms.CharField(
        label='Жанр', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например, Фантастика'})
    )
    rating_from = forms.DecimalField(
        label='Рейтинг от', required=False, min_value=0, max_value=10,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    rating_to = forms.DecimalField(
        label='Рейтинг до', required=False, min_value=0, max_value=10,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

# Форма для создания/редактирования (POST)
class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ['title', 'genre', 'duration', 'rating', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'genre': forms.TextInput(attrs={'class': 'form-control'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'title': 'Название фильма',
            'genre': 'Жанр',
            'duration': 'Длительность (мин)',
            'rating': 'Рейтинг (0-10)',
        }

    # Кастомная валидация конкретного поля
    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is not None and rating > 10:
            raise ValidationError("Рейтинг не может быть больше 10.")
        return rating