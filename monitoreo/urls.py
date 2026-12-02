from django.urls import path
from .views import TelemetriaAPIView, EstadoMapaAPIView, dashboard_view, emisor_view

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('emisor/', emisor_view, name='emisor'),
    path('api/telemetria/', TelemetriaAPIView.as_view(), name='api-telemetria'),
    path('api/estado/', EstadoMapaAPIView.as_view(), name='api-estado'),
]