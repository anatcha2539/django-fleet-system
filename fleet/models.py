from django.db import models
from django.urls import reverse

class Driver(models.Model):
    full_name = models.CharField(max_length=100)
    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.full_name
        
    def get_absolute_url(self):
        return reverse('fleet:driver-list')


class Vehicle(models.Model):
    display_name = models.CharField(max_length=100)
    license_plate = models.CharField(max_length=20, unique=True)

    driver = models.OneToOneField(
        Driver, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='vehicle' 
    )

    def __str__(self):
        return f"{self.display_name} ({self.license_plate})"

class LocationLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='location_logs')
    timestamp = models.DateTimeField(auto_now_add=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    speed = models.FloatField(default=0.0)
    bearing = models.FloatField(default=0.0) 

    class Meta:
        ordering = ['-timestamp'] 

    def __str__(self):
        return f"{self.vehicle.license_plate} @ {self.timestamp}"