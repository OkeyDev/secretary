import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "secretary.settings")


if __name__ == "__main__":
    django.setup()
    from bot.setup import run_bot
    from secretary.settings import ADMIN_CHAT_ID, BOT_TOKEN

    run_bot(BOT_TOKEN, ADMIN_CHAT_ID)
