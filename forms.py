# main/forms.py
from datetime import date
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UsernameField
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import (
    User, Branch, Service, Appointment, StaffSchedule
)

# --------- helpers ----------
def _add_bs_classes(fields, *, input_cls="form-control", select_cls="form-select"):
    for name, f in fields.items():
        w = f.widget
        if isinstance(w, (forms.Select, forms.SelectMultiple)):
            w.attrs.setdefault("class", select_cls)
        elif isinstance(w, (forms.CheckboxInput, forms.ClearableFileInput)):
            # giữ nguyên
            pass
        else:
            w.attrs.setdefault("class", input_cls)


# =========================================
# 1) LoginForm (email/username + password)
# =========================================
class LoginForm(forms.Form):
    username = UsernameField(
        label=_("Email or Username"),
        widget=forms.TextInput(attrs={"autofocus": True, "placeholder": _("Email or Username")})
    )
    password = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(attrs={"placeholder": _("Password")})
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request", None)
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)

    def clean(self):
        cleaned = super().clean()
        username_or_email = cleaned.get("username")
        password = cleaned.get("password")
        if username_or_email and password:
            # Cho phép đăng nhập bằng email hoặc username
            user = authenticate(self.request, username=username_or_email, password=password)
            if not user:
                try:
                    u = User.objects.get(email__iexact=username_or_email)
                except User.DoesNotExist:
                    u = None
                if u:
                    user = authenticate(self.request, username=u.username, password=password)

            if user is None:
                raise ValidationError(_("Invalid credentials."))

            self.user = user
        return cleaned


# =========================================
# 2) ContactForm (tĩnh, gửi mail / lưu DB tùy bạn)
# =========================================
class ContactForm(forms.Form):
    name = forms.CharField(max_length=120, label=_("Full name"))
    phone = forms.CharField(max_length=20, label=_("Phone number"))
    email = forms.EmailField(label=_("Email (optional)"), required=False)
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 5}), label=_("Content"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)


# =========================================
# 3) BookingForm (đặt lịch)
#  - chọn chi nhánh, nhiều dịch vụ, (tuỳ chọn) nhân viên, ngày, giờ
# =========================================
class BookingForm(forms.Form):
    branch = forms.ModelChoiceField(queryset=Branch.objects.all(), label=_("Branch"))
    services = forms.ModelMultipleChoiceField(
        queryset=Service.objects.all(),
        label=_("Services"),
        widget=forms.SelectMultiple(attrs={"size": 6})
    )
    staff = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.STAFF),
        label=_("Staff (optional)"),
        required=False
    )
    date = forms.DateField(label=_("Date"), widget=forms.DateInput(attrs={"type": "date"}))
    time = forms.TimeField(label=_("Time"), widget=forms.TimeInput(attrs={"type": "time"}))

    # Nếu bạn có "add-ons" riêng thì thêm trường ở đây:
    # addons = forms.ModelMultipleChoiceField(queryset=AddOn.objects.all(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)
        # đặt min ngày là hôm nay
        self.fields["date"].widget.attrs["min"] = date.today().isoformat()

    def clean(self):
        cleaned = super().clean()
        # Bạn có thể bổ sung validate staff rảnh, branch khớp ca… tại đây.
        return cleaned


# =========================================
# 4) FeedbackForm (khách gửi đánh giá)
#  - theo yêu cầu: product_rating, service_rating, comment, photo/video
#  - dùng Form thường để linh hoạt, bạn có thể map sang model Review/Feedback trong view
# =========================================
class FeedbackForm(forms.Form):
    product_rating = forms.IntegerField(min_value=0, max_value=5, initial=0)
    service_rating = forms.IntegerField(min_value=0, max_value=5, initial=0)
    comment = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}), required=False)
    photo_1 = forms.ImageField(required=False)
    photo_2 = forms.FileField(required=False)  # ảnh/video

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)

    def clean(self):
        cleaned = super().clean()
        # Nếu muốn bắt buộc ít nhất 1 ảnh/video: bật đoạn sau:
        # if not cleaned.get("photo_1") and not cleaned.get("photo_2"):
        #     raise ValidationError(_("Please attach at least one photo or video."))
        return cleaned


# =========================================
# 5) EmployeeForm (tạo/sửa nhân viên)
#  - dùng ModelForm của User
#  - hỗ trợ đặt/đổi mật khẩu an toàn
# =========================================
class EmployeeForm(forms.ModelForm):
    password = forms.CharField(
        label=_("Password"),
        required=False,
        widget=forms.PasswordInput(render_value=False)
    )

    class Meta:
        model = User
        fields = ["username", "full_name", "email", "phone_number", "address", "password"]
        widgets = {
            "username": forms.TextInput(attrs={"autocomplete": "off"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)
        # Role luôn là STAFF
        self.instance.role = User.Role.STAFF

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STAFF
        pwd = self.cleaned_data.get("password")
        if pwd:
            user.set_password(pwd)
        if commit:
            user.save()
        return user


# =========================================
# 6) ServiceForm (tạo/sửa dịch vụ)
# =========================================
class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ["service_name", "description", "price", "image_url"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bs_classes(self.fields)


# =========================================
# 7) ScheduleForm (tạo/điều chỉnh ca làm)
# =========================================
class ScheduleForm(forms.ModelForm):
    class Meta:
        model = StaffSchedule
        fields = ["staff", "branch", "work_date", "shift", "status"]
        widgets = {
            "work_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Chỉ cho chọn staff có role STAFF
        self.fields["staff"].queryset = User.objects.filter(role=User.Role.STAFF)
        _add_bs_classes(self.fields)

    def clean_work_date(self):
        d = self.cleaned_data["work_date"]
        # Ví dụ: không cho set lịch quá khứ
        if d < date.today():
            raise ValidationError(_("Work date cannot be in the past."))
        return d
