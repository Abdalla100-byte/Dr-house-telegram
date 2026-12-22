import json
import os
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

BOT_TOKEN = os.environ["BOT_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"]) # e.g., -1001234567890
MAP_FILE = Path("topics.json")

def load_map() -> dict:
    if MAP_FILE.exists():
        return json.loads(MAP_FILE.read_text())
    return {"user_to_topic": {}, "topic_to_user": {}}

def save_map(data: dict) -> None:
    MAP_FILE.write_text(json.dumps(data, indent=2))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type == "private":
        await update.message.reply_text("Hi! Send me a message and the team will reply here.")

async def handle_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    data = load_map()
    uid = str(user.id)
    topic_id = data["user_to_topic"].get(uid)
    if topic_id is None:
        title = f"{user.full\_name} ({user.id})"[:128]
        topic = await context.bot.create_forum_topic(chat\_id=GROUP\_ID, name=title)

        topic\_id = topic.message\_thread\_id
        data["user\_to\_topic"][uid] = topic\_id
        data["topic\_to\_user"][str(topic\_id)] = user.id
        save\_map(data)
    await msg.copy(chat\_id=GROUP\_ID, message\_thread\_id=topic\_id)

async def handle_group_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg.message\_thread\_id or msg.from\_user.is\_bot:
        return
    data = load\_map()
    user\_id = data["topic\_to\_user"].get(str(msg.message\_thread\_id))
    if not user\_id:
        return
    await msg.copy(chat\_id=user\_id)

def main() -> None:
    app = ApplicationBuilder().token(BOT\_TOKEN).build()
    app.add\_handler(CommandHandler("start", start))
    app.add\_handler(
        MessageHandler(filters.ChatType.PRIVATE & ~filters.COMMAND, handle\_private\_message)
    app.add\_handler(
        MessageHandler(filters.Chat(GROUP\_ID) & ~filters.COMMAND, handle\_group\_reply)
    app.run\_polling()

if \_\_name\_\_ == "\_\_main\_\_":
    main()
 
