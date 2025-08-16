from rest_framework import serializers
from django.utils import timezone
from .models import Appointment
from accounts.models import DoctorProfile

class DoctorSlimSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    class Meta:
        model = DoctorProfile
        fields = ("id", "specialization", "name")
    def get_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

class AppointmentCreateSerializer(serializers.ModelSerializer):
    # patient is inferred from request.user (Token patient)
    class Meta:
        model = Appointment
        fields = ("doctor", "scheduled_for", "reason")

    def validate_scheduled_for(self, value):
        # must be in the future
        if value <= timezone.now():
            raise serializers.ValidationError("Appointment time must be in the future.")
        return value

    def validate(self, data):
        # prevent double-booking same doctor, same datetime (simple demo)
        if Appointment.objects.filter(doctor=data["doctor"], scheduled_for=data["scheduled_for"]).exists():
            raise serializers.ValidationError("This slot is already booked for the selected doctor.")
        return data

    def create(self, validated_data):
        return Appointment.objects.create(patient=self.context["request"].user, **validated_data)

class AppointmentReadSerializer(serializers.ModelSerializer):
    doctor = DoctorSlimSerializer()
    patient_username = serializers.CharField(source="patient.username", read_only=True)

    class Meta:
        model = Appointment
        fields = ("id", "patient_username", "doctor", "scheduled_for", "reason", "status", "approved_by", "created_at")

class StaffDecisionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject"])
    note = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        appt = self.context["appointment"]
        if appt.status not in ("PENDING",):
            raise serializers.ValidationError("Only PENDING appointments can be approved/rejected.")
        return data
