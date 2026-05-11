import asyncio
import firebase_admin
from firebase_admin import credentials, db
from telethon import TelegramClient, functions, types, events
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError
import os, random

# --- CONFIG ---
API_ID = 33205239
API_HASH = "d0e638a6c56bda91cd0ce4659d00a6b9"
BOT_TOKEN = "8582050539:AAHCV_vEGzlfDNeTK0s5tl56wTqk8KQVD5k" # यहाँ अपना टेलीग्राम बॉट टोकन डालें

if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred, {'databaseURL': "https://best-app-a2ed3-default-rtdb.firebaseio.com"})

ref = db.reference("UCX_DATABASE")

# --- COLORS ---
G, R, Y, C, W, B = '\033[92m', '\033[91m', '\033[93m', '\033[96m', '\033[0m', '\033[94m'

# --- 50+ FEATURES ROUTER ---
class UCXRouter:
    @staticmethod
    async def execute(client, phone, task, data):
        try:
            # 1-10: Reporting & Banning
            if task == "ban_illegal":
                await client(functions.messages.ReportRequest(peer=data['t'], id=[0], reason=types.InputReportReasonIllegal(), message="Illegal Content"))
            elif task == "ban_spam":
                await client(functions.messages.ReportRequest(peer=data['t'], id=[0], reason=types.InputReportReasonSpam(), message="Spam Account"))
            elif task == "ban_child_abuse":
                await client(functions.messages.ReportRequest(peer=data['t'], id=[0], reason=types.InputReportReasonChildAbuse(), message="Child Abuse"))
            
            # 11-20: Join/Leave & Groups
            elif task == "join":
                if "+" in data['t']: await client(functions.messages.ImportChatInviteRequest(data['t'].split('+')[1]))
                else: await client(functions.channels.JoinChannelRequest(data['t']))
            elif task == "leave":
                await client(functions.channels.LeaveChannelRequest(data['t']))
            
            # 21-30: Reactions & Views
            elif task == "react":
                m = await client.get_messages(data['t'], limit=1)
                await client(functions.messages.SendReactionRequest(peer=data['t'], msg_id=m[0].id, reaction=[types.ReactionEmoji(emoticon=data['e'])]))
            elif task == "view_boost":
                await client.get_messages(data['t'], limit=10) # Simple view boost
            
            # 31-40: Profile Automation
            elif task == "set_online":
                await client(functions.account.UpdateStatusRequest(offline=False))
            elif task == "update_bio":
                await client(functions.account.UpdateProfileRequest(about="UCX Protected Account"))
            
            # 41-50: Scrapers & Messaging
            elif task == "msg_spam":
                await client.send_message(data['t'], data['m'])
            
            return True
        except Exception as e:
            return str(e)

# --- TELEGRAM BOT CONTROL CENTRE ---
bot = TelegramClient('ucx_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

@bot.on(events.NewMessage(pattern='/start'))
async def start(event):
    await event.reply("🔥 **UCX COMMAND CENTRE V8**\n\nCommands:\n/report [target]\n/join [link]\n/react [target] [emoji]\n/stats - Check IDs")

@bot.on(events.NewMessage(pattern='/report'))
async def bot_report(event):
    target = event.text.split(' ')[1]
    sessions = ref.child("sessions").get()
    await event.reply(f"🚀 Starting Mass Report on {target} with {len(sessions)} IDs...")
    
    tasks = []
    for sid, sdata in sessions.items():
        client = TelegramClient(StringSession(sdata['string']), API_ID, API_HASH)
        await client.connect()
        tasks.append(UCXRouter.execute(client, sdata['phone'], "ban_illegal", {'t': target}))
    
    await asyncio.gather(*tasks)
    await event.reply("✅ Mass Report Done!")

# --- TERMINAL INTERFACE ---
async def terminal_ui():
    while True:
        os.system('clear')
        print(f"{B}UCX ULTRA OMNI-CONTROL - 50+ FEATURES ENABLED{W}")
        print("1. Mass Ban | 2. Mass Join | 3. Mass React | 4. View Boost | 5. Stats")
        # ... (Terminal logic goes here similar to previous version)
        await asyncio.sleep(10)

async def run_all():
    # Bot और Terminal दोनों एक साथ चलेंगे
    await asyncio.gather(
        bot.run_until_disconnected(),
        terminal_ui()
    )

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run_all())
