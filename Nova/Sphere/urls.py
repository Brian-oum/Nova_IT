from django.urls import path
from django.views.generic.base import RedirectView
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Core pages
    path('', views.homepage, name='homepage'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('contact/', views.contact, name='contact'),
    path('events/', views.events, name='events'),

    # Event actions
    path('events/register/<int:event_id>/', views.register_event, name='register_event'),
    path('payment/<int:event_id>/', views.payment_instructions, name='payment_instructions'),
    path("pay/<int:event_id>/", views.pay_event, name="pay_event"),

    # Global verification page (user chooses event)
    path('event/<int:event_id>/verify/', views.verify_payment, name='verify_payment'),
    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    # ------------------------------------------------------------------
    # Solution pages — NOW LIVE at the "clean" URLs already baked into
    # every canonical tag, JSON-LD schema block, and sitemap.xml.
    # Keeping the same `name=` for each path means every {% url 'ussd' %}
    # style tag across the templates (nav, footer, "Related Solutions"
    # links) updates automatically — no template edits needed.
    # ------------------------------------------------------------------
    path('ict-consultancy/', views.IT_support, name='IT_support'),
    path('software-development/', views.software, name='software'),
    path('ussd-solutions/', views.ussd, name='ussd'),
    path('bulk-sms/', views.SMS, name='SMS'),
    path('short-codes/', views.shortcode, name='shortcode'),
    path('ai-machine-learning/', views.AI, name='AI'),
    path('iot-integration/', views.IOT, name='IOT'),

    # ------------------------------------------------------------------
    # 301 redirects from the OLD /solutions/... URLs.
    # These keep any existing inbound links / bookmarks / indexed pages
    # working, and pass their link equity through to the new URLs
    # instead of just going dead. Remove these only after Search Console
    # shows the old URLs have dropped out of the index (months, not
    # weeks) and no external sites still link to them.
    # ------------------------------------------------------------------
    path('solutions/it-support/', RedirectView.as_view(pattern_name='IT_support', permanent=True)),
    path('solutions/software-systems/', RedirectView.as_view(pattern_name='software', permanent=True)),
    path('solutions/ussd/', RedirectView.as_view(pattern_name='ussd', permanent=True)),
    path('solutions/SMS/', RedirectView.as_view(pattern_name='SMS', permanent=True)),
    path('solutions/shortcode/', RedirectView.as_view(pattern_name='shortcode', permanent=True)),
    path('solutions/AI/', RedirectView.as_view(pattern_name='AI', permanent=True)),
    path('solutions/IOT/', RedirectView.as_view(pattern_name='IOT', permanent=True)),

     #SWAS Tasks paths
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/post/', views.post_task, name='post_task'),
    path('paystack/verify/', views.verify_task_payment, name='paystack_verify'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>/bid/', views.place_bid, name='place_bid'),
    path('bid/<int:bid_id>/approve/', views.approve_bid, name='approve_bid'),
    path('tasks/<int:task_id>/submit/', views.submit_work, name='submit_work'),
    path("freelancer/<str:username>/", views.freelancer_profile, name="freelancer_profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path('dashboard/', views.my_dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='Sphere/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='homepage'), name='logout'),
]