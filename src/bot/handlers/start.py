from contextlib import suppress

from aiogram import F, Router, types
from aiogram.filters import CommandStart
from asgiref.sync import sync_to_async

from core.services.channels import TelegramChannelService

router = Router()


@router.message(CommandStart(), F.chat.type == "private")
async def start_message(m: types.Message, telegram_service: TelegramChannelService):
    assert m.from_user
    await sync_to_async(telegram_service.register_user)(
        m.from_user.id, m.from_user.full_name, m.from_user.username
    )
    await m.answer("Hello")
