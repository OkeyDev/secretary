from django.contrib import admin

from bot.models import Channel, Message, User

admin.site.register(User)
admin.site.register(Channel)
admin.site.register(Message)
