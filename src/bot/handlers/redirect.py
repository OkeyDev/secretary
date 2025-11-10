from aiogram import F, Router, types
from asgiref.sync import sync_to_async

from core.services.channels import MessageInfo, TelegramChannelService

router = Router()


async def admin_chat_filter(m: types.Message, admin_chat_id: int):
    return m.chat.id == admin_chat_id


@router.message(F.chat.type == "private")
async def resend_to_admin(m: types.Message, telegram_service: TelegramChannelService):
    message_info = MessageInfo(str(m.message_id), "text", m.html_text, m.model_dump())
    await sync_to_async(telegram_service.add_incoming_message)(m.chat.id, message_info)


@router.message(admin_chat_filter)
async def resend_to_user(m: types.Message, telegram_service: TelegramChannelService):
    assert m.message_thread_id

    message_info = MessageInfo(str(m.message_id), "text", m.html_text, m.model_dump())
    await sync_to_async(telegram_service.add_outgoing_message)(
        m.message_thread_id, message_info
    )
