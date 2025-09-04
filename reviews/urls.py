from django.urls import path
from . import views

urlpatterns = [
    path("", views.BookListView.as_view(), name="book_list"),
    path("book/<int:pk>/", views.book_detail, name="book_detail"),
    path("review/<int:pk>/", views.ReviewDetailView.as_view(), name="review_detail"),
    path("book/<int:book_id>/review/add/", views.ReviewCreateView.as_view(), name="review_add"),
    path("review/<int:pk>/edit/", views.ReviewUpdateView.as_view(), name="review_edit"),
    path("review/<int:pk>/delete/", views.ReviewDeleteView.as_view(), name="review_delete"),
    path("book/add/", views.BookCreateView.as_view(), name="book_add"),
    path("book/<int:pk>/edit/", views.BookUpdateView.as_view(), name="book_edit"),
    path("book/<int:pk>/delete/", views.BookDeleteView.as_view(), name="book_delete"),


]
