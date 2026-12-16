from django.contrib import admin
from django.utils.html import format_html
from .models import Event, PaymentVerification, Testimonial, BlogPost
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages

# --- Inline for Event page ---
class PaymentVerificationInline(admin.TabularInline):
    model = PaymentVerification
    extra = 0
    fields = ('full_name', 'email', 'mpesa_code', 'verified', 'timestamp')
    readonly_fields = ('timestamp',)
    show_change_link = True


# --- Event Admin ---
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "event_date", "event_duration", "location", "registered", "people_required")
    list_filter = ("event_date", "location")
    search_fields = ("name", "location")
    ordering = ("event_date",)
    inlines = [PaymentVerificationInline]


# --- Payment Verification Admin ---
@admin.register(PaymentVerification)
class PaymentVerificationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'event', 'mpesa_code', 'verified', 'timestamp')
    list_filter = ('verified', 'event')
    search_fields = ('mpesa_code', 'phone_number', 'full_name', 'email')
    ordering = ('-timestamp',)
    actions = ['mark_as_verified']

    def save_model(self, request, obj, form, change):
        was_verified = False
        if change:
            previous = PaymentVerification.objects.filter(pk=obj.pk).first()
            was_verified = previous.verified if previous else False

        # obj.save() (called inside super().save_model()) is where the actual
        # email gets sent — see PaymentVerification.save() in models.py. It
        # sets obj.email_sent / obj.email_error so we can report a message
        # that reflects what really happened, instead of assuming success.
        super().save_model(request, obj, form, change)

        # Only report on a genuine False -> True transition
        if obj.verified and not was_verified:
            if not obj.email:
                messages.warning(request, "⚠️ Verified, but this record has no email address, so nothing was sent.")
            elif getattr(obj, 'email_sent', False):
                messages.success(request, f"✅ Verified — email with meeting link sent to {obj.email}.")
            else:
                error = getattr(obj, 'email_error', 'unknown error')
                messages.error(request, f"❌ Verified, but the notification email failed to send: {error}")
        elif obj.verified and was_verified:
            messages.info(request, "This payment was already verified earlier — no new email was triggered.")

    def mark_as_verified(self, request, queryset):
        """
        Bulk action. Deliberately loops and calls .save() on each object
        instead of queryset.update(verified=True) — update() bypasses save()
        entirely, which would silently skip the notification email.
        """
        sent, skipped, failed = 0, 0, 0
        for obj in queryset.filter(verified=False):
            obj.verified = True
            obj.save()
            if not obj.email:
                skipped += 1
            elif getattr(obj, 'email_sent', False):
                sent += 1
            else:
                failed += 1

        if sent:
            messages.success(request, f"✅ Verified and notified {sent} registrant(s).")
        if skipped:
            messages.warning(request, f"⚠️ {skipped} record(s) verified but had no email on file.")
        if failed:
            messages.error(request, f"❌ {failed} notification email(s) failed to send.")
    mark_as_verified.short_description = "Mark selected payments as verified (sends email)"


# --- Testimonial Admin (About page slideshow) ---
@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'client_role', 'photo_preview', 'is_active', 'order', 'created_at')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('client_name', 'client_role', 'quote')
    ordering = ('order', '-created_at')
    fields = ('client_name', 'client_role', 'quote', 'photo', 'is_active', 'order')

    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:32px;width:32px;border-radius:50%;object-fit:cover;" />', obj.photo.url)
        return "—"
    photo_preview.short_description = "Photo"


# --- Blog Post Admin (About page "Our latest news") ---
@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_featured', 'is_published', 'published_date')
    list_filter = ('category', 'is_published', 'is_featured')
    search_fields = ('title', 'excerpt')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('-published_date',)
    fields = ('title', 'slug', 'category', 'image', 'excerpt', 'content', 'is_featured', 'is_published', 'published_date')