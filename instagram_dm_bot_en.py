"""
Instagram DM Automation Bot for International Businesses
Automatically send messages to targeted business accounts
"""

import os
import time
import random
import json
from datetime import datetime
from typing import List, Dict
from instagrapi import Client
from instagrapi.exceptions import (
    LoginRequired, 
    ChallengeRequired, 
    PleaseWaitFewMinutes,
    UserNotFound
)
from dotenv import load_dotenv
import pandas as pd

# Load environment variables
load_dotenv()

class InstagramDMBot:
    def __init__(self):
        """Initialize Instagram DM Bot"""
        self.client = Client()
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        self.delay_min = int(os.getenv('DELAY_MIN', 30))
        self.delay_max = int(os.getenv('DELAY_MAX', 60))
        self.max_messages_per_day = int(os.getenv('MAX_MESSAGES_PER_DAY', 30))
        
        # Message template - English version
        self.message_template = """Hi there! 👋
I'm reaching out from KreativLabs, a digital agency specializing in helping small businesses and local brands elevate their online presence.

We provide services including:
✨ Custom website development
🎨 Brand identity & design
💼 Point-of-sale (POS) applications
📱 Digital transformation solutions

If you're looking to enhance your digital presence or streamline your business operations, I'd love to chat and see how we can help - no strings attached! 😊

Check out our portfolio at: https://kreativlabs.my.id/en

Looking forward to connecting!
Best regards"""
        
        # Log file
        self.log_file = 'dm_log_en.json'
        self.sent_log = self.load_log()
        
    def load_log(self) -> Dict:
        """Load log file to track sent messages"""
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {'sent': [], 'failed': [], 'last_run': None}
    
    def save_log(self):
        """Save log file"""
        self.sent_log['last_run'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.sent_log, f, indent=2, ensure_ascii=False)
    
    def login(self) -> bool:
        """Login to Instagram"""
        try:
            print(f"🔐 Logging in as {self.username}...")
            
            # Try to load session if exists
            session_file = f"session_{self.username}.json"
            if os.path.exists(session_file):
                print("📂 Loading session from file...")
                self.client.load_settings(session_file)
                self.client.login(self.username, self.password)
                
                # Check if session is valid
                try:
                    self.client.get_timeline_feed()
                    print("✅ Session valid!")
                    return True
                except LoginRequired:
                    print("⚠️ Session expired, logging in again...")
            
            # Fresh login
            self.client.login(self.username, self.password)
            
            # Save session
            self.client.dump_settings(session_file)
            print("✅ Login successful!")
            return True
            
        except ChallengeRequired as e:
            print(f"❌ Challenge required: {e}")
            print("⚠️ Instagram requires verification. Please login manually first via app/browser.")
            return False
        except Exception as e:
            print(f"❌ Login failed: {e}")
            return False
    
    def load_target_accounts(self, file_path: str) -> List[str]:
        """
        Load target accounts from file
        Supports: txt, csv, xlsx formats
        """
        try:
            if file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    # Skip empty lines and comments (#)
                    accounts = [
                        line.strip() 
                        for line in f 
                        if line.strip() and not line.strip().startswith('#')
                    ]
            
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
                # Assume first column is username
                accounts = df.iloc[:, 0].tolist()
            
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
                # Assume first column is username
                accounts = df.iloc[:, 0].tolist()
            
            else:
                print(f"❌ Unsupported file format: {file_path}")
                return []
            
            # Clean usernames (remove @ if exists)
            accounts = [acc.strip().replace('@', '') for acc in accounts if acc]
            print(f"📋 Loaded {len(accounts)} target accounts")
            return accounts
            
        except Exception as e:
            print(f"❌ Error loading target accounts: {e}")
            return []
    
    def send_dm(self, username: str) -> bool:
        """Send DM to one account"""
        try:
            # Check if already sent (check in list of sent usernames)
            sent_usernames = [entry['username'] for entry in self.sent_log['sent']]
            if username in sent_usernames:
                print(f"⏭️ Skip {username} - already sent")
                return False
            
            print(f"📤 Sending DM to @{username}...")
            
            # Get user ID
            user_id = self.client.user_id_from_username(username)
            
            # Send message
            self.client.direct_send(self.message_template, [user_id])
            
            # Log success
            self.sent_log['sent'].append({
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'success'
            })
            
            print(f"✅ Successfully sent to @{username}")
            return True
            
        except UserNotFound:
            print(f"❌ User @{username} not found")
            self.sent_log['failed'].append({
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'reason': 'User not found'
            })
            return False
            
        except PleaseWaitFewMinutes:
            print(f"⚠️ Rate limit! Instagram is asking to wait a few minutes...")
            print("⏸️ Pausing temporarily to avoid ban...")
            raise
            
        except Exception as e:
            print(f"❌ Error sending to @{username}: {e}")
            self.sent_log['failed'].append({
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'reason': str(e)
            })
            return False
    
    def run(self, target_file: str):
        """Run bot to send DMs to all targets"""
        print("=" * 60)
        print("🤖 Instagram DM Bot - KreativLabs.id (International)")
        print("=" * 60)
        
        # Login
        if not self.login():
            print("❌ Cannot login. Bot stopped.")
            return
        
        # Load target accounts
        target_accounts = self.load_target_accounts(target_file)
        if not target_accounts:
            print("❌ No target accounts found. Bot stopped.")
            return
        
        # Filter accounts that haven't been sent
        sent_usernames = [entry['username'] for entry in self.sent_log['sent']]
        remaining_accounts = [acc for acc in target_accounts if acc not in sent_usernames]
        
        print(f"\n📊 Status:")
        print(f"   Total targets: {len(target_accounts)}")
        print(f"   Already sent: {len(sent_usernames)}")
        print(f"   Remaining: {len(remaining_accounts)}")
        print(f"   Max per day: {self.max_messages_per_day}")
        
        # Limit by max messages per day
        accounts_to_send = remaining_accounts[:self.max_messages_per_day]
        
        if not accounts_to_send:
            print("\n✅ All messages have been sent!")
            return
        
        print(f"\n🚀 Will send to {len(accounts_to_send)} accounts...")
        print("=" * 60)
        
        success_count = 0
        failed_count = 0
        
        try:
            for i, username in enumerate(accounts_to_send, 1):
                print(f"\n[{i}/{len(accounts_to_send)}]", end=" ")
                
                if self.send_dm(username):
                    success_count += 1
                else:
                    failed_count += 1
                
                # Save log after each message
                self.save_log()
                
                # Random delay to avoid detection
                if i < len(accounts_to_send):
                    delay = random.randint(self.delay_min, self.delay_max)
                    print(f"⏳ Waiting {delay} seconds before next message...")
                    time.sleep(delay)
        
        except PleaseWaitFewMinutes:
            print("\n⚠️ Rate limit reached. Saving progress and stopping bot.")
            self.save_log()
        
        except KeyboardInterrupt:
            print("\n\n⚠️ Bot stopped by user.")
            self.save_log()
        
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            self.save_log()
        
        # Final summary
        print("\n" + "=" * 60)
        print("📊 SUMMARY")
        print("=" * 60)
        print(f"✅ Success: {success_count}")
        print(f"❌ Failed: {failed_count}")
        print(f"📝 Log saved at: {self.log_file}")
        print("=" * 60)


def main():
    """Main function"""
    bot = InstagramDMBot()
    
    # Change to your target accounts file path
    target_file = "target_accounts_international.txt"
    
    if not os.path.exists(target_file):
        print(f"❌ File {target_file} not found!")
        print(f"💡 Create {target_file} and add Instagram usernames (one per line)")
        return
    
    bot.run(target_file)


if __name__ == "__main__":
    main()
