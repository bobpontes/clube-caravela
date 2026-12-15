from django.contrib import admin

from .models import Address, Family, FamilyGuardian, Guardian


admin.site.register(Guardian)
admin.site.register(Address)
admin.site.register(Family)
admin.site.register(FamilyGuardian)