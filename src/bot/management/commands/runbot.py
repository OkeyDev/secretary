from django.core.management.base import BaseCommand, CommandError

from bot.setup import run_bot
from secretary.settings import ADMIN_CHAT_ID, BOT_TOKEN


class Command(BaseCommand):
    def handle(self, *args, **options) -> str | None:
        run_bot(BOT_TOKEN, ADMIN_CHAT_ID)
