from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Ad, Review


# --- Registration Form ---
class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']


# --- Ad Form ---
class AdForm(forms.ModelForm):
    class Meta:
        model = Ad
        # These are the fields the user will see when creating/editing an ad
        fields = ['title', 'description', 'image', 'price', 'location', 'contact_info', 'categories']

        # Optional: Add CSS classes or placeholders to make the form look nicer
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Enter ad title'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'location': forms.TextInput(attrs={'placeholder': 'City or region'}),
            'contact_info': forms.TextInput(attrs={'placeholder': 'Phone or email'}),
        }


# --- Review Form ---
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5}),
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your review here...'}),
        }
