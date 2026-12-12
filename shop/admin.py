from django.contrib import admin
from .models import Ad, Category, Review

# Custom admin for Ad (keeps your custom action)
@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_approved', 'created_at', 'price', 'user')
    list_filter = ('is_approved',)
    actions = ['approve_ads']

    @admin.action(description='Approve selected ads')
    def approve_ads(self, request, queryset):
        queryset.update(is_approved=True)

# Register the other models normally at the bottom (no indent!)
admin.site.register(Category)
admin.site.register(Review)
