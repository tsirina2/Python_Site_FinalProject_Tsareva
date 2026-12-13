from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Ad, Review, Category


class ClothesShopTests(TestCase):

    def setUp(self):
        # 1. Create standard users
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.other_user = User.objects.create_user(username='otheruser', password='password123')
        self.moderator = User.objects.create_user(
            username='moderator', password='password123', is_staff=True
        )

        # 2. Create a category
        self.category = Category.objects.create(name='Jackets')

        # 3. Create an ad (approved) for testing detail/search/reviews
        self.ad = Ad.objects.create(
            title='Winter Jacket',
            description='Warm and cozy',
            price=100.00,
            location='Moscow',
            user=self.user,
            is_approved=True,
            contact_info='owner@example.com'  # Added to match model if needed
        )
        self.ad.categories.add(self.category)

        # 4. Create an unapproved ad for moderation tests
        self.unapproved_ad = Ad.objects.create(
            title='Pending Jacket',
            description='Waiting for approval',
            price=50.00,
            location='SPb',
            user=self.user,
            is_approved=False
        )

    # --- 1. Original Test (Keep and Expand) ---
    def test_add_ad_to_database(self):
        """Проверяется сохранение объявления и начальный статус модерации."""
        ad = Ad.objects.create(
            title='New Ad',
            description='Test desc',
            price=10.00,
            location='Kazan',
            user=self.user,
            is_approved=False
        )
        self.assertEqual(Ad.objects.count(), 3)  # 2 from setUp + 1 here
        self.assertFalse(ad.is_approved)  # By default, moderation is pending

    # --- 2. Registration Test ---
    def test_user_registration(self):
        """Тест регистрации нового пользователя."""
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'ComplexPass123!',
            'password2': 'ComplexPass123!',
            # 'email': 'new@example.com', # UNCOMMENT if your form requires email
        })
        # Redirects to success page on valid form
        self.assertRedirects(response, reverse('success'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    # --- 3. Ad Creation via Form ---
    def test_create_ad_form(self):
        """Тест создания объявления через форму авторизованным пользователем."""
        self.client.login(username='testuser', password='password123')
        response = self.client.post(reverse('create_ad'), {
            'title': 'Form Ad',
            'description': 'Created via form',
            'price': 200.00,
            'location': 'Sochi',
            'categories': [self.category.id],
            'contact_info': 'test@example.com',  # Added in case form requires it
        })
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(Ad.objects.count(), 3)
        created_ad = Ad.objects.latest('id')
        self.assertEqual(created_ad.title, 'Form Ad')
        self.assertEqual(created_ad.user, self.user)
        self.assertFalse(created_ad.is_approved)  # Must be moderated

    # --- 4. Search Test ---
    def test_search_ads(self):
        """Тест поиска по названию и описанию."""
        response = self.client.get(reverse('home'), {'q': 'Winter'})
        self.assertContains(response, 'Winter Jacket')
        self.assertNotContains(response, 'Pending Jacket')  # Unapproved ads are hidden

        response = self.client.get(reverse('home'), {'q': 'cozy'})
        self.assertContains(response, 'Winter Jacket')

    # --- 5. Edit Ad Test (Owner vs Non-Owner) ---
    def test_edit_ad_owner(self):
        """Владелец может редактировать объявление."""
        self.client.login(username='testuser', password='password123')
        response = self.client.post(reverse('ad_edit', args=[self.ad.pk]), {
            'title': 'Updated Jacket',
            'description': 'Updated desc',
            'price': 150.00,
            'location': 'Moscow',
            'categories': [self.category.id],
            'contact_info': 'test@example.com',
        })
        self.assertRedirects(response, reverse('ad_detail', args=[self.ad.pk]))
        self.ad.refresh_from_db()
        self.assertEqual(self.ad.title, 'Updated Jacket')

    def test_edit_ad_non_owner(self):
        """Не-владелец получает 403 Forbidden."""
        self.client.login(username='otheruser', password='password123')
        response = self.client.get(reverse('ad_edit', args=[self.ad.pk]))
        self.assertEqual(response.status_code, 403)  # PermissionDenied

    # --- 6. Delete Ad Test (Owner vs Non-Owner) ---
    def test_delete_ad_owner(self):
        """Владелец может удалить объявление."""
        self.client.login(username='testuser', password='password123')
        response = self.client.post(reverse('ad_delete', args=[self.ad.pk]))
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(Ad.objects.filter(pk=self.ad.pk).count(), 0)

    def test_delete_ad_non_owner(self):
        """Не-владелец получает 403 Forbidden."""
        self.client.login(username='otheruser', password='password123')
        response = self.client.post(reverse('ad_delete', args=[self.ad.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Ad.objects.filter(pk=self.ad.pk).count(), 1)

    # --- 7. Moderation Test (Staff Only) ---
    def test_moderation_access_denied_for_regular_user(self):
        """Обычный пользователь не может открыть страницу модерации."""
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('approve_ad'))
        self.assertEqual(response.status_code, 302)  # Redirects to login because user_passes_test fails

    def test_moderation_access_allowed_for_staff(self):
        """Модератор (staff) может открыть и одобрить объявление."""
        self.client.login(username='moderator', password='password123')
        response = self.client.get(reverse('approve_ad'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pending Jacket')

        # Approve the ad
        response = self.client.post(reverse('approve_ad'), {str(self.unapproved_ad.id): 'on'})
        self.assertRedirects(response, reverse('home'))
        self.unapproved_ad.refresh_from_db()
        self.assertTrue(self.unapproved_ad.is_approved)

    # --- 8. Reviews Test ---
    def test_add_review_authenticated(self):
        """Авторизованный пользователь может оставить отзыв."""
        self.client.login(username='otheruser', password='password123')
        response = self.client.post(reverse('ad_detail', args=[self.ad.pk]), {
            'rating': 5,
            'text': 'Great jacket!'
        })
        self.assertRedirects(response, reverse('ad_detail', args=[self.ad.pk]))
        self.assertEqual(Review.objects.count(), 1)
        review = Review.objects.first()
        self.assertEqual(review.author, self.other_user)
        self.assertEqual(review.rating, 5)

    def test_add_review_unauthenticated(self):
        """Анонимный пользователь не может оставить отзыв."""
        response = self.client.post(reverse('ad_detail', args=[self.ad.pk]), {
            'rating': 4,
            'text': 'Anonymous review attempt'
        })
        # Note: make sure 'login' is the correct name in your urls.py
        self.assertRedirects(response, reverse('login') + '?next=' + reverse('ad_detail', args=[self.ad.pk]))
        self.assertEqual(Review.objects.count(), 0)

    # --- 9. Access Restrictions (Contact Info) ---
    def test_contact_info_visible_to_authenticated(self):
        """Контакты видны авторизованным пользователям."""
        self.ad.contact_info = 'test@example.com'
        self.ad.save()

        self.client.login(username='otheruser', password='password123')
        response = self.client.get(reverse('ad_detail', args=[self.ad.pk]))
        self.assertContains(response, 'test@example.com')

    def test_contact_info_hidden_from_anonymous(self):
        """Контакты скрыты от анонимных пользователей."""
        self.ad.contact_info = 'test@example.com'
        self.ad.save()

        response = self.client.get(reverse('ad_detail', args=[self.ad.pk]))
        self.assertNotContains(response, 'test@example.com')
        self.assertContains(response, 'Login')  # Should show login link instead
