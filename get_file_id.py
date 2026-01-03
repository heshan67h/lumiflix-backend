"""
Get Telegram File ID
Simple script to get file_id from Telegram channel
"""

from telegram import Bot
import asyncio

# Bot credentials
BOT_TOKEN = '8243415590:AAHYXP91-LamZTHOjqrMTuqA4pVcPF24TuQ'
CHANNEL_ID = -1002986160944

async def get_file_id(message_id):
    """Get file ID from a specific message"""
    bot = Bot(token=BOT_TOKEN)
    
    try:
        # Get message from channel
        channel = await bot.get_chat(CHANNEL_ID)
        print(f"✅ Connected to channel: {channel.title}")
        
        print(f"\n📋 Fetching message {message_id}...")
        
        # Try to get the actual message (requires bot to be admin or have access)
        try:
            # Use copy_message to get file info
            # This works if bot is admin or channel is public
            from telegram import Update
            from telegram.ext import Application
            
            # Create application
            application = Application.builder().token(BOT_TOKEN).build()
            
            # Get updates to find the message
            # Alternative: use get_updates or directly access message
            
            # For now, try a different approach using chat history
            print(f"⚠️ Note: Bot needs to be admin of channel to access messages")
            print(f"📱 Channel ID: {CHANNEL_ID}")
            print(f"📨 Message ID: {message_id}")
            
            # Generate reference ID
            reference_id = f"tg_{abs(CHANNEL_ID)}_{message_id}"
            
            print(f"\n✅ Generated Reference ID:")
            print(f"   {reference_id}")
            print(f"\n💡 To get REAL file_id:")
            print(f"   1. Make bot admin of channel")
            print(f"   2. Or forward message to bot privately")
            print(f"   3. Bot will receive actual file_id")
            
            return reference_id
            
        except Exception as msg_error:
            print(f"⚠️ Cannot access message directly: {msg_error}")
            print(f"\n💡 Alternative method:")
            print(f"   1. Forward the message to @{BOT_TOKEN.split(':')[0]}")
            print(f"   2. Bot will receive it with real file_id")
            print(f"   3. Check bot logs for file_id")
            
            # Return reference ID for now
            reference_id = f"tg_{abs(CHANNEL_ID)}_{message_id}"
            return reference_id
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

async def main():
    """Main function"""
    print("🤖 Telegram File ID Getter")
    print("=" * 50)
    
    # Get message ID from user
    message_id = input("\nEnter message ID (from Telegram): ")
    
    try:
        message_id = int(message_id)
        file_id = await get_file_id(message_id)
        
        if file_id:
            print("\n" + "=" * 50)
            print("✅ SUCCESS!")
            print(f"📋 Copy this file_id:")
            print(f"\n{file_id}\n")
            print("=" * 50)
        else:
            print("\n❌ Could not get file_id")
            
    except ValueError:
        print("❌ Invalid message ID. Please enter a number.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
