from django.test import TestCase
from django.core import mail
from django.test import override_settings
from .models import Book, Order


class BookstoreTests(TestCase):

    def setUp(self):
        self.book = Book.objects.create(
            title="Test Book",
            author="Test Author",
            price=9.99
        )

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Book")

    def test_book_details(self):
        response = self.client.get(f"/book/{self.book.id}/")
        self.assertEqual(response.status_code, 200)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_order(self):
        response = self.client.post(
            f"/book/{self.book.id}/order/",
            {
                "customer_name": "Test Customer",
                "customer_email": "test@example.com"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            mail.outbox[0].attachments[0][0],
            "ebook_placeholder.txt"
        )