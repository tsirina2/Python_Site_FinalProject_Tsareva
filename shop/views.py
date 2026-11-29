from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegistrationForm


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
    # Отображает ваш create.html
    # Если у вас там есть форма, логику POST-запроса мы добавим позже
    return render(request, 'shop/create.html')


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