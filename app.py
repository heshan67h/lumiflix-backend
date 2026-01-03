"""
Telegram Streaming Backend for LumiFlix
Streams movies from Telegram channel to Flutter app
"""

from flask import Flask, Response, request, jsonify, stream_with_context
from flask_cors import CORS
import requests
import os
from telegram import Bot
from telegram.error import TelegramError

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter app

# Telegram Bot Configuration
BOT_TOKEN = '8243415590:AAHYXP91-LamZTHOjqrMTuqA4pVcPF24TuQ'

# Use requests for synchronous Telegram API calls
import requests as telegram_requests

# Chunk size for streaming (1MB)
CHUNK_SIZE = 1024 * 1024


@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'service': 'LumiFlix Telegram Streaming',
        'version': '1.0.0'
    })


@app.route('/stream/<path:file_id>')
def stream_telegram_file(file_id):
    """
    Stream a Telegram file to the client
    
    Args:
        file_id: Telegram file ID or custom format (tg_channelid_messageid)
        
    Returns:
        Streamed video response
    """
    try:
        # Check if custom format (tg_channelid_messageid)
        if file_id.startswith('tg_'):
            parts = file_id.split('_')
            if len(parts) == 3:
                channel_id = -int(parts[1])  # Convert back to negative
                message_id = int(parts[2])
                
                print(f"✅ Custom format detected")
                print(f"📱 Channel ID: {channel_id}")
                print(f"📨 Message ID: {message_id}")
                
                # Get message from channel
                try:
                    # Use bot to get the message
                    import asyncio
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    async def get_message():
                        from telegram import Bot as AsyncBot
                        async_bot = AsyncBot(token=BOT_TOKEN)
                        # Get chat to verify access
                        chat = await async_bot.get_chat(channel_id)
                        print(f"✅ Connected to: {chat.title}")
                        
                        # Try to get file URL by copying message to bot's chat
                        # Since we can't directly get message, we'll use a workaround
                        # Return error for now - need actual file_id
                        return None
                    
                    result = loop.run_until_complete(get_message())
                    loop.close()
                    
                    if result is None:
                        return jsonify({
                            'error': 'Cannot stream from custom format',
                            'message': 'Please use actual Telegram file_id. Custom format not fully supported yet.',
                            'hint': 'Upload file to Telegram and get real file_id using @userinfobot'
                        }), 501
                        
                except Exception as e:
                    print(f"❌ Custom format error: {e}")
                    return jsonify({
                        'error': 'Failed to process custom file_id',
                        'message': str(e)
                    }), 400
        
        # Standard Telegram file_id
        # Get fresh file URL from Telegram (auto-refresh!) using synchronous API
        telegram_api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile"
        response = telegram_requests.post(telegram_api_url, json={'file_id': file_id})
        
        if response.status_code != 200:
            raise TelegramError(f"Failed to get file: {response.text}")
        
        result = response.json()
        if not result.get('ok'):
            raise TelegramError(f"Telegram API error: {result.get('description', 'Unknown error')}")
        
        file_path = result['result']['file_path']
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
        
        print(f"✅ Streaming file: {file_id}")
        print(f"📍 Telegram URL: {file_url}")
        
        # Get range header for seeking support
        range_header = request.headers.get('Range', None)
        
        if range_header:
            # Handle range requests (for seek/skip)
            return stream_with_range(file_url, range_header)
        else:
            # Stream entire file
            return stream_full_file(file_url)
            
    except TelegramError as e:
        print(f"❌ Telegram Error: {e}")
        return jsonify({
            'error': 'Failed to get file from Telegram',
            'message': str(e),
            'hint': 'Make sure you are using a valid Telegram file_id'
        }), 404
        
    except Exception as e:
        print(f"❌ Server Error: {e}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500


def stream_full_file(file_url):
    """Stream entire file"""
    def generate():
        response = requests.get(file_url, stream=True)
        for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
            if chunk:
                yield chunk
    
    return Response(
        stream_with_context(generate()),
        mimetype='video/mp4',
        headers={
            'Accept-Ranges': 'bytes',
            'Content-Type': 'video/mp4',
            'Cache-Control': 'no-cache'
        }
    )


def stream_with_range(file_url, range_header):
    """Stream file with range support (for seeking)"""
    try:
        # Parse range header
        byte_range = range_header.replace('bytes=', '').split('-')
        start = int(byte_range[0]) if byte_range[0] else 0
        
        # Get file size
        head_response = requests.head(file_url)
        file_size = int(head_response.headers.get('Content-Length', 0))
        
        end = int(byte_range[1]) if len(byte_range) > 1 and byte_range[1] else file_size - 1
        
        # Request specific range from Telegram
        headers = {'Range': f'bytes={start}-{end}'}
        response = requests.get(file_url, headers=headers, stream=True)
        
        def generate():
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                if chunk:
                    yield chunk
        
        return Response(
            stream_with_context(generate()),
            status=206,  # Partial Content
            mimetype='video/mp4',
            headers={
                'Content-Range': f'bytes {start}-{end}/{file_size}',
                'Accept-Ranges': 'bytes',
                'Content-Length': str(end - start + 1),
                'Content-Type': 'video/mp4',
                'Cache-Control': 'no-cache'
            }
        )
        
    except Exception as e:
        print(f"❌ Range Error: {e}")
        return stream_full_file(file_url)


@app.route('/file-info/<file_id>')
def get_file_info(file_id):
    """Get information about a Telegram file"""
    try:
        file = bot.get_file(file_id)
        
        return jsonify({
            'file_id': file_id,
            'file_size': file.file_size,
            'file_path': file.file_path,
            'status': 'available'
        })
        
    except TelegramError as e:
        return jsonify({
            'error': 'File not found',
            'message': str(e)
        }), 404


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 LumiFlix Telegram Streaming Backend")
    print(f"📡 Starting server on port {port}...")
    print(f"✅ Bot Token: {BOT_TOKEN[:20]}...")
    
    app.run(host='0.0.0.0', port=port, debug=False)
