import logging
import os
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters,
)

# ================== CONFIG ==================

BOT_TOKEN = "8725780277:AAEFVjAY5PZPPgz8F5yVjReJjtaY6hyQymY"

ADMIN_ID = 6880751579
ADMIN_USERNAME = "@AlphaStays"
ADMIN_LINK = "https://t.me/AlphaStays"

UPI_ID = "alphamanish@fam"
QR_IMAGE_PATH = "qr.jpg"

STORE_NAME = "Alpha Store"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ================== CONVERSATION STATES ==================

WAITING_SCREENSHOT = 1

# ================== PRODUCT DATA ==================

PRODUCTS = {
    "netflix": {
        "name": "📺 Netflix",
        "description": "Premium Netflix subscription. Watch unlimited movies and shows in HD/4K.",
        "plans": {
            "Mobile": 79,
            "Basic": 199,
            "Standard": 399,
            "Premium": 649,
        },
    },
    "prime": {
        "name": "🎬 Prime Video",
        "description": "Amazon Prime Video subscription with unlimited streaming.",
        "plans": {
            "1 Month": 149,
            "3 Months": 399,
            "12 Months": 1499,
        },
    },
    "spotify": {
        "name": "🎵 Spotify",
        "description": "Spotify Premium subscription. Ad-free music streaming.",
        "plans": {
            "Individual": 119,
            "Duo": 149,
            "Family": 179,
            "Student": 59,
        },
    },
    "youtube": {
        "name": "▶️ YouTube Premium",
        "description": "YouTube Premium subscription. Ad-free videos and background play.",
        "plans": {
            "Individual": 149,
            "Family": 299,
            "Student": 89,
        },
    },
    "tinder": {
        "name": "❤️ Tinder",
        "description": "Tinder subscription with premium features unlocked.",
        "plans": {
            "1 Month": 0,
            "6 Months": 0,
            "12 Months": 0,
        },
    },
    "bumble": {
        "name": "💛 Bumble",
        "description": "Bumble subscription with premium features unlocked.",
        "plans": {
            "1 Week": 0,
            "1 Month": 0,
            "3 Months": 0,
        },
    },
    "hinge": {
        "name": "💙 Hinge",
        "description": "Hinge subscription with premium features unlocked.",
        "plans": {
            "1 Month": 0,
            "3 Months": 0,
            "6 Months": 0,
        },
    },
    "chatgpt": {
        "name": "🤖 ChatGPT Plus",
        "description": "ChatGPT Plus subscription with GPT-4 access and priority features.",
        "plans": {
            "Monthly": 1999,
        },
    },
    "canva": {
        "name": "🎨 Canva Pro",
        "description": "Canva Pro subscription with premium templates and tools.",
        "plans": {
            "1 Month": 299,
            "12 Months": 2499,
        },
    },
    "ms365": {
        "name": "💼 Microsoft 365",
        "description": "Microsoft 365 subscription with full Office apps and cloud storage.",
        "plans": {
            "Personal (1 Year)": 4899,
            "Family (1 Year)": 6199,
        },
    },
    "xbox": {
        "name": "🎮 Xbox Game Pass",
        "description": "Xbox Game Pass subscription with access to a huge game library.",
        "plans": {
            "PC Game Pass": 0,
            "Ultimate": 0,
        },
    },
    "playstation": {
        "name": "🎮 PlayStation Plus",
        "description": "PlayStation Plus subscription with online play and free games.",
        "plans": {
            "Essential": 0,
            "Extra": 0,
            "Deluxe": 0,
        },
    },
}

# ================== KEYBOARD BUILDERS ==================

