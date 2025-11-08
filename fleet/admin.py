from django.contrib import admin

from .models import Vehicle, LocationLog, Driver 

admin.site.register(Driver)
admin.site.register(Vehicle)
admin.site.register(LocationLog)