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
    print("Бот запущен и готов к работе!")

    @bot.message_handler(commands=['start'])
    def send_welcome(message):
        bot.reply_to(message, "Привет! Это мой первый бот для портфолио.")

    @bot.message_handler(func=lambda message: True)
    def echo_all(message):
        bot.reply_to(message, f"Ты написал: {message.text}")

    bot.polling(none_stop=True)
