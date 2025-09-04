from django.contrib import admin
from .models import Book, Review, Category, Profile

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "average_rating")
    list_filter = ("author", "categories")
    search_fields = ("title", "author")
    filter_horizontal = ("categories",)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("book", "user", "rating", "created_at")
    list_filter = ("rating", "book__author")
    search_fields = ("book__title", "user__username", "comment")

admin.site.register(Category)
admin.site.register(Profile)
