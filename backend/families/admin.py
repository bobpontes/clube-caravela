from django.contrib import admin

from .models import (
    Address,
    Child,
    ChildGuardian,
    Family,
    FamilyGuardian,
    Guardian,
)


admin.site.register(Guardian)
admin.site.register(Address)
admin.site.register(Family)
admin.site.register(FamilyGuardian)
admin.site.register(Child)
admin.site.register(ChildGuardian)