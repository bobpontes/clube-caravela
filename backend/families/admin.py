from django.contrib import admin

from .models import Address, Family, Guardian


admin.site.register(Guardian)
admin.site.register(Address)
admin.site.register(Family)