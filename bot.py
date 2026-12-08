import os
from dotenv import load_dotenv
import telebot

# Загружаем переменные из .env
load_dotenv()

# Получаем токен
token = os.getenv("BOT_TOKEN")

if not token:
    print("Ошибка: токен не найден! Проверь файл .env")
else:
    bot = telebot.TeleBot(token)
    print("Бот 'Инженерный помощник' запущен и готов к работе!")


# --- КЛАВИАТУРА (МЕНЮ) ---
def get_keyboard():
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = telebot.types.KeyboardButton("🧮 Калькулятор веса трубы")
    btn2 = telebot.types.KeyboardButton("📏 Конвертер единиц")
    btn3 = telebot.types.KeyboardButton("📚 Справочник формул")
    btn4 = telebot.types.KeyboardButton("👋 О боте")
    markup.add(btn1, btn2)
    markup.add(btn3, btn4)
    return markup


# --- ОБРАБОТЧИКИ (КОМАНДЫ) ---

@bot.message_handler(commands=['start'])
def send_welcome(message):
    text = (
        "Привет! 👋 Я твой инженерный помощник для G&T проектов.\n\n"
        "Я умею быстро считать вес труб, конвертировать единицы измерения "
        "и напоминать формулы. Выбирай в меню ниже!"
    )
    bot.reply_to(message, text, reply_markup=get_keyboard())


@bot.message_handler(func=lambda message: message.text == "👋 О боте")
def about_bot(message):
    text = (
        "Этот бот создан для автоматизации мелких инженерных задач.\n"
        "Автор: Анастасия (будущая G&T-инженер).\n"
        "Версия: 1.0 (для портфолио)"
    )
    bot.reply_to(message, text, reply_markup=get_keyboard())


@bot.message_handler(func=lambda message: message.text == "📚 Справочник формул")
def formulas_help(message):
    text = (
        "📜 **Полезные формулы:**\n\n"
        "1. **Вес трубы (кг/м):**\n   `W = π * (D - t) * t * ρ`\n   где D — внешний диаметр, t — толщина стенки, ρ — плотность стали (7850 кг/м³).\n\n"
        "2. **Площадь круга:**\n   `S = π * r²`\n\n"
        "3. **Объем цилиндра:**\n   `V = π * r² * h`\n\n"
        "Используй калькулятор ниже для быстрого расчета!"
    )
    bot.reply_to(message, text, parse_mode="Markdown", reply_markup=get_keyboard())


@bot.message_handler(func=lambda message: message.text == "🧮 Калькулятор веса трубы")
def calc_weight_start(message):
    text = (
        "🔧 **Калькулятор веса трубы**\n\n"
        "Отправь мне данные в формате:\n`Диаметр Толщина` (в мм)\n\n"
        "Пример: `108 4`\n(Труба диаметром 108 мм, стенка 4 мм)"
    )
    bot.reply_to(message, text, parse_mode="Markdown", reply_markup=get_keyboard())
    # Сохраняем состояние, что пользователь хочет считать трубу
    bot.register_next_step_handler(message, process_pipe_calculation)


def process_pipe_calculation(message):
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.reply_to(message, "❌ Ошибка формата. Напиши: `Диаметр Толщина` (например, `108 4`)",
                         parse_mode="Markdown")
            return

        diameter = float(parts)
        thickness = float(parts) [1](https: // habr.com / ru / articles / 969698 /)

        if diameter <= 0 or thickness <= 0 or thickness >= diameter / 2:
            bot.reply_to(message, "❌ Некорректные данные. Толщина не может быть больше половины диаметра!")
            return

        # Формула: W = π * (D - t) * t * ρ / 1000 (переводим мм в м для плотности)
        density = 7850  # кг/м³ (сталь)
        weight_per_meter = 3.14159 * (diameter - thickness) * thickness * density / 1000000

        result_text = (
            f"✅ **Результат расчета:**\n\n"
            f"Диаметр: {diameter} мм\n"
            f"Толщина стенки: {thickness} мм\n"
            f"Вес 1 метра трубы: **{weight_per_meter:.3f} кг**\n"
            f"Вес 12-метровой трубы: **{weight_per_meter * 12:.3f} кг**"
        )
        bot.reply_to(message, result_text, parse_mode="Markdown", reply_markup=get_keyboard())

    except ValueError:
        bot.reply_to(message, "❌ Ошибка. Вводи только числа. Пример: `108 4`", parse_mode="Markdown")


@bot.message_handler(func=lambda message: message.text == "📏 Конвертер единиц")
def converter_start(message):
    text = (
        "📐 **Конвертер единиц**\n\n"
        "Я пока умею переводить:\n1. Метры ↔ Футы\n2. МПа ↔ psi (фунт/кв. дюйм)\n\n"
        "Напиши число и единицу, например:\n`10 м` или `5 МПа`"
    )
    bot.reply_to(message, text, parse_mode="Markdown", reply_markup=get_keyboard())
    bot.register_next_step_handler(message, process_converter)


def process_converter(message):
    text = message.text.lower()

    # Пытаемся найти число в начале
    import re
    match = re.search(r'[\d\.]+', text)
    if not match:
        bot.reply_to(message, "❌ Не понял число. Напиши, например: `10 м`", parse_mode="Markdown")
        return

    value = float(match.group())

    if 'м' in text and 'па' not in text:  # Метры (проверяем, чтобы не спутать с МПа)
        feet = value * 3.28084
        bot.reply_to(message, f"✅ {value} м = {feet:.2f} футов", reply_markup=get_keyboard())
    elif 'мпа' in text:
        psi = value * 145.038
        bot.reply_to(message, f"✅ {value} МПа = {psi:.2f} psi", reply_markup=get_keyboard())
    elif 'psi' in text or 'psi' in text:
        mpa = value / 145.038
        bot.reply_to(message, f"✅ {value} psi = {mpa:.2f} МПа", reply_markup=get_keyboard())
    elif 'футов' in text or 'ft' in text:
        meters = value / 3.28084
        bot.reply_to(message, f"✅ {value} футов = {meters:.2f} м", reply_markup=get_keyboard())
    else:
        bot.reply_to(message, "❌ Пока не знаю эту единицу. Попробуй 'м' или 'МПа'.", reply_markup=get_keyboard())


# --- ЗАПУСК ---
bot.polling(none_stop=True)

