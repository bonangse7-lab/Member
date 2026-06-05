#!/usr/bin/env python3
# tg_tools.py - Telegram Tools សាមញ្ញប្រើ

import asyncio
import csv
import os
from datetime import datetime
from telethon import TelegramClient, events

# ========== កែប្រែត្រង់នេះ ==========
API_ID = 38824291           # ប្ដូរតាមរបស់អ្នក
API_HASH = '16ffe1826536a495ba52ebcf1de8ceae'  # ប្ដូរតាមរបស់អ្នក
GROUP_ID = -1003944709542   # Group ID របស់អ្នក
# =====================================

client = None

async def init():
    global client
    client = TelegramClient('session', API_ID, API_HASH)
    await client.start()
    print("✅ ចូលបានសម្រេច!\n")

async def scrape():
    """ទាញយកសមាជិកទាំងអស់"""
    print("📥 កំពុងទាញយកសមាជិក...")
    members = []
    async for m in client.iter_participants(GROUP_ID):
        members.append([m.id, m.username or '', m.first_name or '', m.last_name or ''])
        if len(members) % 100 == 0:
            print(f"   បាន {len(members)} នាក់...")
    
    filename = f"members_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Username', 'First Name', 'Last Name'])
        writer.writerows(members)
    
    print(f"✅ បាន {len(members)} នាក់ → {filename}\n")

async def add():
    """បន្ថែមសមាជិកម្នាក់"""
    username = input("🔍 បញ្ចូល @username: ").strip()
    try:
        user = await client.get_entity(username)
        await client.invite_to_channel(GROUP_ID, [user])
        print(f"✅ បានបន្ថែម {user.first_name}\n")
    except Exception as e:
        print(f"❌ បរាជ័យ: {e}\n")

async def add_from_file():
    """បន្ថែមពីឯកសារ usernames.txt (មួយបន្ទាត់មួយ)"""
    if not os.path.isfile('usernames.txt'):
        print("❌ រកមិនឃើញឯកសារ usernames.txt\n")
        return
    
    with open('usernames.txt', 'r') as f:
        users = [line.strip().replace('@', '') for line in f if line.strip()]
    
    print(f"📋 រកឃើញ {len(users)} គណនី")
    added = 0
    for i, username in enumerate(users, 1):
        print(f"   [{i}/{len(users)}] {username}...", end=' ')
        try:
            user = await client.get_entity(username)
            await client.invite_to_channel(GROUP_ID, [user])
            print("✅")
            added += 1
            await asyncio.sleep(2)
        except:
            print("❌")
    print(f"✅ បានបន្ថែម {added} នាក់\n")

async def monitor():
    """តាមដានសមាជិកថ្មី"""
    print("👀 កំពុងតាមដាន... (ចុច Ctrl+C ដើម្បីបញ្ឈប់)\n")
    
    @client.on(events.ChatAction)
    async def handler(event):
        if event.chat_id == GROUP_ID and (event.user_joined or event.user_added):
            user = await event.get_user()
            print(f"➕ {user.first_name} (@{user.username or 'N/A'}) បានចូល!")
            
            # រក្សាទុកក្នុងឯកសារ
            with open('joined_members.txt', 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now()},{user.id},{user.first_name},{user.username}\n")
    
    await client.run_until_disconnected()

async def get_group_id():
    """បង្ហាញ Group ID ទាំងអស់"""
    print("📋 បញ្ជីក្រុមរបស់អ្នក:\n")
    async for dialog in client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            print(f"   📌 {dialog.name}")
            print(f"      🆔 ID: {dialog.id}")
            print(f"      🔗 @{dialog.entity.username if dialog.entity.username else 'គ្មាន'}\n")

async def main():
    await init()
    
    while True:
        print("=" * 40)
        print("🔧 TELEGRAM TOOLS")
        print("=" * 40)
        print("1. ទាញយកសមាជិកទាំងអស់")
        print("2. បន្ថែមសមាជិកម្នាក់")
        print("3. បន្ថែមពីឯកសារ usernames.txt")
        print("4. តាមដានសមាជិកថ្មី")
        print("5. មើល Group ID របស់ខ្ញុំ")
        print("6. ចាកចេញ")
        print("-" * 40)
        
        choice = input("ជ្រើសរើស (1-6): ").strip()
        
        if choice == '1':
            await scrape()
        elif choice == '2':
            await add()
        elif choice == '3':
            await add_from_file()
        elif choice == '4':
            await monitor()
        elif choice == '5':
            await get_group_id()
        elif choice == '6':
            print("👋 លាហើយ!")
            break
        else:
            print("❌ ជ្រើសរើសមិនត្រឹមត្រូវ\n")
    
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
