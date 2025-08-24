# handlers/start.py
from aiogram import types, F, Router
from keyboards import get_start_keyboard

router = Router()


@router.message(F.command == "start")
async def cmd_start(message: types.Message):
    await message.answer(
        "Добро пожаловать в квиз!",
        reply_markup=get_start_keyboard()
    )