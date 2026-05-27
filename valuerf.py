from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import requests
from bs4 import BeautifulSoup

TOKEN = "8847119724:AAGudqiuhIdAoehPBwTCnJKywUmeoKxb7_E"

# ---------- Функция получения курса валют ----------
def get_cbr_currency(currency_code):
    url = "https://www.cbr.ru/scripts/XML_daily.asp"
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "xml")
        valute = soup.find("CharCode", text=currency_code)
        if valute:
            valute_tag = valute.find_parent("Valute")
            nominal = int(valute_tag.find("Nominal").text)
            value = float(valute_tag.find("Value").text.replace(',', '.'))
            return round(value / nominal, 2)
        return None
    except:
        return None

# ---------- Главное меню (кнопки категорий) ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("⚙️ Категория 1 (пустышка)", callback_data="dummy1")],
        [InlineKeyboardButton("💱 Валюты", callback_data="currencies")],
        [InlineKeyboardButton("📈 Акции (пустышка)", callback_data="dummy2")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🏭 *Инвестиционный дашборд*\n\n"
        "Здравствуй! Выбери категорию:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# ---------- Меню валют ----------
async def currencies_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    keyboard = [
        [InlineKeyboardButton("🇺🇸 Доллар", callback_data="USD")],
        [InlineKeyboardButton("🇪🇺 Евро", callback_data="EUR")],
        [InlineKeyboardButton("🇨🇳 Юань", callback_data="CNY")],
        [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "💱 Выбери валюту:",
        reply_markup=reply_markup
    )

# ---------- Обработка всех кнопок ----------
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # Кнопка "Назад" в меню валют
    if data == "main_menu":
        await start(update, context)
        return

    # Пустышки (пока просто показываем сообщение)
    if data.startswith("dummy"):
        await query.edit_message_text("🚧 Этот раздел в разработке. Скоро появится!")
        # Через 2 секунды возвращаемся в меню
        await start(update, context)
        return

    # Обработка выбора категории "Валюты"
    if data == "currencies":
        await currencies_menu(update, context)
        return

    # Обработка выбора конкретной валюты
    if data in ["USD", "EUR", "CNY"]:
        rate = get_cbr_currency(data)
        if rate:
            if data == "USD":
                text = f"🇺🇸 Доллар США: {rate} ₽"
            elif data == "EUR":
                text = f"🇪🇺 Евро: {rate} ₽"
            else:
                text = f"🇨🇳 Китайский юань: {rate} ₽"
        else:
            text = "❌ Не удалось получить курс. Попробуй позже."
        await query.edit_message_text(text)
        # После показа курса — снова показываем меню валют
        await currencies_menu(update, context)
        return

# ---------- Запасные команды (на случай, если кто-то напишет текстом) ----------
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Используй /start для начала работы.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_callback))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()