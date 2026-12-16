from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Event, EventRegistration, PaymentVerification
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactForm, PaymentVerificationForm
from datetime import date
from django.shortcuts import render, redirect
from django.contrib import messages
from .stk_push import initiate_stk_push
from .forms import *
from .models import *
from django.contrib.auth import login
from .paystack import Paystack
from django.utils import timezone


# Core pages
def homepage(request):
    return render(request, 'Sphere/homepage.html')

def about(request):
    testimonials = Testimonial.objects.filter(is_active=True)

    published_posts = BlogPost.objects.filter(is_published=True)
    featured_post = published_posts.filter(is_featured=True).first()
    if featured_post:
        latest_posts = published_posts.exclude(pk=featured_post.pk)[:3]
    else:
        # No post explicitly marked featured — fall back to the most recent one.
        posts = list(published_posts[:4])
        featured_post = posts[0] if posts else None
        latest_posts = posts[1:4]

    return render(request, 'Sphere/about.html', {
        'testimonials': testimonials,
        'featured_post': featured_post,
        'latest_posts': latest_posts,
    })

def blog_list(request):
    published_posts = BlogPost.objects.filter(is_published=True)
    featured_post = published_posts.filter(is_featured=True).first()
    if featured_post:
        other_posts = published_posts.exclude(pk=featured_post.pk)
    else:
        posts = list(published_posts)
        featured_post = posts[0] if posts else None
        other_posts = posts[1:]

    return render(request, 'Sphere/blog.html', {
        'featured_post': featured_post,
        'posts': other_posts,
    })

def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    related_posts = BlogPost.objects.filter(
        is_published=True, category=post.category
    ).exclude(pk=post.pk)[:3]

    return render(request, 'Sphere/blog_detail.html', {
        'post': post,
        'related_posts': related_posts,
    })

def contact(request):
    return render(request, 'Sphere/contact.html')

# Solution pages
def IT_support(request):
    return render(request, 'Sphere/IT_support.html')

def software(request):
    return render(request, 'Sphere/software.html')

def ussd(request):
    return render(request, 'Sphere/ussd.html')

def SMS(request):
    return render(request, 'Sphere/sms.html')

def shortcode(request):
    return render(request, 'Sphere/shortcode.html')

def cloud(request):
    return render(request, 'Sphere/cloud.html')

def cctv(request):
    return render(request, 'Sphere/cctv.html')

def AI(request):
    return render(request, 'Sphere/AI.html')

def IOT(request):
    return render(request, 'Sphere/IOT.html')
def events(request):
    today = date.today()

    upcoming_events = Event.objects.filter(event_date__gte=today).order_by('event_date')
    past_events = Event.objects.filter(event_date__lt=today).order_by('-event_date')

    return render(request, "Sphere/events.html", {
        "upcoming_events": upcoming_events,
        "past_events": past_events,
    })

def privacy_policy(request):
    return render(request, "Sphere/privacy-policy.html")
def register_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if event.is_full:
        messages.error(request, "Sorry, this event is already full.")
        return redirect("events")

    if EventRegistration.objects.filter(event=event, user=request.user).exists():
        messages.warning(request, "You are already registered for this event.")
        return redirect("events")

    # Register the user, but don't count them yet (not paid)
    EventRegistration.objects.create(event=event, user=request.user)

    messages.success(request, f"You have successfully registered for {event.name}! Please pay via M-Pesa and verify your payment below.")
    return redirect("verify_payment", event_id=event.id)

