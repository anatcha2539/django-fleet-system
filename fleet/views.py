from django.shortcuts import render
from django.http import HttpResponseBadRequest, JsonResponse
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from .models import Vehicle, LocationLog, Driver
from django.utils import timezone
from datetime import timedelta
from django.db.models import OuterRef, Subquery, F
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.csrf import csrf_exempt
import json
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
from .form import VehicleForm


class DashboardView(TemplateView):
    template_name = 'fleet/dashboard.html'

dashboard_view = DashboardView.as_view()

def all_vehicles_api(request):
    """
    API สำหรับดึงสถานะและตำแหน่งล่าสุดของรถทุกคัน (GET)
    (อัปเกรด: "เพิ่ม" ชื่อคนขับ (Driver's Name) เข้าไป)
    """
    latest_log = LocationLog.objects.filter(
        vehicle=OuterRef('pk')
    ).order_by('-timestamp')
    vehicles = Vehicle.objects.select_related('driver').annotate(
        last_lat=Subquery(latest_log.values('latitude')[:1]),
        last_lon=Subquery(latest_log.values('longitude')[:1]),
        last_speed=Subquery(latest_log.values('speed')[:1]),
        last_bearing=Subquery(latest_log.values('bearing')[:1]),
        last_timestamp=Subquery(latest_log.values('timestamp')[:1]),
    ).values(
        'id', 
        'display_name', 
        'license_plate',
        driver_name=F('driver__full_name'),       
        latitude=F('last_lat'), 
        longitude=F('last_lon'),
        speed=F('last_speed'),
        bearing=F('last_bearing'),
        timestamp=F('last_timestamp')
    )
    data = []
    for v in vehicles:
        if v['latitude'] is not None:
            data.append({
                'id': v['id'],
                'display_name': v['display_name'],
                'license_plate': v['license_plate'],
                'driver_name': v['driver_name'],
                'last_location': {
                    'latitude': v['latitude'],
                    'longitude': v['longitude'],
                    'speed': v['speed'],
                    'bearing': v['bearing'],
                    'timestamp': v['timestamp']
                }
            })

    return JsonResponse(data, safe=False)

def vehicle_route_api(request, vehicle_id):
    """
    API สำหรับดึงข้อมูลเส้นทางย้อนหลังของรถ 1 คัน
    """
    yesterday = timezone.now() - timedelta(days=1)
    
    logs = LocationLog.objects.filter(
        vehicle_id=vehicle_id,
        timestamp__gte=yesterday
    ).order_by('timestamp').values('latitude', 'longitude', 'timestamp')
    
    return JsonResponse(list(logs), safe=False)
from .models import Vehicle, LocationLog, Driver
from django.urls import reverse_lazy
from .form import VehicleForm
class VehicleListView(LoginRequiredMixin, ListView):
    template_name = 'fleet/vehicle_list.html'
    context_object_name = 'vehicles'
    def get_queryset(self):
        latest_log = LocationLog.objects.filter(
            vehicle=OuterRef('pk')
        ).order_by('-timestamp')
        queryset = Vehicle.objects.select_related('driver').annotate(
            last_speed=Subquery(latest_log.values('speed')[:1]),
            last_timestamp=Subquery(latest_log.values('timestamp')[:1]),
            last_lat=Subquery(latest_log.values('latitude')[:1]),
            last_lon=Subquery(latest_log.values('longitude')[:1])
        ).order_by('display_name')
        
        return queryset
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        geolocator = Nominatim(user_agent="my_fleet_app_v1")
        for vehicle in context['vehicles']:
            vehicle.address = "N/A" 
            if vehicle.last_lat and vehicle.last_lon:
                try:
                    location = geolocator.reverse(
                        (vehicle.last_lat, vehicle.last_lon), 
                        language='en',
                        timeout=5
                    )
                    if location and location.address:
                        vehicle.address = location.raw.get('display_name', 'Address not found')
                except (GeocoderTimedOut, GeocoderUnavailable):
                    vehicle.address = "API Timeout (Try Refresh)"
                except Exception as e:
                    vehicle.address = "API Error"
        return context
class VehicleCreateView(LoginRequiredMixin, CreateView):
    model = Vehicle
    template_name = 'fleet/vehicle_form.html'
    form_class = VehicleForm   
    success_url = reverse_lazy('fleet:vehicle-list')
class VehicleUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicle
    template_name = 'fleet/vehicle_form.html'
    form_class = VehicleForm

    success_url = reverse_lazy('fleet:vehicle-list')
class VehicleDeleteView(LoginRequiredMixin, DeleteView):
    model = Vehicle
    template_name = 'fleet/vehicle_confirm_delete.html'

    success_url = reverse_lazy('fleet:vehicle-list')

@csrf_exempt
def log_gps_data(request):
    if request.method != 'POST':
        return HttpResponseBadRequest("Method Not Allowed")
    
    try:
        data = json.loads(request.body)
        plate = data.get('license_plate')

        if not plate:
            return JsonResponse({"status": "error", "message": "License plate is required"}, status=400)
        
        vehicle = Vehicle.objects.get(license_plate=plate)

        log = LocationLog.objects.create(
            vehicle=vehicle,
            latitude=data.get('latitude', 0.0),
            longitude=data.get('longitude', 0.0),
            speed=data.get('speed', 0.0),
            bearing=data.get('bearing', 0.0)
        )
        
        return JsonResponse({"status": "success", "log_id": log.id}, status=201)
    
    except Vehicle.DoesNotExist:
        return JsonResponse({"status": "error", "message": f"Vehicle '{plate}' not found"}, status=404)
    
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)
    
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
class DriverListView(LoginRequiredMixin, ListView):
    model = Driver
    template_name = 'fleet/driver_list.html'
    context_object_name = 'drivers'
    ordering = ['full_name']
class DriverCreateView(LoginRequiredMixin, CreateView):
    model = Driver
    template_name = 'fleet/driver_form.html'
    fields = ['full_name', 'employee_id', 'phone_number']
class DriverUpdateView(LoginRequiredMixin, UpdateView):
    model = Driver
    template_name = 'fleet/driver_form.html'
    fields = ['full_name', 'employee_id', 'phone_number']
class DriverDeleteView(LoginRequiredMixin, DeleteView):
    model = Driver
    template_name = 'fleet/driver_confirm_delete.html'
    success_url = reverse_lazy('fleet:driver-list')