from django.apps import AppConfig

is_bot_runned = False


class BotConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "bot"
