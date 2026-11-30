from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegistrationForm, AdForm
from .models import Ad

# --- Ваши существующие представления ---

def home(request):
    # Отображает ваш home.html
    return render(request, 'shop/home.html')


def about(request):
    # Заглушка, так как файла about.html пока нет
    return HttpResponse("Страница 'О нас' в разработке")


def contact(request):
    # Заглушка, так как файла contact.html пока нет
    return HttpResponse("Страница 'Контакты' в разработке")


def create_ad(request):
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.save()
            return redirect('home')
    else:
        form = AdForm()
    return render(request, 'shop/create_ad.html', {'form': form})


def success(request):
    # Отображает ваш success.html
    return render(request, 'shop/success.html')


# --- Представление для регистрации ---

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            # После успешной регистрации перенаправляем на страницу успеха
            # Если хотите перенаправить на главную, замените 'success' на 'home'
            return redirect('success')
    else:
        form = RegistrationForm()

    # Отправляем форму в шаблон register.html (не забудьте его создать!)
    return render(request, 'shop/register.html', {'form': form})

def approve_ad(request):
    ads = Ad.objects.filter(is_approved=False)
    if request.method == 'POST':
        for ad in ads:
            if str(ad.id) in request.POST:
                ad.is_approved = True
                ad.save()
        return redirect('home')
    return render(request, 'shop/approve_ad.html', {'ads': ads})