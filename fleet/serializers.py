from rest_framework import serializers
from .models import GPSLog, Vehicle
import math 

def calculate_bearing(lat1, lon1, lat2, lon2):
    """
    คำนวณทิศทาง (bearing) จากจุด 1 ไปยัง จุด 2 (หน่วยเป็นองศา)
    """
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dLon = lon2 - lon1
    x = math.sin(dLon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - (math.sin(lat1) * math.cos(lat2) * math.cos(dLon))

    initial_bearing = math.atan2(x, y)

    initial_bearing = math.degrees(initial_bearing)
    bearing = (initial_bearing + 360) % 360

    return bearing

class GPSLogSerializer(serializers.ModelSerializer):
    license_plate = serializers.CharField(write_only=True)

    class Meta:
        model = GPSLog
        fields = ('license_plate', 'latitude', 'longitude', 'speed')

    def create(self, validated_data):
        plate = validated_data.pop('license_plate')
        try:
            vehicle = Vehicle.objects.get(license_plate=plate)
        except Vehicle.DoesNotExist:
            raise serializers.ValidationError(f"Vehicle with license plate '{plate}' not found.")
        log = GPSLog.objects.create(vehicle=vehicle, **validated_data)
        return log

class RouteLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = GPSLog
        fields = ('latitude', 'longitude')

class VehicleStatusSerializer(serializers.ModelSerializer):
    last_location = serializers.SerializerMethodField()

    class Meta:
        model = Vehicle
        fields = ('id', 'display_name', 'license_plate', 'last_location')

    def get_last_location(self, obj):
        logs = GPSLog.objects.filter(vehicle=obj).order_by('-timestamp')[:2]

        if not logs:
            return None
        last_log = logs[0]
        data = {
            'latitude': float(last_log.latitude),
            'longitude': float(last_log.longitude),
            'timestamp': last_log.timestamp.isoformat(),
            'speed': last_log.speed,
            'bearing': 0
        }

        if len(logs) == 2:
            prev_log = logs[1]
            data['bearing'] = calculate_bearing(
                float(prev_log.latitude), float(prev_log.longitude),
                float(last_log.latitude), float(last_log.longitude)
            )

        return data