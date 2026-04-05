from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import os

# 🔐 беремо токен з Railway Variables
TOKEN = os.getenv("TOKEN")

# --- Актуальні значення (2026) ---
ESV = 1902.34
MILITARY_FIXED = 864.70

TAX_RATE_3 = 0.05
MILITARY_RATE_3 = 0.01

SINGLE_TAX_GROUP1 = 302.80
SINGLE_TAX_GROUP2 = 1420.00
# --------------------------------

user_data = {}

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("ФОП 1 група", callback_data="group1"),
            InlineKeyboardButton("ФОП 2 група", callback_data="group2"),
        ],
        [InlineKeyboardButton("ФОП 3 група", callback_data="group3")],
    ]

    await update.message.reply_text(
        "Обери свою групу ФОП:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# вибір групи
async def choose_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    group = query.data
    user_data[query.from_user.id] = {"group": group}

    if group == "group3":
        await query.message.reply_text("Введи дохід за період (грн):")
    else:
        await calculate_fixed(query, group)


# розрахунок для 1-2 групи
async def calculate_fixed(query, group):
    if group == "group1":
        tax = SINGLE_TAX_GROUP1
        group_name = "ФОП 1 група"
    else:
        tax = SINGLE_TAX_GROUP2
        group_name = "ФОП 2 група"

    total = tax + MILITARY_FIXED + ESV

    text = (
        f"📊 {group_name}\n\n"
        f"Єдиний податок: {tax:.2f} грн\n"
        f"Військовий збір: {MILITARY_FIXED:.2f} грн\n"
        f"ЄСВ: {ESV:.2f} грн\n\n"
        f"💰 Разом: {total:.2f} грн\n\n"
        f"(актуально станом на 2026)"
    )

    await query.message.reply_text(text)


# обробка доходу для 3 групи
async def handle_income(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if user_id not in user_data:
        await update.message.reply_text("Спочатку натисни /start")
        return

    if user_data[user_id]["group"] != "group3":
        return

    try:
        income = float(update.message.text.replace(",", "."))
        if income < 0:
            raise ValueError
    except:
        await update.message.reply_text("Введи нормальне число, наприклад: 10000")
        return

    tax = income * TAX_RATE_3
    military = income * MILITARY_RATE_3
    total = tax + military + ESV

    text = (
        f"📊 ФОП 3 група\n\n"
        f"Дохід: {income:.2f} грн\n\n"
        f"Єдиний податок (5%): {tax:.2f} грн\n"
        f"Військовий збір (1%): {military:.2f} грн\n"
        f"ЄСВ: {ESV:.2f} грн\n\n"
        f"💰 Разом: {total:.2f} грн\n\n"
        f"(актуально станом на 2026)"
    )

    await update.message.reply_text(text)


# запуск
def main():
    if not TOKEN:
        raise ValueError("❌ TOKEN не знайдено! Додай його в Railway Variables")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(choose_group))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_income))

    print("✅ Бот запущено...")
    app.run_polling()


if __name__ == "__main__":
    main()
