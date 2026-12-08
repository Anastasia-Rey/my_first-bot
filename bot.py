import sqlparse
import os
import re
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
    print("DE Helper Bot запущен! Готов к работе с данными.")

    # --- ЭМУЛЯЦИЯ ЛОГОВ ПАЙПЛАЙНА ---
    fake_logs = [
        "[2026-12-08 10:00] INFO: Starting ETL pipeline for 'users' table...",
        "[2026-12-08 10:01] INFO: Extracting data from PostgreSQL source...",
        "[2026-12-08 10:02] INFO: Data validation passed. Schema check OK.",
        "[2026-12-08 10:03] INFO: Loading data into Snowflake staging area...",
        "[2026-12-08 10:04] INFO: Pipeline completed successfully. Rows loaded: 15000.",
        "[2026-12-08 10:05] WARNING: High latency detected on API endpoint /v2/events.",
        "[2026-12-08 10:06] ERROR: Connection timeout to Kafka broker 10.0.0.5."
    ]

    # --- СПРАВКА ПО СТЕКУ DATA ENGINEER ---
    tech_info = {
        "airflow": "Apache Airflow - оркестратор: планирует и мониторит пайплайны (DAG). Пишется на Python.",
        "kafka": "Apache Kafka - распределенный брокер сообщений для передачи данных в реальном времени.",
        "dbt": "dbt (data build tool) - трансформация данных внутри хранилища с помощью SQL.",
        "spark": "Apache Spark - фреймворк для распределенной обработки больших данных."
    }

    @bot.message_handler(commands=['start'])
    def send_welcome(message):
        welcome_text = (
            "Привет! Я твой DE Helper Bot - личный ассистент в мире данных.\n\n"
            "Команды:\n"
            "/status - статус последнего пайплайна\n"
            "/logs - последние логи выполнения\n"
            "/help_tech airflow - справка по технологии\n"
            "/todo - задачи на сегодня"
        )
        bot.reply_to(message, welcome_text)

    @bot.message_handler(commands=['status'])
    def check_status(message):
        status_text = (
            "Статус пайплайна: SUCCESS\n"
            "Источник: PostgreSQL\n"
            "Назначение: Snowflake\n"
            "Время выполнения: 4 мин 12 сек\n"
            "Загружено строк: 15 000"
        )
        bot.reply_to(message, status_text)

    @bot.message_handler(commands=['logs'])
    def show_logs(message):
        last_logs = "\n".join(fake_logs[-5:])
        bot.reply_to(message, "Последние логи пайплайна:\n\n" + last_logs)

    @bot.message_handler(commands=['help_tech'])
    def tech_help(message):
        args = message.text.split()
        if len(args) < 2:
            bot.reply_to(message, "Укажи технологию! Например: /help_tech airflow")
            return
        tech = args[1].lower()
        if tech in tech_info:
            bot.reply_to(message, tech_info[tech])
        else:
            bot.reply_to(message, "Я пока не знаю про " + tech + ". Попробуй: airflow, kafka, dbt, spark.")

    @bot.message_handler(commands=['todo'])
    def todo_list(message):
        todo = (
            "Задачи Data Engineer на сегодня:\n"
            "1. Проверить валидность схемы в dbt.\n"
            "2. Проанализировать логи Airflow на ошибки.\n"
            "3. Оптимизировать SQL-запрос для витрины продаж.\n"
            "4. Ответить на тикет про задержку данных."
        )
        bot.reply_to(message, todo)

    @bot.message_handler(func=lambda message: True)
    def echo_all(message):
        bot.reply_to(message, "Я понимаю только команды. Попробуй /status или /help_tech kafka.")


    @bot.message_handler(commands=['format_sql'])
    def format_sql_start(message):
        bot.reply_to(message,
                     "Отправь мне SQL‑запрос (одной строкой или многострочный), я его красиво отформатирую для dbt/Airflow.")
        bot.register_next_step_handler(message, process_sql_format)


    def process_sql_format(message):
        raw_sql = message.text
        try:
            formatted = sqlparse.format(raw_sql, reindent=True, keyword_case='upper')
            # Ограничим вывод, если запрос огромный
            if len(formatted) > 4091:
                bot.reply_to(message, "Запрос слишком большой для одного сообщения. Вот начало:\n\n" + formatted[:4000])
            else:
                bot.reply_to(message, f"🗄 Отформатированный SQL:\n\n<code>{formatted}</code>", parse_mode="HTML")
        except Exception as e:
            bot.reply_to(message, f"Не удалось распарсить SQL: {e}")


    bot.polling(none_stop=True)


