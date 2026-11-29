from django.contrib import admin
from django.urls import path, include  # <-- Make sure 'include' is here

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shop.urls')),  # <-- This line connects your app!
]