def main_menu_keyboard():
    buttons = []
    row = []
    for key, product in PRODUCTS.items():
        row.append(InlineKeyboardButton(product["name"], callback_data=f"product_{key}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("📞 Contact Admin", callback_data="contact_admin")])
    return InlineKeyboardMarkup(buttons)


def product_menu_keyboard(product_key):
    product = PRODUCTS[product_key]
    buttons = []
    for plan_name, price in product["plans"].items():
        if price and price > 0:
            label = f"{plan_name} - ₹{price}"
        else:
            label = f"{plan_name}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"plan_{product_key}_{plan_name}")])
    buttons.append([
        InlineKeyboardButton("⬅️ Back", callback_data="back_main"),
        InlineKeyboardButton("🏠 Home", callback_data="back_main"),
    ])
    return InlineKeyboardMarkup(buttons)


def plan_confirm_keyboard(product_key, plan_name):
    buttons = [
        [InlineKeyboardButton("✅ Buy Now", callback_data=f"buy_{product_key}_{plan_name}")],
        [
            InlineKeyboardButton("⬅️ Back", callback_data=f"product_{product_key}"),
            InlineKeyboardButton("🏠 Home", callback_data="back_main"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


def payment_keyboard():
    buttons = [
        [InlineKeyboardButton("✅ I Have Paid", callback_data="i_have_paid")],
        [
            InlineKeyboardButton("⬅️ Back", callback_data="back_main"),
            InlineKeyboardButton("🏠 Home", callback_data="back_main"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


def contact_admin_keyboard():
    buttons = [
        [InlineKeyboardButton("📞 Message Admin", url=ADMIN_LINK)],
        [InlineKeyboardButton("🏠 Home", callback_data="back_main")],
    ]
    return InlineKeyboardMarkup(buttons)


# ================== HANDLERS ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        f"👋 Welcome to *{STORE_NAME}*!\n\n"
        "Get premium subscriptions at the cheapest prices.\n"
        "Please select a product below to get started:"
    )
    if update.message:
        await update.message.reply_text(
            text, reply_markup=main_menu_keyboard(), parse_mode="Markdown"
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=main_menu_keyboard(), parse_mode="Markdown"
        )


async def back_main_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    text = (
        f"👋 Welcome to *{STORE_NAME}*!\n\n"
        "Get premium subscriptions at the cheapest prices.\n"
        "Please select a product below to get started:"
    )
    await query.edit_message_text(text, reply_markup=main_menu_keyboard(), parse_mode="Markdown")


async def product_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_key = query.data.split("_", 1)[1]
    product = PRODUCTS.get(product_key)
    if not product:
        await query.edit_message_text("Product not found.", reply_markup=main_menu_keyboard())
        return

    context.user_data["product_key"] = product_key

    text = (
        f"*{product['name']}*\n\n"
        f"{product['description']}\n\n"
        "Please select a plan below:"
    )
    await query.edit_message_text(
        text, reply_markup=product_menu_keyboard(product_key), parse_mode="Markdown"
    )


async def plan_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split("_", 2)
    product_key = data[1]
    plan_name = data[2]

    product = PRODUCTS.get(product_key)
    if not product or plan_name not in product["plans"]:
        await query.edit_message_text("Plan not found.", reply_markup=main_menu_keyboard())
        return

    price = product["plans"][plan_name]
    context.user_data["product_key"] = product_key
    context.user_data["plan_name"] = plan_name
    context.user_data["price"] = price

    if price and price > 0:
        price_text = f"₹{price}"
    else:
        price_text = "Contact admin for price"

    text = (
        f"*{product['name']}*\n"
        f"Plan: *{plan_name}*\n"
        f"Price: *{price_text}*\n\n"
        f"{product['description']}\n\n"
        "Tap Buy Now to proceed with payment."
    )
    await query.edit_message_text(
        text, reply_markup=plan_confirm_keyboard(product_key, plan_name), parse_mode="Markdown"
    )


async def buy_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split("_", 2)
    product_key = data[1]
    plan_name = data[2]

    product = PRODUCTS.get(product_key)
    if not product or plan_name not in product["plans"]:
        await query.edit_message_text("Plan not found.", reply_markup=main_menu_keyboard())
        return

    price = product["plans"][plan_name]
    context.user_data["product_key"] = product_key
    context.user_data["plan_name"] = plan_name
    context.user_data["price"] = price

    if price and price > 0:
        price_text = f"₹{price}"
    else:
        price_text = "Contact admin for price"

    caption = (
        f"💳 *Payment Details*\n\n"
        f"Product: *{product['name']}*\n"
        f"Plan: *{plan_name}*\n"
        f"Amount: *{price_text}*\n\n"
        f"UPI ID: `{UPI_ID}`\n\n"
        "Scan the QR code below or pay using the UPI ID above.\n"
        "After payment, tap ✅ I Have Paid and send the payment screenshot."
    )

    await query.message.delete()

    if os.path.exists(QR_IMAGE_PATH):
        with open(QR_IMAGE_PATH, "rb") as qr_file:
            await context.bot.send_photo(
                chat_id=query.message.chat_id,
                photo=qr_file,
                caption=caption,
                reply_markup=payment_keyboard(),
                parse_mode="Markdown",
            )
    else:
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=caption,
            reply_markup=payment_keyboard(),
            parse_mode="Markdown",
        )


async def i_have_paid_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if "product_key" not in context.user_data:
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text="Session expired. Please start again with /start",
            reply_markup=main_menu_keyboard(),
        )
        return ConversationHandler.END

    await context.bot.send_message(
        chat_id=query.message.chat_id,
        text="📸 Please send a screenshot of your payment to complete the order.",
    )
    return WAITING_SCREENSHOT


async def screenshot_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]

    product_key = context.user_data.get("product_key")
    plan_name = context.user_data.get("plan_name")
    price = context.user_data.get("price")

    product = PRODUCTS.get(product_key)
    product_name = product["name"] if product else "Unknown Product"

    if price and price > 0:
        price_text = f"₹{price}"
    else:
        price_text = "N/A"

    username = f"@{user.username}" if user.username else "No Username"

    caption = (
        "🛒 *New Order - Payment Screenshot*\n\n"
        f"Customer Name: {user.full_name}\n"
        f"Username: {username}\n"
        f"Telegram ID: `{user.id}`\n"
        f"Product Name: {product_name}\n"
        f"Selected Plan: {plan_name}\n"
        f"Amount: {price_text}"
    )

    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo.file_id,
        caption=caption,
        parse_mode="Markdown",
    )

    await update.message.reply_text(
        "Thank you.\n"
        "Your payment is under verification.\n"
        "Admin will contact you shortly.",
        reply_markup=main_menu_keyboard(),
    )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Order cancelled. Use /start to see the menu again.",
        reply_markup=main_menu_keyboard(),
    )
    return ConversationHandler.END


async def contact_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = (
        "📞 *Contact Admin*\n\n"
        f"Admin Username: {ADMIN_USERNAME}\n\n"
        "Tap the button below to message the admin directly."
    )
    await query.edit_message_text(
        text, reply_markup=contact_admin_keyboard(), parse_mode="Markdown"
    )


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "I didn't understand that. Use /start to see the menu.",
        reply_markup=main_menu_keyboard(),
    )


# ================== ADMIN PANEL PLACEHOLDERS (FOR FUTURE FEATURES) ==================
# These are placeholders ready to be expanded later.

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_ID:
        await update.message.reply_text("You are not authorized to use this command.")
        return
    await update.message.reply_text(
        "🛠 *Admin Panel*\n\n"
        "Available features (coming soon):\n"
        "- Broadcast Message\n"
        "- Edit Prices\n"
        "- Order History\n"
        "- Auto Delivery\n",
        parse_mode="Markdown",
    )


async def broadcast_placeholder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_ID:
        return
    await update.message.reply_text("Broadcast feature is not implemented yet.")


async def edit_prices_placeholder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_ID:
        return
    await update.message.reply_text("Edit Prices feature is not implemented yet.")


async def order_history_placeholder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_ID:
        return
    await update.message.reply_text("Order History feature is not implemented yet.")


async def auto_delivery_placeholder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_ID:
        return
    await update.message.reply_text("Auto Delivery feature is not implemented yet.")


# ================== MAIN ==================

def main():
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(i_have_paid_callback, pattern="^i_have_paid$")],
        states={
            WAITING_SCREENSHOT: [
                MessageHandler(filters.PHOTO, screenshot_received),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_conversation)],
        per_message=False,
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin_panel))
    application.add_handler(CommandHandler("broadcast", broadcast_placeholder))
    application.add_handler(CommandHandler("editprices", edit_prices_placeholder))
    application.add_handler(CommandHandler("orders", order_history_placeholder))
    application.add_handler(CommandHandler("autodelivery", auto_delivery_placeholder))

    application.add_handler(conv_handler)

    application.add_handler(CallbackQueryHandler(back_main_callback, pattern="^back_main$"))
    application.add_handler(CallbackQueryHandler(contact_admin_callback, pattern="^contact_admin$"))
    application.add_handler(CallbackQueryHandler(product_callback, pattern="^product_"))
    application.add_handler(CallbackQueryHandler(plan_callback, pattern="^plan_"))
    application.add_handler(CallbackQueryHandler(buy_callback, pattern="^buy_"))

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message))

    logger.info("Bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
