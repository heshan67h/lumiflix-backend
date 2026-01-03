"""
Telegram Streaming Backend for LumiFlix (Pyrogram Version)
Streams large movies from Telegram using Client API (no size limits!)
"""

from flask import Flask, Response, request, jsonify, stream_with_context
from flask_cors import CORS
from pyrogram import Client
import os
import io

app = Flask(__name__)
CORS(app)

# Telegram Client Configuration
API_ID = 28484876  # From https://my.telegram.org
API_HASH = 'baab9e6a37245a4972d7878b636af4e3'  # From https://my.telegram.org
BOT_TOKEN = '8243415590:AAHYXP91-LamZTHOjqrMTuqA4pVcPF24TuQ'
CHANNEL_ID = -1002986160944

# Initialize Pyrogram client
client = Client(
    "movieverse_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Chunk size for streaming (1MB)
CHUNK_SIZE = 1024 * 1024


@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'service': 'LumiFlix Telegram Streaming (Pyrogram)',
        'version': '2.0.0',
        'note': 'Supports large files (no 20MB limit)'
    })


@app.route('/stream/<int:message_id>')
async def stream_telegram_file(message_id):
    """
    Stream a Telegram file using message_id
    
    Args:
        message_id: Message ID in the channel
        
    Returns:
        Streamed video response
    """
    try:
        async with client:
            # Get message from channel
            message = await client.get_messages(CHANNEL_ID, message_id)
            
            if not message or not (message.video or message.document):
                return jsonify({
                    'error': 'No video/document found in this message'
                }), 404
            
            # Get file info
            media = message.video or message.document
            file_size = media.file_size
            
            print(f"✅ Streaming file from message {message_id}")
            print(f"📊 File size: {file_size / (1024*1024):.2f} MB")
            
            # Check for range request
            range_header = request.headers.get('Range', None)
            
            if range_header:
                # Handle range requests (for seeking)
                return await stream_with_range(client, message, file_size, range_header)
            else:
                # Stream entire file
                return await stream_full_file(client, message)
                
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({
            'error': 'Failed to stream file',
            'message': str(e)
        }), 500


async def stream_full_file(client, message):
    """Stream entire file"""
    async def generate():
        async for chunk in client.stream_media(message):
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


async def stream_with_range(client, message, file_size, range_header):
    """Stream file with range support (for seeking)"""
    try:
        # Parse range header
        byte_range = range_header.replace('bytes=', '').split('-')
        start = int(byte_range[0]) if byte_range[0] else 0
        end = int(byte_range[1]) if len(byte_range) > 1 and byte_range[1] else file_size - 1
        
        print(f"📍 Range request: {start}-{end}/{file_size}")
        
        async def generate():
            async for chunk in client.stream_media(message, offset=start, limit=end-start+1):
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
        return await stream_full_file(client, message)


@app.route('/file-info/<int:message_id>')
async def get_file_info(message_id):
    """Get information about a Telegram file"""
    try:
        async with client:
            message = await client.get_messages(CHANNEL_ID, message_id)
            
            if not message or not (message.video or message.document):
                return jsonify({
                    'error': 'No video/document found'
                }), 404
            
            media = message.video or message.document
            
            return jsonify({
                'message_id': message_id,
                'file_size': media.file_size,
                'file_name': getattr(media, 'file_name', 'unknown'),
                'mime_type': media.mime_type,
                'duration': getattr(media, 'duration', 0),
                'status': 'available'
            })
            
    except Exception as e:
        return jsonify({
            'error': 'File not found',
            'message': str(e)
        }), 404


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 LumiFlix Telegram Streaming Backend (Pyrogram)")
    print(f"📡 Starting server on port {port}...")
    print(f"✅ API ID: {API_ID}")
    print(f"⚠️  Note: Requires Telegram API credentials!")
    
    app.run(host='0.0.0.0', port=port, debug=False)
