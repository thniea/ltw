from django.contrib import admin
from .models import User, Branch, Service, Appointment, AppointmentService, AppointmentStaff, StaffSchedule, Review, Payment, LoyaltyPoints

admin.site.register([Branch, Service, Appointment, AppointmentService, AppointmentStaff,
                     StaffSchedule, Review, Payment, LoyaltyPoints])

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "username", "full_name", "role", "phone_number")
    list_filter  = ("role",)
from django.contrib import admin

# Register your models here.
