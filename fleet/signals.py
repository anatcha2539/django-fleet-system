from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import LocationLog, Vehicle
import json

@receiver(post_save, sender=LocationLog)
def send_location_update(sender, instance, created, **kwargs):
    """
    Signal handler (ตัวดักจับ) (เวอร์ชัน "อัปเกรด")
    เมื่อมี LocationLog "ใหม่" ถูกสร้าง (created)
    มันจะ "ค้นหา" (Find) คนขับ (Driver) ...
    ...แล้ว "ส่ง" (Send) ข้อมูลทั้งหมดไปที่ WebSocket (Frontend)
    """
    if created:
        print(f"Signal (Smart): New LocationLog created for {instance.vehicle.license_plate}")
        
        channel_layer = get_channel_layer()
        group_name = "tracking_group"
        try:
            vehicle = Vehicle.objects.select_related('driver').get(pk=instance.vehicle.id)

            driver_name = vehicle.driver.full_name if vehicle.driver else None
        
        except Vehicle.DoesNotExist:
            vehicle = instance.vehicle
            driver_name = None

        data_to_send = {
            'vehicle_id': vehicle.id,
            'display_name': vehicle.display_name,
            'license_plate': vehicle.license_plate,
            'driver_name': driver_name, 
            'latitude': float(instance.latitude),
            'longitude': float(instance.longitude),
            'speed': instance.speed,
            'bearing': instance.bearing,
            'timestamp': instance.timestamp.isoformat()
        }

        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "tracking.update",
                "message": data_to_send
            }
        )
        print(f"Broadcast (Smart) sent to group {group_name}")