# Sphere/models.py
import logging
from django.db import models
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from decimal import Decimal
from ckeditor.fields import RichTextField

logger = logging.getLogger(__name__)

class Event(models.Model):
    name = models.CharField(max_length=200)
    short_detail = models.TextField()
    event_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=255)
    meeting_link = models.URLField(blank=True, null=True) 
    registered = models.IntegerField(default=0)
    people_required = models.IntegerField()
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    image = models.ImageField(upload_to="events/", blank=True, null=True)

    def __str__(self):
        return self.name
    def event_duration(self):
        return f"{self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"
    event_duration.short_description = "Duration"


    @property
    def verified_count(self):
        """Count only verified payments."""
        from Sphere.models import PaymentVerification
        return PaymentVerification.objects.filter(event=self, verified=True).count()

    @property
    def is_full(self):
        return self.verified_count >= self.people_required



class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    registered_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")  # Prevent duplicate registrations

    def __str__(self):
        return f"{self.user.username} -> {self.event.name}"


class PaymentVerification(models.Model):
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    mpesa_code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100, default='')
    phone_number = models.CharField(max_length=20, default='')
    email = models.EmailField(max_length=100, null=True)
    phone_number = models.CharField(max_length=15)
    verified = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"{self.full_name} - {self.mpesa_code}"

    def save(self, *args, **kwargs):
        was_verified = False
        if self.pk:
            previous = PaymentVerification.objects.filter(pk=self.pk).first()
            was_verified = previous.verified if previous else False

        super().save(*args, **kwargs)

        # Reset per-call status. Anything reading these right after save()
        # (e.g. admin.py) gets an accurate picture of what just happened,
        # instead of assuming the email went out.
        self.email_sent = False
        self.email_error = None

        if self.verified and not was_verified:
            event = self.event

            if event.registered < event.people_required:
                event.registered += 1
                event.save()

            self.email_sent, self.email_error = self._send_verification_email(event)

    def _send_verification_email(self, event):
        """
        Sends the "payment verified" email with meeting/access details to the
        registrant. Returns (sent: bool, error: str | None) so callers (like
        the admin) can report an accurate outcome instead of assuming success.
        """
        if not self.email:
            return False, "No email address on file for this record."

        access_line = (
            f"Join here: {event.meeting_link}"
            if event.meeting_link
            else f"Venue: {event.location}"
        )

        try:
            # No emoji/symbols in the subject line - spam filters score
            # these fairly aggressively on transactional mail. Emoji are
            # fine in the admin-facing messages.success()/warning() text,
            # just not in anything that actually goes out over SMTP.
            send_mail(
                subject=f"Payment Verified - Access Details for {event.name}",
                message=(
                    f"Hello {self.full_name},\n\n"
                    f"Your payment for '{event.name}' has been verified successfully.\n\n"
                    f"{access_line}\n"
                    f"Date: {event.event_date}\n\n"
                    f"Thank you for registering!\n"
                    f"NovaSphere IT Solutions Ltd"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.email],
                fail_silently=False,
            )
            return True, None
        except Exception as e:
            logger.error(f"Failed to send verification email to {self.email}: {e}")
            return False, str(e)

class ContactMessage(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, default='')
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"
    
# SwasTasks Models
class Task(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posted_tasks'
    )

    assigned_worker = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks'
    )

    title = models.CharField(max_length=255)
    description = models.TextField()

    # Amount client pays
    budget = models.DecimalField(max_digits=10, decimal_places=2)

    deadline = models.DateField()
    attachment = models.FileField(upload_to='task_attachments/', blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def platform_fee(self):
        return self.budget * Decimal("0.70")

    @property
    def worker_payment(self):
        return self.budget * Decimal("0.30")

    def __str__(self):
        return self.title

class Bid(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='bids')
    worker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bids')
    message = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('task', 'worker')  # one bid per worker per task

    def __str__(self):
        return f"{self.worker.username} bid on {self.task.title}"

class FreelancerProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="freelancer_profile"
    )
    profession = models.CharField(max_length=100)

    highest_qualification = models.CharField(max_length=100)

    institution = models.CharField(max_length=150)

    cv = models.FileField(upload_to='cv/')

    certificate = models.FileField(upload_to='certificates/', blank=True)

    portfolio = models.URLField(blank=True)

    github = models.URLField(blank=True)

    linkedin = models.URLField(blank=True)

    years_of_experience = models.PositiveIntegerField(default=0)

class WorkSubmission(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='submissions')
    worker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    file = models.FileField(upload_to='work_submissions/')
    notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.worker.username} submitted for {self.task.title}"
    
class TaskPayment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='task_payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    phone = models.CharField(
        max_length=15
    )

    reference = models.CharField(
        max_length=100,
        unique=True
    )

    access_code = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.reference} ({self.status})"


# --- About page: Client Testimonials ---
class Testimonial(models.Model):
    client_name = models.CharField(max_length=100)
    client_role = models.CharField(
        max_length=150, blank=True,
        help_text="e.g. VP of Development at Business"
    )
    quote = models.TextField(help_text="The testimonial text.")
    photo = models.ImageField(
        upload_to="testimonials/", blank=True, null=True,
        help_text="Optional headshot/avatar for the client."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Untick to hide this testimonial from the site without deleting it."
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Lower numbers are shown first in the slideshow."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.client_name} — {self.client_role or 'Testimonial'}"


# --- About page: Blog / Latest News ---
class BlogPost(models.Model):
    CATEGORY_CHOICES = [
        ("it-support", "IT Support"),
        ("software", "Software & Systems"),
        ("cybersecurity", "Cybersecurity"),
        ("cloud", "Cloud"),
        ("ai", "AI & Machine Learning"),
        ("iot", "IoT"),
        ("sms-ussd", "SMS & USSD"),
        ("company", "Company News"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=270, unique=True, blank=True)
    excerpt = models.TextField(
        max_length=400, help_text="Short summary shown on the blog card/preview."
    )
    content = RichTextField(
        blank=True,
        help_text="Full article body. Use the toolbar to add headings, bold text, and bullet lists — these will render styled on the blog detail page."
    )
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="company")
    image = models.ImageField(upload_to="blog/")
    is_featured = models.BooleanField(
        default=False,
        help_text="Show this post large at the top of the blog section. Only one should be featured at a time."
    )
    is_published = models.BooleanField(default=True)
    published_date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ["-published_date"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            slug = base_slug
            i = 1
            while BlogPost.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base_slug}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)