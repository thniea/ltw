from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


# ========= Core / Users =========

class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        STAFF     = "STAFF", "Staff"
        ADMIN     = "ADMIN", "Admin"

    # username, password, email… có sẵn từ AbstractUser
    full_name     = models.CharField(max_length=120, blank=True)
    phone_number  = models.CharField(max_length=20, blank=True)
    address       = models.CharField(max_length=255, blank=True)
    role          = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    def __str__(self):
        return self.full_name or self.username


# ========= Catalog =========

class Branch(models.Model):
    name    = models.CharField(max_length=120)
    address = models.CharField(max_length=255)
    phone   = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Service(models.Model):
    service_name = models.CharField(max_length=150)
    description  = models.TextField(blank=True)
    price        = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    image_url    = models.URLField(blank=True)  # nếu muốn upload file: ImageField(upload_to='services/')

    def __str__(self):
        return self.service_name


# ========= Booking / Operations =========

class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING   = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        DONE      = "DONE", "Done"
        CANCELED  = "CANCELED", "Canceled"
    customer       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    branch         = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="appointments")
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status         = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    total_price    = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # Services & Staff (many-to-many qua bảng trung gian)
    services = models.ManyToManyField(Service, through="AppointmentService", related_name="appointment_items")
    staff    = models.ManyToManyField(settings.AUTH_USER_MODEL, through="AppointmentStaff", related_name="staff_appointments")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["appointment_date"]),
            models.Index(fields=["status"]),
        ]
        ordering = ["-appointment_date", "-appointment_time"]

    def __str__(self):
        return f"Appt#{self.pk} - {self.customer} @ {self.branch} {self.appointment_date} {self.appointment_time}"


class AppointmentService(models.Model):
    """Bảng nối Appointment - Service (có đơn giá/SL để tính tổng)."""
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="service_lines")
    service     = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="service_lines")
    quantity    = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price  = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        unique_together = ("appointment", "service")

    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.service} x{self.quantity} for {self.appointment_id}"


class AppointmentStaff(models.Model):
    """Bảng nối Appointment - Staff."""
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="staff_lines")
    staff       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="assigned_lines")

    class Meta:
        unique_together = ("appointment", "staff")

    def __str__(self):
        return f"{self.staff} on {self.appointment_id}"


class StaffSchedule(models.Model):
    class Shift(models.TextChoices):
        MORNING   = "MORNING", "Morning"
        AFTERNOON = "AFTERNOON", "Afternoon"
        EVENING   = "EVENING", "Evening"

    class Status(models.TextChoices):
        OPEN      = "OPEN", "Open"
        ASSIGNED  = "ASSIGNED", "Assigned"
        OFF       = "OFF", "Off"

    staff      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={"role": User.Role.STAFF})
    work_date  = models.DateField()
    shift      = models.CharField(max_length=20, choices=Shift.choices)
    status     = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    branch     = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="staff_schedules")
    created_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_schedules")

    class Meta:
        unique_together = ("staff", "work_date", "shift")
        ordering = ["-work_date"]

    def __str__(self):
        return f"{self.staff} {self.work_date} {self.shift}"


# ========= Reviews =========

class Review(models.Model):
    class Status(models.TextChoices):
        PUBLISHED = "PUBLISHED", "Published"
        HIDDEN    = "HIDDEN", "Hidden"
        PENDING   = "PENDING", "Pending"

    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="reviews")
    customer    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    service     = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviews")
    review_date = models.DateField(auto_now_add=True)
    comment     = models.TextField(blank=True)
    rating      = models.DecimalField(max_digits=2, decimal_places=1, validators=[MinValueValidator(0), MaxValueValidator(5)])
    status      = models.CharField(max_length=20, choices=Status.choices, default=Status.PUBLISHED)
    image_url   = models.URLField(blank=True)  # hoặc ImageField(upload_to='reviews/')

    class Meta:
        ordering = ["-review_date"]

    def __str__(self):
        return f"Review#{self.pk} {self.rating} by {self.customer}"


# ========= Payments =========

class Payment(models.Model):
    class Method(models.TextChoices):
        CASH    = "CASH", "Cash"
        CARD    = "CARD", "Card"
        ONLINE  = "ONLINE", "Online"

    class Status(models.TextChoices):
        UNPAID   = "UNPAID", "Unpaid"
        PAID     = "PAID", "Paid"
        REFUNDED = "REFUNDED", "Refunded"

    appointment   = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="payments")
    payment_date  = models.DateTimeField(auto_now_add=True)
    amount        = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    method        = models.CharField(max_length=20, choices=Method.choices)
    status        = models.CharField(max_length=20, choices=Status.choices, default=Status.UNPAID)
    amount_paid   = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    change_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ["-payment_date"]

    def __str__(self):
        return f"Payment#{self.pk} {self.method} {self.amount} for Appt#{self.appointment_id}"


# ========= Loyalty =========

class LoyaltyPoints(models.Model):
    customer       = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="loyalty")
    last_updated   = models.DateTimeField(auto_now=True)
    current_points = models.IntegerField(default=0)
    points_used    = models.IntegerField(default=0)
    points_earned  = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.customer} - {self.current_points} pts"
from django.db import models

# Create your models here.
