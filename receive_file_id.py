"""
Telegram Bot to Receive Files and Print File IDs
Run this script and forward any file to the bot to get its file_id
"""

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import asyncio

# Bot credentials
BOT_TOKEN = '8243415590:AAHYXP91-LamZTHOjqrMTuqA4pVcPF24TuQ'

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle document/video files"""
    if update.message.document:
        file = update.message.document
        print("\n" + "="*60)
        print("📄 DOCUMENT RECEIVED!")
        print("="*60)
        print(f"File Name: {file.file_name}")
        print(f"File Size: {file.file_size / (1024*1024):.2f} MB")
        print(f"MIME Type: {file.mime_type}")
        print(f"\n🔑 FILE ID:")
        print(f"{file.file_id}")
        print("\n📋 Copy this to Firebase:")
        print(f'"telegramFileId": "{file.file_id}"')
        print("="*60 + "\n")
        
        await update.message.reply_text(
            f"✅ File received!\n\n"
            f"📄 {file.file_name}\n"
            f"💾 {file.file_size / (1024*1024):.2f} MB\n\n"
            f"🔑 File ID:\n`{file.file_id}`\n\n"
            f"Copy this ID to use in your app!",
            parse_mode='Markdown'
        )
    
    elif update.message.video:
        file = update.message.video
        print("\n" + "="*60)
        print("🎬 VIDEO RECEIVED!")
        print("="*60)
        print(f"Duration: {file.duration // 60}m {file.duration % 60}s")
        print(f"File Size: {file.file_size / (1024*1024):.2f} MB")
        print(f"Resolution: {file.width}x{file.height}")
        print(f"\n🔑 FILE ID:")
        print(f"{file.file_id}")
        print("\n📋 Copy this to Firebase:")
        print(f'"telegramFileId": "{file.file_id}"')
        print("="*60 + "\n")
        
        await update.message.reply_text(
            f"✅ Video received!\n\n"
            f"⏱ {file.duration // 60}m {file.duration % 60}s\n"
            f"💾 {file.file_size / (1024*1024):.2f} MB\n\n"
            f"🔑 File ID:\n`{file.file_id}`\n\n"
            f"Copy this ID to use in your app!",
            parse_mode='Markdown'
        )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    await update.message.reply_text(
        "👋 Hi! I'm the MovieVerse File ID Bot!\n\n"
        "📤 Forward any video/document to me and I'll give you the file_id!\n\n"
        "🎬 Use this file_id in your LumiFlix app for Telegram streaming!"
    )

def main():
    """Start the bot"""
    print("🤖 MovieVerse File ID Bot")
    print("="*60)
    print("✅ Bot is running...")
    print("📤 Forward any file to the bot to get its file_id!")
    print("🛑 Press Ctrl+C to stop")
    print("="*60 + "\n")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(MessageHandler(
        filters.Document.ALL | filters.VIDEO,
        handle_document
    ))
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_text
    ))
    
    # Start bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Bot stopped!")
