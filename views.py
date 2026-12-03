from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Book
from django.core.mail import EmailMessage
from django.conf import settings


def home(request):
    query = request.GET.get("search", "").strip()
    books = Book.objects.all().order_by("title")

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query)
        )

    return render(request, "store/home.html", {
        "books": books,
        "query": query,
    })


def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    return render(request, "store/book_detail.html", {
        "book": book,
    })

from .forms import OrderForm


def place_order(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if request.method == "POST":
        form = OrderForm(request.POST)

        if form.is_valid():
            order = form.save(commit=False)
            order.book = book
            order.save()
            email = EmailMessage(
                subject=f"Your Book Order #{order.id}",
                body=(
                    f"Hello {order.customer_name},\n\n"
                    f"Thank you for ordering {book.title}.\n"
                    f"Your order number is {order.id}.\n\n"
                    "Please find your eBook placeholder attached.\n\n"
                    "Online Bookstore"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[order.customer_email],
            )

            placeholder = (
                f"Online Bookstore - eBook Placeholder\n\n"
                f"Book: {book.title}\n"
                f"Author: {book.author}\n"
                f"Order ID: {order.id}\n\n"
                "This is a demo file, not an actual eBook."
            )

            email.attach(
                "ebook_placeholder.txt",
                placeholder,
                "text/plain"
            )

            email.send()

            return render(request, "store/order_form.html", {
                "book": book,
                "success": True,
                "order": order,
            })

    else:
        form = OrderForm()

    return render(request, "store/order_form.html", {
        "book": book,
        "form": form,
    })