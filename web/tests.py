from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from PIL import Image as PillowImage

from .models import Feeddback, Image, Order

User = get_user_model()
LANGUAGES = ("home", "homegreek")
TEST_PASSWORD = "Testing-only-Tea-Copper-583!"


def photo(name="sample.png", color="maroon"):
    file = BytesIO()
    PillowImage.new("RGB", (24, 18), color).save(file, format="PNG")
    return SimpleUploadedFile(name, file.getvalue(), content_type="image/png")


class PortfolioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser("test-admin")
        cls.owner = User.objects.create_user("test-owner")

    def setUp(self):
        media = TemporaryDirectory()
        self.addCleanup(media.cleanup)
        self.media = Path(media.name)
        self.enterContext(self.settings(MEDIA_ROOT=self.media))

    def test_gallery_admin_create_edit_delete_on_both_homepages(self):
        admin = Client()
        admin.force_login(self.admin)
        add = reverse("admin:web_image_add")
        response = admin.post(add, {"title": "First gallery upload", "image": photo()})
        self.assertEqual(response.status_code, 302)
        entry = Image.objects.get(title="First gallery upload")
        first_url = entry.image.url
        for home in LANGUAGES:
            self.assertContains(self.client.get(reverse(home)), first_url)
        self.assertEqual(self.client.get(first_url).status_code, 200)

        change = reverse("admin:web_image_change", args=[entry.pk])
        self.assertEqual(admin.post(change, {"title": "Edited gallery image", "image": photo("edited.png")}).status_code, 302)
        entry.refresh_from_db()
        for home in LANGUAGES:
            response = self.client.get(reverse(home))
            self.assertContains(response, entry.image.url)
            self.assertContains(response, "Edited gallery image")
            self.assertNotContains(response, first_url)
        self.assertEqual(self.client.get(first_url).status_code, 404)

        delete = reverse("admin:web_image_delete", args=[entry.pk])
        self.assertEqual(admin.post(delete, {"post": "yes"}).status_code, 302)
        for home in LANGUAGES:
            self.assertNotContains(self.client.get(reverse(home)), entry.image.url)
        self.assertEqual(self.client.get(entry.image.url).status_code, 404)

    def test_missing_and_empty_gallery_are_safe(self):
        Image.objects.create(title="Missing file", image="images/missing.png")
        Image.objects.create(title="Blank", image="")
        for home in LANGUAGES:
            response = self.client.get(reverse(home))
            self.assertContains(response, 'class="gallery-empty"')
            self.assertNotContains(response, "/media/images/missing.png")

    def test_seed_is_idempotent_and_creates_no_users_or_orders(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Image.objects.count(), 8)
        self.assertEqual(Feeddback.objects.filter(show=True).count(), 3)
        self.assertEqual(User.objects.count(), 2)
        self.assertFalse(Order.objects.exists())
        for home in LANGUAGES:
            self.assertContains(self.client.get(reverse(home)), "Sample testimonial")
            self.assertContains(self.client.get(reverse(home)), "/media/images/sample-8.jpg")

    def test_bilingual_sign_up_login_and_post_only_logout(self):
        for prefix, home in (("", "home"), ("greek", "homegreek")):
            with self.subTest(prefix=prefix):
                username = (prefix or "english") + "-flow"
                signup = reverse(prefix + "signupuser")
                login = reverse(prefix + "loginuser")
                logout = reverse(prefix + "logoutuser")
                self.assertEqual(self.client.get(signup).status_code, 200)
                self.assertEqual(self.client.post(signup, {"username": username, "password1": "123", "password2": "123"}).status_code, 200)
                self.assertFalse(User.objects.filter(username=username).exists())
                self.assertRedirects(self.client.post(signup, {"username": username, "password1": TEST_PASSWORD, "password2": TEST_PASSWORD}), reverse(home))
                self.assertEqual(self.client.get(logout).status_code, 405)
                self.assertRedirects(self.client.post(logout), reverse(home))
                self.assertRedirects(self.client.post(login, {"username": username, "password": TEST_PASSWORD}), reverse(home))
                self.client.post(logout)

    def test_owner_permissions_for_feedback_orders_and_customer_media(self):
        feedback = Feeddback.objects.create(user=self.owner, feedback="Owner-only sample", customer_photo=photo("feedback.png"))
        order = Order.objects.create(user=self.owner, order="Sample order", customer_photo=photo("order.png"))
        for public in (self.client, Client()):
            for url in (feedback.customer_photo.url, order.customer_photo.url):
                self.assertEqual(public.get(url).status_code, 404)

        visitor = Client()
        visitor.force_login(User.objects.create_user("test-visitor"))
        for prefix in ("", "greek"):
            for name, item in (("viewfeedback", feedback), ("vieworder", order)):
                url = reverse(prefix + name, args=[item.pk])
                self.assertEqual(visitor.get(url).status_code, 404)
                self.assertEqual(visitor.post(url).status_code, 404)
        for url in (feedback.customer_photo.url, order.customer_photo.url):
            self.assertEqual(visitor.get(url).status_code, 404)

        self.client.force_login(self.owner)
        for url in (feedback.customer_photo.url, order.customer_photo.url):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["Content-Type"], "image/png")
            self.assertIn("no-store", response.headers["Cache-Control"])
            response.close()

        for prefix in ("", "greek"):
            self.assertEqual(self.client.get(reverse(prefix + "viewfeedback", args=[feedback.pk])).status_code, 200)
            self.assertEqual(self.client.get(reverse(prefix + "vieworder", args=[order.pk])).status_code, 200)

    def test_csrf_required_for_owner_changes(self):
        feedback = Feeddback.objects.create(user=self.owner, feedback="Sample")
        protected = Client(enforce_csrf_checks=True)
        protected.force_login(self.owner)
        delete = reverse("deletefeedback", args=[feedback.pk])
        self.assertEqual(protected.get(delete).status_code, 405)
        self.assertEqual(protected.post(delete).status_code, 403)
        self.assertTrue(Feeddback.objects.filter(pk=feedback.pk).exists())

    def test_upload_validation_and_storage_collision(self):
        self.client.force_login(self.admin)
        wrong = photo("wrong.jpg")
        response = self.client.post(reverse("admin:web_image_add"), {"title": "Rejected", "image": wrong})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Image.objects.filter(title="Rejected").exists())
        first = Image.objects.create(title="First", image=photo())
        second = Image.objects.create(title="Second", image=photo(color="gold"))
        self.assertNotEqual(first.image.name, second.image.name)
        self.assertTrue((self.media / first.image.name).is_file())

    def test_bilingual_feedback_and_order_creation(self):
        self.client.force_login(self.owner)
        for prefix in ("", "greek"):
            with self.subTest(prefix=prefix):
                response = self.client.post(reverse(prefix + "feedback"), {
                    "customer_first_name": "Sample",
                    "customer_second_name": "User",
                    "feedback_description": f"Sample feedback for {prefix or 'English'}",
                    "feedback": f"Feedback for {prefix or 'English'}",
                    "customer_photo": photo(),
                })
                self.assertIn(response.status_code, (200, 302))
                self.assertTrue(Feeddback.objects.filter(user=self.owner, feedback=f"Feedback for {prefix or 'English'}", show=False).exists())
                response = self.client.post(reverse(prefix + "order"), {
                    "country": "Greece", "town": "Sample town", "address": "Example address",
                    "postalcode": "00000", "customer_first_name": "Sample", "customer_second_name": "User",
                    "order_description": f"Demo order for {prefix or 'English'}", "order": f"Order for {prefix or 'English'}",
                })
                self.assertIn(response.status_code, (200, 302))
                self.assertTrue(Order.objects.filter(user=self.owner, order=f"Order for {prefix or 'English'}", deleted=False).exists())

    def test_non_staff_cannot_access_gallery_admin(self):
        self.client.force_login(self.owner)
        url = reverse("admin:web_image_add")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertIn(reverse("admin:login"), self.client.get(url).url)