def payment_instructions(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    return render(request, "Sphere/payment_instructions.html", {"event": event})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from urllib.parse import quote

def contact(request):
    if request.method == "POST":

        form = ContactForm(request.POST)

        if form.is_valid():

            name = form.cleaned_data["name"]
            email = form.cleaned_data["email"]
            phone = form.cleaned_data["phone"]
            subject = form.cleaned_data["subject"]
            message = form.cleaned_data["message"]

            # Require minimum 200 characters
            if len(message.strip()) < 200:
                messages.error(
                    request,
                    "Your message must contain at least 200 characters."
                )
                return render(
                    request,
                    "Sphere/contact.html",
                    {"form": form}
                )

            # Send auto-reply email
            try:
                send_mail(
                    subject="Thank You for Contacting NovaSphere",
                    message=f"""
Hi {name},

Thank you for contacting NovaSphere IT Solutions.

We have successfully received your inquiry regarding:

{subject}

Our team will review your request and get back to you shortly.

Regards,
NovaSphere IT Solutions
Phone: +254 714 937 625
Email: info@novasphereitsolutions.co.ke
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=False,
                )

            except Exception as e:
                print("Email Error:", e)

            # WhatsApp Message
            whatsapp_message = f"""
NEW WEBSITE INQUIRY | NOVASPHERE

Client Name: {name}
Email: {email}
Phone: {phone}

Subject:
{subject}

Project Information:
{message}
            """

            whatsapp_url = (
                "https://wa.me/254714937625?text="
                + quote(whatsapp_message)
            )

            return redirect(whatsapp_url)

    else:
        form = ContactForm()

    return render(
        request,
        "Sphere/contact.html",
        {"form": form}
    )

def verify_payment(request, event_id=None):
    event = get_object_or_404(Event, id=event_id) if event_id else None
    all_events = Event.objects.all().order_by('event_date')

    if request.method == "POST":
        form = PaymentVerificationForm(request.POST)
        if form.is_valid():
            mpesa_code = form.cleaned_data['mpesa_code'].strip().upper()
            selected_event_id = request.POST.get("event_id")

            if not selected_event_id:
                messages.error(request, "Please select an event to verify payment for.")
                return redirect('verify_payment', event_id=event.id if event else all_events.first().id)

            selected_event = get_object_or_404(Event, id=selected_event_id)

            if PaymentVerification.objects.filter(mpesa_code=mpesa_code).exists():
                messages.error(request, "This M-Pesa code has already been submitted.")
                return redirect('verify_payment', event_id=selected_event.id)

            # Create and save verification record
            verification = form.save(commit=False)
            verification.event = selected_event
            verification.verified = False  
            verification.save()

            # --- Notify admin that a new payment needs verification ---
            try:
                send_mail(
                    subject="🔔 New Payment Verification Request Submitted",
                    message=f"""Hello Admin,

A new event payment verification request has been submitted.

Details:
- Client Name: {verification.full_name}
- Phone: {verification.phone_number}
- Email: {verification.email}
- Event: {selected_event.name}
- M-Pesa Code: {mpesa_code}

Please log in to the Django Admin panel to verify this payment and release the meeting link.
""",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.ADMIN_NOTIFICATION_EMAIL],
                    fail_silently=True,  # don't break the user's flow if SMTP has a hiccup
                )
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Admin notification email failed: {e}")

            messages.success(request, "Payment submitted successfully! Admin will verify it shortly.")
            return redirect('verify_payment', event_id=selected_event.id)
        else:
            messages.error(request, "Please check your input and try again.")
    else:
        form = PaymentVerificationForm()

    return render(request, "Sphere/verify_payment.html", {
        "form": form,
        "event": event,
        "all_events": all_events,
    })


def pay_event(request, event_id):
    event = Event.objects.get(id=event_id)

    if request.method == "POST":
        phone = request.POST.get("phone")
        user_id = request.user.id if request.user.is_authenticated else "Guest"

        if not phone:
            messages.error(request, "Please enter your phone number.")
            return redirect("pay_for_event", event_id=event.id)

        response = initiate_stk_push(
            phone=phone,
            amount=event.registration_fee,
            event_name=event.name,
            user_id=user_id
        )

        if "error" in response:
            messages.error(request, "Payment initiation failed. Try again.")
        else:
            messages.success(request, "✅ Payment request sent. Check your phone simulator.")

        return redirect("pay_event", event_id=event.id)

    return render(request, "Sphere/pay_event.html", {"event": event})

#SWASTASKS VIEWS
# USER REGISTRATION 
from django.contrib.auth.decorators import login_required
from .models import Task, Bid, WorkSubmission

def register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log them in automatically
            messages.success(request, f"Welcome to NovaSphere, {user.username}!")
            return redirect('task_list')
    else:
        form = StudentRegistrationForm()
    return render(request, 'Sphere/register.html', {'form': form})

def task_list(request):
    tasks = Task.objects.filter(status='open').order_by('-created_at')
    return render(request, 'Sphere/task_list.html', {'tasks': tasks})


from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect


@login_required
def post_task(request):

    if request.method == "POST":

        title = request.POST.get("title")
        description = request.POST.get("description")
        budget = request.POST.get("budget")
        deadline = request.POST.get("deadline")
        phone = request.POST.get("phone")
        attachment = request.FILES.get("attachment")

        # ------------------------
        # Basic validation
        # ------------------------

        if not phone:
            messages.error(request, "Please enter your M-Pesa phone number.")
            return redirect("post_task")

        try:
            budget = Decimal(budget)
        except:
            messages.error(request, "Invalid budget amount.")
            return redirect("post_task")

        # ------------------------
        # Save data temporarily
        # ------------------------

        # Save task temporarily
        request.session["pending_task"] = {
           "title": title,
           "description": description,
           "budget": str(budget),
           "deadline": deadline,
           "phone": phone,
        }

        # Initialize Paystack transaction
        response = Paystack.initialize_payment(
            email=request.user.email,
            amount=budget
        )

        print(response)  # <-- For debugging

        if not response.get("status"):
            messages.error(
                request,
                response.get("message", "Unable to initialize payment.")
            )
            return redirect("post_task")

        data = response["data"]

        TaskPayment.objects.create(
            user=request.user,
            amount=budget,
            phone=phone,
            reference=data["reference"],
            access_code=data["access_code"],
            status="pending"
        )

        return redirect(data["authorization_url"])

    return render(request, "Sphere/post_task.html")

@login_required
def verify_task_payment(request):
    """
    Handles Paystack callback after payment.
    """

    reference = request.GET.get("reference")

    if not reference:
        messages.error(request, "Missing payment reference.")
        return redirect("post_task")

    # Verify transaction with Paystack
    response = Paystack.verify_payment(reference)

    if not response.get("status"):
        messages.error(request, "Unable to verify payment.")
        return redirect("post_task")

    payment_data = response.get("data", {})

    if payment_data.get("status") != "success":
        messages.error(request, "Payment was not successful.")
        return redirect("post_task")

    # Get the pending payment
    payment = get_object_or_404(
        TaskPayment,
        reference=reference,
        user=request.user
    )

    # Prevent duplicate task creation
    if payment.status == "success":
        messages.info(request, "This payment has already been processed.")
        return redirect("task_list")

    # Mark payment as successful
    payment.status = "success"
    payment.paid_at = timezone.now()
    payment.save()

    # Retrieve task details from the session
    task_data = request.session.get("pending_task")

    if not task_data:
        messages.error(request, "Task information could not be found.")
        return redirect("post_task")

    # Create the task
    Task.objects.create(
        client=request.user,
        title=task_data["title"],
        description=task_data["description"],
        budget=Decimal(task_data["budget"]),
        deadline=task_data["deadline"],
    )

    # Remove temporary session data
    del request.session["pending_task"]

    messages.success(
        request,
        "🎉 Payment successful! Your task has been posted."
    )

    return redirect("task_list")

@login_required
def freelancer_profile(request, username):

    freelancer = get_object_or_404(
        User,
        username=username
    )

    try:

        profile = freelancer.freelancer_profile

    except FreelancerProfile.DoesNotExist:

        if request.user.is_authenticated and request.user == freelancer:

            messages.info(
                request,
                "Please complete your profile."
            )

            return redirect("edit_profile")

        return render(
            request,
            "Sphere/profile_not_found.html",
            {
                "freelancer": freelancer
            }
        )

    return render(
        request,
        "Sphere/freelancer_profile.html",
        {
            "freelancer": freelancer,
            "profile": profile,
        }
    )

@login_required
def edit_profile(request):

    profile, created = FreelancerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = FreelancerProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()

            messages.success(request, "Your profile has been updated.")

            return redirect(
                "freelancer_profile",
                username=request.user.username
            )

    else:
        form = FreelancerProfileForm(instance=profile)

    return render(
        request,
        "Sphere/edit_profile.html",
        {
            "form": form
        }
    )

@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    bids = task.bids.all().order_by('-created_at')
    user_bid = bids.filter(worker=request.user).first()
    approved_bid = bids.filter(is_approved=True).first()
    user_submission = WorkSubmission.objects.filter(task=task, worker=request.user).first()

    return render(request, 'Sphere/task_detail.html', {
        'task': task,
        'bids': bids,
        'user_bid': user_bid,
        'approved_bid': approved_bid,
        'user_submission': user_submission,
    })


@login_required
def place_bid(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    # Prevent the task owner from bidding on their own task
    if task.client == request.user:
        messages.error(request, "You cannot bid on your own task.")
        return redirect('task_detail', task_id=task.id)

    # Only allow bidding on open tasks
    if task.status != 'open':
        messages.error(request, "This task is no longer accepting bids.")
        return redirect('task_detail', task_id=task.id)

    # One bid per worker
    if Bid.objects.filter(task=task, worker=request.user).exists():
        messages.warning(request, "You have already placed a bid on this task.")
        return redirect('task_detail', task_id=task.id)

    if request.method == 'POST':
        message = request.POST.get('message')
        estimated_days = request.POST.get('estimated_days')

        Bid.objects.create(
            task=task,
            worker=request.user,
            message=message,
            estimated_days=estimated_days
        )

        messages.success(request, "Your application has been submitted successfully.")
        return redirect('task_detail', task_id=task.id)

    return redirect('task_detail', task_id=task.id)


@login_required
def approve_bid(request, bid_id):
    bid = get_object_or_404(Bid, id=bid_id)

    # Only the task's client can approve
    if request.user != bid.task.client:
        messages.error(request, 'You are not authorised to do this.')
        return redirect('task_detail', task_id=bid.task.id)

    # Approve this bid, reject all others
    bid.task.bids.update(is_approved=False)
    bid.is_approved = True
    bid.save()
    bid.task.status = 'assigned'
    bid.task.save()

    messages.success(request, f' {bid.worker.username} has been selected for this task!')
    return redirect('task_detail', task_id=bid.task.id)


@login_required
def submit_work(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    approved_bid = task.bids.filter(worker=request.user, is_approved=True).first()

    if not approved_bid:
        messages.error(request, 'You are not assigned to this task.')
        return redirect('task_detail', task_id=task.id)

    if request.method == 'POST':
        file = request.FILES.get('file')
        notes = request.POST.get('notes', '')

        if not file:
            messages.error(request, 'Please attach a file.')
            return redirect('task_detail', task_id=task.id)

        WorkSubmission.objects.create(task=task, worker=request.user, file=file, notes=notes)
        task.status = 'completed'
        task.save()
        messages.success(request, ' Work submitted successfully! Payment will be processed after review.')
        return redirect('task_detail', task_id=task.id)

    return redirect('task_detail', task_id=task.id)


@login_required
def my_dashboard(request):
    posted_tasks = Task.objects.filter(client=request.user).order_by('-created_at')
    my_bids = Bid.objects.filter(worker=request.user).order_by('-created_at')
    return render(request, 'Sphere/dashboard.html', {
        'posted_tasks': posted_tasks,
        'my_bids': my_bids,
    })