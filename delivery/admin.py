from django.contrib import admin

# Register your models here.
from .models import Item, Restaurant, User

admin.site.register(User)
admin.site.register(Restaurant)
admin.site.register(Item)
