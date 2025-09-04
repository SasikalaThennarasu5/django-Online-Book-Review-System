from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.forms import UserCreationForm
from django.core.mail import mail_admins
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, UpdateView

from .forms import SearchForm, ReviewForm
from .models import Book, Review




class BookListView(ListView):
    model = Book
    template_name = "reviews/book_list.html"
    context_object_name = "books"
    paginate_by = 6

    def get_queryset(self):
        qs = Book.objects.all().prefetch_related("categories")
        self.search_form = SearchForm(self.request.GET or None)
        if self.search_form.is_valid():
            q = self.search_form.cleaned_data.get("q")
            if q:
                qs = qs.filter(Q(title__icontains=q) | Q(author__icontains=q))
        return qs.order_by("title")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = self.search_form
        return ctx

def book_detail(request, pk):
    book = get_object_or_404(Book.objects.prefetch_related("reviews__user"), pk=pk)
    user_review = None
    if request.user.is_authenticated:
        user_review = book.reviews.filter(user=request.user).first()
    return render(request, "reviews/book_detail.html", {"book": book, "user_review": user_review})

class ReviewDetailView(DetailView):
    model = Review
    template_name = "reviews/review_detail.html"
    context_object_name = "review"

class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.book = get_object_or_404(Book, pk=self.kwargs["book_id"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.book = self.book
        response = super().form_valid(form)
        messages.success(self.request, "Review added successfully!")
        # email notify admins
        mail_admins(
            subject=f"New review for {self.book.title}",
            message=f"{self.request.user.username} rated {form.instance.rating}/5\n\n{form.instance.comment}",
            fail_silently=True,
        )
        return response

    def get_success_url(self):
        return reverse("book_detail", args=[self.book.pk])

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["book"] = self.book
        return ctx

class OwnerOrStaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        return user.is_staff or (obj.user_id == user.id)

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to modify this review.")
        return redirect("review_detail", pk=self.get_object().pk)

class ReviewUpdateView(LoginRequiredMixin, OwnerOrStaffRequiredMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Review updated successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("review_detail", args=[self.object.pk])

class ReviewDeleteView(LoginRequiredMixin, OwnerOrStaffRequiredMixin, DeleteView):
    model = Review
    template_name = "reviews/review_confirm_delete.html"
    success_url = reverse_lazy("book_list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Review deleted.")
        return super().delete(request, *args, **kwargs)

def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! You can log in now.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

class BookCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Book
    fields = ["title", "author", "description", "cover_image", "categories"]
    template_name = "reviews/book_form.html"
    success_url = "/"

    def test_func(self):
        # Only staff can add books
        return self.request.user.is_staff
    
class BookUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Book
    fields = ["title", "author", "description", "cover_image", "categories"]
    template_name = "reviews/book_form.html"

    def test_func(self):
        return self.request.user.is_staff  # only staff can edit

    def get_success_url(self):
        return reverse_lazy("book_detail", args=[self.object.pk])


class BookDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Book
    template_name = "reviews/book_confirm_delete.html"
    success_url = reverse_lazy("book_list")

    def test_func(self):
        return self.request.user.is_staff  # only staff can delete