from aiogram import Bot, Dispatcher
from asgiref.sync import async_to_sync

from core.services.channels import (
    BotServiceProtocol,
    ChannelService,
    TelegramChannelService,
)

from .handlers import router


class BotService(BotServiceProtocol):
    def __init__(self, bot: Bot, admin_chat: int) -> None:
        self.bot = bot
        self.admin_chat = admin_chat

    def create_new_thread(self, user_id: int, full_name: str) -> int:
        topic = async_to_sync(self.bot.create_forum_topic)(
            self.admin_chat, f"{full_name} ({user_id})"
        )
        return topic.message_thread_id

    def send_message_to_admin(self, from_user_id: int, message_id: int, thread_id: int):
        async_to_sync(self.bot.copy_message)(
            self.admin_chat, from_user_id, message_id, message_thread_id=thread_id
        )

    def send_message_to_user(self, to_user_id: int, message_id: int):
        async_to_sync(self.bot.copy_message)(to_user_id, self.admin_chat, message_id)


def run_bot(token: str, admin_chat_id: int):
    bot = Bot(token)
    telegram_service = TelegramChannelService(
        ChannelService(), BotService(bot, admin_chat_id)
    )
    dispatcher = Dispatcher()
    dispatcher["telegram_service"] = telegram_service
    dispatcher["admin_chat_id"] = admin_chat_id
    dispatcher.include_router(router)

    dispatcher.run_polling(bot)
