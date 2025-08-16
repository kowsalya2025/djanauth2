from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, views, status
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from .models import Appointment
from .serializers import (
    AppointmentCreateSerializer, AppointmentReadSerializer, StaffDecisionSerializer
)
from .permissions import IsOwnerOrStaff, IsDoctorStaff

# ---------- Patient endpoints (TokenAuth) ----------
class PatientAppointmentListCreate(generics.ListCreateAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = AppointmentReadSerializer

    def get_queryset(self):
        return Appointment.objects.filter(patient=self.request.user)

    def get_serializer_class(self):
        return AppointmentCreateSerializer if self.request.method == "POST" else AppointmentReadSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

class PatientAppointmentDetail(generics.RetrieveAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsOwnerOrStaff]
    queryset = Appointment.objects.all()
    serializer_class = AppointmentReadSerializer

# ---------- Doctor endpoints (SessionAuth) ----------
class DoctorAppointmentList(generics.ListAPIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsDoctorStaff]
    serializer_class = AppointmentReadSerializer

    def get_queryset(self):
        return Appointment.objects.filter(doctor=self.request.user.doctor_profile)

# ---------- Staff/Admin endpoints (SessionAuth) ----------
class StaffAppointmentList(generics.ListAPIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsAdminUser]  # is_staff
    serializer_class = AppointmentReadSerializer

    def get_queryset(self):
        qs = Appointment.objects.all()
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(status=status_param.upper())
        return qs

class StaffAppointmentModerate(views.APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsAdminUser]  # is_staff

    def post(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        ser = StaffDecisionSerializer(data=request.data, context={"appointment": appt})
        ser.is_valid(raise_exception=True)
        action = ser.validated_data["action"]
        appt.status = "APPROVED" if action == "approve" else "REJECTED"
        appt.approved_by = request.user
        appt.save()
        return Response(AppointmentReadSerializer(appt).data, status=status.HTTP_200_OK)

