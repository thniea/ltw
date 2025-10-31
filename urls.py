from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    # customer
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('services/', views.services, name='services'),
    path('services/<slug:slug>/', views.service_detail, name='service_detail'),
    path('book/', views.book_now, name='book'),
    path('payment/<str:code>/', views.payment, name='payment'),
    path('my-appointments/', views.my_appointments, name='my_appointments'),
    path('feedback/<int:booking_id>/', views.customer_feedback, name='customer_feedback'),
    path('account/', views.customer_account, name='customer_account'),
    path('contact/', views.contact, name='contact'),

    # staff
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/account/', views.staff_account, name='staff_account'),
    path('staff/schedule/', views.staff_schedule, name='staff_schedule'),
    path('staff/appointments/', views.staff_appointments, name='staff_appointments'),

    # admin site (tránh trùng với django.contrib.admin)
    path('backoffice/', views.admin_dashboard, name='admin_dashboard'),
    path('backoffice/services/', views.admin_service, name='admin_service'),
    path('backoffice/schedule/', views.admin_schedule, name='admin_schedule'),
    path('backoffice/feedback/', views.admin_feedback, name='admin_feedback'),
    path('backoffice/employees/', views.admin_employee, name='admin_employee'),
]
