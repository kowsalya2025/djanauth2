from django.db import models
from django.contrib.auth.models import User

class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="doctor_profile")
    specialization = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"

