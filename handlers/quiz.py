# handlers/quiz.py
from aiogram import types, F, Router
from aiogram.filters import Command
from keyboards import generate_options_keyboard
from quiz_data import quiz_data
from db import get_quiz_index, update_quiz_index, save_quiz_result, get_quiz_results

router = Router()


async def new_quiz(message):
    user_id = message.from_user.id
    await update_quiz_index(user_id, 0, 0)
    await get_question(message, user_id)


async def get_question(message, user_id):
    current_index, correct_count = await get_quiz_index(user_id)
    if current_index >= len(quiz_data):
        return

    question = quiz_data[current_index]
    kb = generate_options_keyboard(question['options'])
    await message.answer(question['question'], reply_markup=kb)


@router.message(F.text == "Начать игру")
@router.message(Command("quiz"))
async def cmd_quiz(message: types.Message):
    await message.answer("Давайте начнём квиз!")
    await new_quiz(message)


@router.callback_query(F.data.startswith("answer_"))
async def process_answer(callback: types.CallbackQuery):
    try:
        user_choice_index = int(callback.data.split("_", 1)[1])
    except (IndexError, ValueError):
        await callback.answer("Ошибка: неверный ответ.")
        return

    user_id = callback.from_user.id
    current_index, correct_count = await get_quiz_index(user_id)

    if current_index >= len(quiz_data):
        await callback.message.answer("Квиз уже завершён.")
        return

    options = quiz_data[current_index]['options']
    if user_choice_index >= len(options):
        await callback.message.answer("Ошибка: неверный вариант.")
        return

    user_choice = options[user_choice_index]
    correct_option = options[quiz_data[current_index]['correct_option']]

    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None
    )

    await callback.message.answer(f"🔹 Вы выбрали: {user_choice}")

    if user_choice == correct_option:
        await callback.message.answer("✅ Верно!")
        correct_count += 1
    else:
        await callback.message.answer(f"❌ Неправильно. Правильный ответ: {correct_option}")

    current_index += 1
    await update_quiz_index(user_id, current_index, correct_count)

    if current_index < len(quiz_data):
        await get_question(callback.message, user_id)
    else:
        total_questions = len(quiz_data)
        await save_quiz_result(user_id, correct_count, total_questions)
        await callback.message.answer(f"🎉 Квиз завершён!\nВаш результат: {correct_count} из {total_questions}")


@router.message(Command("stats"))
async def cmd_stats(message: types.Message):
    results = await get_quiz_results()
    if not results:
        await message.answer("📊 Пока никто не прошёл квиз.")
        return

    total_players = len(results)
    best_result = results[0]
    your_result = next((r for r in results if r[0] == message.from_user.id), None)

    response = (
        f"📊 **Статистика квиза**\n"
        f"👥 Всего прошли: {total_players} игроков\n"
        f"🏆 Лучший результат: {best_result[1]} из {best_result[2]}\n"
    )
    if your_result:
        response += f"📌 Ваш результат: {your_result[1]} из {your_result[2]}"

    await message.answer(response, parse_mode="Markdown")