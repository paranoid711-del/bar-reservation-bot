import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

# 🛑 ЗАМЕНИ НА СВОИ ДАННЫЕ
BOT_TOKEN = "7664315905:AAHAyuHhwLP91OP_ptAJ2UE28O1je_EfkZk"
ADMIN_ID = 962545958  # Твой Telegram ID, куда будут приходить брони

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

# 📋 Состояния для опроса (FSM)
class BookingState(StatesGroup):
    name = State()
    phone = State()
    date_time = State()
    guests = State()

# 🚀 Старт
@dp.message(F.text == "/start")
async def cmd_start(message: Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🍸 Забронировать столик")]],
        resize_keyboard=True
    )
    await message.answer(f"Привет, {message.from_user.first_name}! Рады видеть тебя. Нажми кнопку ниже, чтобы оформить бронь. 👇", reply_markup=kb)

# ✍️ Начало бронирования
@dp.message(F.text == "🍸 Забронировать столик")
async def start_booking(message: Message, state: FSMContext):
    await state.set_state(BookingState.name)
    await message.answer("Как к тебе обращаться? Введи имя:", reply_markup=ReplyKeyboardRemove())

# 📞 Получаем имя -> просим телефон
@dp.message(BookingState.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(BookingState.phone)
    # Кнопка для быстрой отправки контакта
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Поделиться контактом", request_contact=True)]],
        resize_keyboard=True
    )
    await message.answer("Отлично! Теперь отправь свой номер телефона или введи его вручную:", reply_markup=kb)

# 📅 Получаем телефон -> просим дату и время
@dp.message(BookingState.phone)
async def process_phone(message: Message, state: FSMContext):
    # Проверяем, прислал ли пользователь контакт кнопкой или текстом
    phone = message.contact.phone_number if message.contact else message.text
    await state.update_data(phone=phone)
    await state.set_state(BookingState.date_time)
    await message.answer("На какой день и время планируешь визит? (Например: Сегодня в 20:00 или Суббота 19:30)", reply_markup=ReplyKeyboardRemove())

# 👥 Получаем дату -> просим количество гостей
@dp.message(BookingState.date_time)
async def process_date(message: Message, state: FSMContext):
    await state.update_data(date_time=message.text)
    await state.set_state(BookingState.guests)
    await message.answer("Сколько человек будет за столиком?")

# 🎉 Финал: сохраняем, отправляем админу, подтверждаем юзеру
@dp.message(BookingState.guests)
async def process_guests(message: Message, state: FSMContext):
    await state.update_data(guests=message.text)
    user_data = await state.get_data()
    await state.clear()  # Сбрасываем состояние

    # Текст для гостя
    await message.answer(f"✨ Спасибо! Заявка принята.\n\n"
                         f"📋 Твои данные:\n"
                         f"• Имя: {user_data['name']}\n"
                         f"• Дата/Время: {user_data['date_time']}\n"
                         f"• Гостей: {user_data['guests']}\n\n"
                         f"Мы свяжемся с тобой для подтверждения! 🥂")

    # Уведомление менеджеру бара
    admin_text = (f"🔔 NEW БРОНЬ!\n\n"
                  f"👤 Гость: {user_data['name']}\n"
                  f"📞 Тел: {user_data['phone']}\n"
                  f"📅 Когда: {user_data['date_time']}\n"
                  f"👥 Компания: {user_data['guests']} чел.\n"
                  f"🔗 Аккаунт: @{message.from_user.username or 'скрыт'}")
    
    try:
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text)
    except Exception as e:
        logging.error(f"Не удалось отправить инфу админу: {e}")

# Запуск бота
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
