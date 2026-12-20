from aiogram import Router
from aiogram.types import Message

other_router = Router()


# Этот хэндлер будет реагировать на любые сообщения пользователя,
# не предусмотренные логикой работы бота
@other_router.message()
async def send_echo(message: Message):
    if message.text:
        await message.answer(f"Это эхо! {message.text}")
    else:
        await message.answer("Это эхо! Но пока я умею повторять только текст.")
