import uuid
from dataclasses import dataclass
from typing import Protocol

from core.models import Channel, Message, User


@dataclass
class MessageInfo:
    external_message_id: str
    content_type: str
    body: str
    raw_data: dict | None = None


class BotServiceProtocol(Protocol):
    def create_new_thread(self, user_id: int, full_name: str) -> int:
        raise NotImplementedError()

    def send_message_to_user(self, to_user_id: int, message_id: int):
        raise NotImplementedError()

    def send_message_to_admin(self, from_user_id: int, message_id: int, thread_id: int):
        raise NotImplementedError()


class ChannelService:
    def add_incoming_message(
        self,
        channel_id: uuid.UUID,
        info: MessageInfo,
        reply_to_id: int | None = None,
    ) -> Message:
        channel = Channel.objects.get(pk=channel_id)

        reply_to = None
        if reply_to_id:
            reply_to = Message.objects.get(pk=reply_to_id)

        return Message.objects.create(
            channel=channel,
            direction="in",
            content_type=info.content_type,
            body=info.body,
            raw_data=info.raw_data,
            external_message_id=info.external_message_id,
            reply_to=reply_to,
        )

    def add_outgoing_message(
        self,
        channel_id: uuid.UUID,
        info: MessageInfo,
        reply_to_id: int | None = None,
    ):
        channel = Channel.objects.get(pk=channel_id)

        reply_to = None
        if reply_to_id:
            reply_to = Message.objects.get(pk=reply_to_id)

        return Message.objects.create(
            channel=channel,
            direction="in",
            content_type=info.content_type,
            body=info.body,
            raw_data=info.raw_data,
            external_message_id=info.external_message_id,
            reply_to=reply_to,
        )


class TelegramChannelService:
    def __init__(
        self, channel_service: ChannelService, bot_service: BotServiceProtocol
    ) -> None:
        self.channel_service = channel_service
        self.bot_service = bot_service

    def register_user(self, user_id: int, full_name: str, username: str | None):
        try:
            user = User.objects.get(telegram_id=user_id)
        except User.DoesNotExist:
            user = User.objects.create(
                telegram_id=user_id, full_name=full_name, username=username
            )
        return user

    def add_incoming_message(
        self,
        user_id: int,
        message_info: MessageInfo,
        reply_to_message_id: int | None = None,
    ):
        user = User.objects.filter(telegram_id=user_id).first()
        if not user:
            raise Exception(
                "User is not registered. Please, use register_user() to add user to database"
            )

        channel = Channel.objects.filter(user=user).first()
        if channel is None:
            new_thread = self.bot_service.create_new_thread(
                user.telegram_id, user.full_name
            )
            channel = Channel.objects.create(
                user=user,
                channel_type="telegram",
                external_thread_id=new_thread,
                status="open",
            )

        reply_to_id = None
        if reply_to_message_id:
            reply_to_id = Message.objects.get(
                channel=channel, external_message_id=reply_to_message_id
            )
            reply_to_id = reply_to_id.id

        self.channel_service.add_incoming_message(channel.id, message_info, reply_to_id)
        # TODO: Переписать с использованием Event driven architecture
        self.bot_service.send_message_to_admin(
            user_id,
            int(message_info.external_message_id),
            thread_id=int(channel.external_thread_id),
        )

    def add_outgoing_message(
        self,
        source_thread_id: int,
        message_info: MessageInfo,
        reply_to_message_id: int | None = None,
    ):
        channel = Channel.objects.get(external_thread_id=source_thread_id)

        reply_to_id = None
        if reply_to_message_id:
            reply_to_id = Message.objects.get(
                channel=channel, external_message_id=reply_to_message_id
            )
            reply_to_id = reply_to_id.id

        self.channel_service.add_outgoing_message(channel.id, message_info, reply_to_id)
        self.bot_service.send_message_to_user(
            channel.user.telegram_id, int(message_info.external_message_id)
        )
