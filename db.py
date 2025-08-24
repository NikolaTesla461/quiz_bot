# db.py
import aiosqlite
from config import DB_NAME


async def create_table():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS quiz_state (
                user_id INTEGER PRIMARY KEY,
                question_index INTEGER,
                correct_answers INTEGER DEFAULT 0
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS quiz_results (
                user_id INTEGER PRIMARY KEY,
                correct_answers INTEGER,
                total_questions INTEGER
            )
        ''')
        await db.commit()


async def get_quiz_index(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT question_index, correct_answers FROM quiz_state WHERE user_id = ?', (user_id,)) as cursor:
            result = await cursor.fetchone()
            return result if result else (0, 0)


async def update_quiz_index(user_id, index, correct_answers):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            INSERT OR REPLACE INTO quiz_state (user_id, question_index, correct_answers)
            VALUES (?, ?, ?)
        ''', (user_id, index, correct_answers))
        await db.commit()


async def save_quiz_result(user_id, correct_answers, total_questions):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            INSERT OR REPLACE INTO quiz_results (user_id, correct_answers, total_questions)
            VALUES (?, ?, ?)
        ''', (user_id, correct_answers, total_questions))
        await db.commit()


async def get_quiz_results():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('''
            SELECT user_id, correct_answers, total_questions FROM quiz_results
            ORDER BY correct_answers DESC
        ''') as cursor:
            return await cursor.fetchall()