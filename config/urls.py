"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token
from scheduling.views import (
    PatientAppointmentListCreate, PatientAppointmentDetail,
    DoctorAppointmentList,
    StaffAppointmentList, StaffAppointmentModerate
)

urlpatterns = [
    path("admin/", admin.site.urls),
    # DRF session login/logout (for browsable API / SessionAuth)
    path("api-auth/", include("rest_framework.urls")),

    # Patients: TokenAuth
    path("api/auth/patient/token/", obtain_auth_token),  # POST username & password -> token
    path("api/patient/appointments/", PatientAppointmentListCreate.as_view()),
    path("api/patient/appointments/<int:pk>/", PatientAppointmentDetail.as_view()),

    # Doctors (SessionAuth)
    path("api/doctor/appointments/", DoctorAppointmentList.as_view()),

    # Staff/Admins (SessionAuth)
    path("api/staff/appointments/", StaffAppointmentList.as_view()),
    path("api/staff/appointments/<int:pk>/moderate/", StaffAppointmentModerate.as_view()),
]

