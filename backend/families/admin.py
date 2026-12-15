from django.contrib import admin

from .models import Address, Guardian


admin.site.register(Guardian)
admin.site.register(Address)