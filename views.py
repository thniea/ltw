from django.shortcuts import render
from django.utils import timezone
from .forms import (
    LoginForm, ContactForm, BookingForm, FeedbackForm,
    EmployeeForm, ServiceForm, ScheduleForm
)

def home(request):
    # dữ liệu giả cho thẻ dịch vụ
    featured_services = [
        {'name':'Manicure Basic','price':120000,'duration':45,'thumbnail_url':'/static/images/placeholder.png','slug':'manicure-basic','avg_rating':4},
        {'name':'Pedicure Spa','price':180000,'duration':60,'thumbnail_url':'/static/images/placeholder.png','slug':'pedicure-spa','avg_rating':5},
    ]
    return render(request, 'customer/home.html', {'featured_services': featured_services})

def login_view(request):
    form = LoginForm()
    return render(request, 'login.html', {'form': form})


def services(request):
    services = [
        {'name':'Manicure Basic','price':120000,'duration':45,'thumbnail_url':'/static/images/placeholder.png','slug':'manicure-basic','avg_rating':4},
        {'name':'Pedicure Spa','price':180000,'duration':60,'thumbnail_url':'/static/images/placeholder.png','slug':'pedicure-spa','avg_rating':5},
    ]
    return render(request, 'customer/services.html', {'services': services})

def service_detail(request, slug):
    service = {'name':'Manicure Basic','price':120000,'duration':45,
               'image_url':'/static/images/placeholder.png','avg_rating':4.5,
               'description':'Chăm sóc móng tay cơ bản.'}
    reviews = [{'user':'Lan','rating':5,'comment':'Rất ưng!','created_at':timezone.now()}]
    addons = [{'name':'Sơn gel','price':20000}, {'name':'Massage tay','price':30000}]
    return render(request, 'customer/service_details.html',
                  {'service': service, 'reviews': reviews, 'addons': addons})

def book_now(request):
    form = BookingForm()
    ctx = {
        'form': form,
        'services': [{'id':1,'name':'Manicure Basic','price':120000}],
        'branches': [{'id':1,'name':'Cơ sở 1','address':'Q.1'}],
        'staff': [{'id':1,'full_name':'Ngọc'}],
        'default_date': timezone.now().date().isoformat(),
        'min_date': timezone.now().date().isoformat(),
        'free_slots': [{'value':'09:00','label':'09:00'}, {'value':'10:00','label':'10:00'}]
    }
    return render(request, 'customer/book_now.html', ctx)


def payment(request, code):
    booking = {'code': code, 'start_at': timezone.now(), 'branch': {'name':'Cơ sở 1'},
               'payment_method':'ONLINE', 'payment_status':'UNPAID', 'payment_qr_url':'#'}
    return render(request, 'customer/payment.html', {'booking': booking})

def my_appointments(request):
    bookings = [{
        'service': {'name':'Manicure Basic'},
        'branch': {'name':'Cơ sở 1'},
        'start_at': timezone.now(),
        'status':'DONE',
        'has_review': False,
        'can_cancel': False,
        'id': 1,
    }]
    return render(request, 'customer/my_appointments.html', {'bookings': bookings})

def customer_feedback(request, booking_id):
    form = FeedbackForm()
    demo_booking = {'id': booking_id, 'code': f'BK{booking_id:04d}'}
    return render(request, 'customer/customer_feedback.html', {
        'form': form,
        'booking': demo_booking
    })

def customer_account(request):
    return render(request, 'customer/customer_account.html')
def contact(request):
    form = ContactForm()
    return render(request, 'customer/contact.html', {'form': form})




# Staff
def staff_dashboard(request):
    return render(request, 'staff/dashboard.html', {'metrics': {'today_count': 3}, 'today_bookings': []})

def staff_account(request):
    return render(request, 'staff/staff_account.html', {})

def staff_schedule(request):
    week_days = [timezone.now().date()]
    schedule = []
    return render(request, 'staff/staff_schedule.html', {'week_days':week_days, 'schedule':schedule})

def staff_appointments(request):
        appointments = [
            {
                "id": 1,
                "service_image_url": "/static/img/hot-1.jpg",
                "service_name": "Glitter Nails",
                "price": "$50",
                "customer_name": "Lan Linh",
                "phone": "0896210570",
                "branch_name": "CSI Branch",
                "time_display": "5:00 pm",
                "payment_status": "UNPAID",  # hoặc "PAID"
                "status": "CONFIRMED"
            },
            {
                "id": 2,
                "service_image_url": "/static/img/hot-2.jpg",
                "service_name": "Basic Manicure",
                "price": "$30",
                "customer_name": "Mai Anh",
                "phone": "0912458796",
                "branch_name": "Brand 1 - 97 Ngo Van So",
                "time_display": "7:00 pm",
                "payment_status": "PAID",
                "status": "DONE"
            }
        ]

        staff = {
            "display_name": "Hà Linh",
            "avatar_url": "/static/img/avatar-placeholder.png",
        }

        return render(request, "staff/appointments.html", {
            "appointments": appointments,
            "staff": staff,
        })

# Admin site
def admin_dashboard(request):
    return render(request, 'admin_site/dashboard.html', {'kpis': {'appt_today':5,'revenue_month':2500000,'new_feedback':2}})

def admin_service(request):
    form = ServiceForm()
    return render(request, 'admin_site/service.html', {
        'form': form,
        'services': []    # danh sách giả
    })


def admin_schedule(request):
    form = ScheduleForm()
    return render(request, 'admin_site/schedule.html', {
        'form': form,
        'staff': [], 'shifts': [], 'week_days': []  # dữ liệu giả để giữ layout
    })

def admin_feedback(request):
    return render(request, 'admin_site/feedback.html', {'feedback_list': []})

def admin_employee(request):
    form = EmployeeForm()
    return render(request, 'admin_site/employee.html', {
        'form': form,
        'employees': []   # danh sách giả để không vỡ layout
    })

