from django import forms
from .models import Driver, Vehicle

class VehicleForm(forms.ModelForm):
    """
    นี่คือ "ฟอร์มที่ฉลาด" (ModelForm)
    มันจะ "แทนที่" การใช้ fields = [...] (แบบโง่) ใน views.py
    """

    class Meta:
        model = Vehicle
        fields = ['display_name', 'license_plate', 'driver']

    def __init__(self, *args, **kwargs):
        """
        (นี่คือ "ความฉลาด" ของฟอร์มนี้)
        เราจะ "แก้ไข" (Modify) Query ของช่อง 'driver'
        """
        super().__init__(*args, **kwargs)

        instance = kwargs.get('instance')

        unassigned_drivers = Driver.objects.filter(vehicle__isnull=True)

        self.fields['driver'].queryset = unassigned_drivers

        if instance and instance.driver:

            current_driver = Driver.objects.filter(pk=instance.driver.pk)

            self.fields['driver'].queryset = unassigned_drivers | current_driver

        self.fields['driver'].required = False
        self.fields['driver'].empty_label = "--- (ไม่มีคนขับ/ว่าง) ---"