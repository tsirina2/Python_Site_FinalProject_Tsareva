from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied

from .forms import RegistrationForm, AdForm, ReviewForm
from .models import Ad


# --- Home / Catalog ---
def home(request):
    # Only show approved ads
    ads = Ad.objects.filter(is_approved=True)

    # Search by title and description
    q = request.GET.get('q', '').strip()
    if q:
        ads = ads.filter(Q(title__icontains=q) | Q(description__icontains=q))

    # Filter by location
    location = request.GET.get('location', '').strip()
    if location:
        ads = ads.filter(location__icontains=location)

    # Filter by price
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    if min_price:
        ads = ads.filter(price__gte=min_price)
    if max_price:
        ads = ads.filter(price__lte=max_price)

    context = {
        'ads': ads,
        'q': q,
        'location': location,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'shop/home.html', context)


# --- Static Pages ---
def about(request):
    return HttpResponse("Страница 'О нас' в разработке")


def contact(request):
    return HttpResponse("Страница 'Контакты' в разработке")


def success(request):
    return render(request, 'shop/success.html')


# --- Registration ---
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('success')
    else:
        form = RegistrationForm()
    return render(request, 'shop/register.html', {'form': form})


# --- Create Ad ---
@login_required
def create_ad(request):
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.user = request.user  # Connect the ad to the logged-in user
            ad.save()
            form.save_m2m()  # Required because we have a ManyToMany field (categories)
            return redirect('home')
    else:
        form = AdForm()
    return render(request, 'shop/ad_form.html', {'form': form})


# --- Ad Detail & Reviews ---
def ad_detail(request, pk):
    ad = get_object_or_404(Ad, pk=pk, is_approved=True)
    reviews = ad.reviews.order_by('-created_at')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.ad = ad
            review.author = request.user
            review.save()
            return redirect('ad_detail', pk=ad.pk)
    else:
        form = ReviewForm()

    show_contacts = request.user.is_authenticated
    return render(request, 'shop/ad_detail.html', {
        'ad': ad,
        'reviews': reviews,
        'form': form,
        'show_contacts': show_contacts,
    })


# --- Edit Ad ---
@login_required
def ad_edit(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    if ad.user != request.user:
        raise PermissionDenied  # Only the owner can edit

    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES, instance=ad)
        if form.is_valid():
            form.save()
            return redirect('ad_detail', pk=ad.pk)
    else:
        form = AdForm(instance=ad)
    return render(request, 'shop/ad_form.html', {'form': form})


# --- Delete Ad ---
@login_required
def ad_delete(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    if ad.user != request.user:
        raise PermissionDenied  # Only the owner can delete

    if request.method == 'POST':
        ad.delete()
        return redirect('home')
    return render(request, 'shop/ad_confirm_delete.html', {'ad': ad})


# --- Approve Ads (Moderation) ---
@user_passes_test(lambda u: u.is_staff, login_url='login')
def approve_ad(request):
    ads = Ad.objects.filter(is_approved=False)
    if request.method == 'POST':
        for ad in ads:
            if str(ad.id) in request.POST:
                ad.is_approved = True
                ad.save()
        return redirect('home')
    return render(request, 'shop/approve_ad.html', {'ads': ads})