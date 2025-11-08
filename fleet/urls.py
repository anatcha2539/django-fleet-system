from django.urls import path 
from .views import (
    dashboard_view,
    all_vehicles_api,
    vehicle_route_api,
    VehicleListView,
    VehicleCreateView,
    VehicleUpdateView,
    VehicleDeleteView,
    log_gps_data,
    DriverListView,
    DriverCreateView,
    DriverUpdateView,
    DriverDeleteView
)
app_name = 'fleet'

urlpatterns = [
    path('dashboard/', dashboard_view, name='dashboard'),
    path('api/all-vehicles/', all_vehicles_api, name='all_vehicles_api'),
    path('api/vehicle-route/<int:vehicle_id>/', vehicle_route_api, name='vehicle_route_api'),
    path('vehicles/', VehicleListView.as_view(), name='vehicle-list'),
    path('vehicles/add/', VehicleCreateView.as_view(), name='vehicle-add'),   
    path('vehicles/<int:pk>/edit/', VehicleUpdateView.as_view(), name='vehicle-update'),
    path('vehicles/<int:pk>/delete/', VehicleDeleteView.as_view(), name='vehicle-delete'),
    path('api/log/', log_gps_data, name='log-gps-date'),
    path('drivers/', DriverListView.as_view(), name='driver-list'),
    path('drivers/add/', DriverCreateView.as_view(), name='driver-add'),
    path('drivers/<int:pk>/edit/', DriverUpdateView.as_view(), name='driver-update'),
    path('drivers/<int:pk>/delete/', DriverDeleteView.as_view(), name='driver-delete'),
]