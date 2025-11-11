"""
Instagram DM Automation Bot untuk UMKM Indonesia
Mengirim pesan otomatis ke akun UMKM yang ditargetkan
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
        
        # Message template
        self.message_template = """Halo kak! 👋

Aku liat konten kakak keren banget! Aku dari KreativLabs, tim kecil yang fokus bantu UMKM & bisnis lokal biar makin profesional secara digital.
Kita biasa bantu:
📱 Website & landing page
✨ Desain logo & brand identity
🎨 Desain feed Instagram yang konsisten
💼 Desain packaging produk

Kalau kakak lagi butuh bantuan desain atau mau buat website professional, boleh banget ngobrol-ngobrol dulu, gratis konsultasinya kok! 😊

Cek portfolio kita di: https://kreativlabs.my.id

Siapa tau bisa cocok ya kak! 🙏"""
        
        # Log file
        self.log_file = 'dm_log.json'
        self.sent_log = self.load_log()
        
    def load_log(self) -> Dict:
        """Load log file untuk tracking pesan yang sudah dikirim"""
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
        """Login ke Instagram"""
        try:
            print(f"🔐 Logging in sebagai {self.username}...")
            
            # Try to load session if exists
            session_file = f"session_{self.username}.json"
            if os.path.exists(session_file):
                print("📂 Loading session dari file...")
                self.client.load_settings(session_file)
                self.client.login(self.username, self.password)
                
                # Check if session is valid
                try:
                    self.client.get_timeline_feed()
                    print("✅ Session valid!")
                    return True
                except LoginRequired:
                    print("⚠️ Session expired, login ulang...")
            
            # Fresh login
            self.client.login(self.username, self.password)
            
            # Save session
            self.client.dump_settings(session_file)
            print("✅ Login berhasil!")
            return True
            
        except ChallengeRequired as e:
            print(f"❌ Challenge required: {e}")
            print("⚠️ Instagram meminta verifikasi. Silakan login manual dulu di aplikasi/browser.")
            return False
        except Exception as e:
            print(f"❌ Login gagal: {e}")
            return False
    
    def load_target_accounts(self, file_path: str) -> List[str]:
        """
        Load daftar akun target dari file
        Support format: txt, csv, xlsx
        """
        try:
            if file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    # Skip baris kosong dan baris komentar (#)
                    accounts = [
                        line.strip() 
                        for line in f 
                        if line.strip() and not line.strip().startswith('#')
                    ]
            
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
                # Assume kolom pertama adalah username
                accounts = df.iloc[:, 0].tolist()
            
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
                # Assume kolom pertama adalah username
                accounts = df.iloc[:, 0].tolist()
            
            else:
                print(f"❌ Format file tidak didukung: {file_path}")
                return []
            
            # Clean usernames (remove @ if exists)
            accounts = [acc.strip().replace('@', '') for acc in accounts if acc]
            print(f"📋 Loaded {len(accounts)} akun target")
            return accounts
            
        except Exception as e:
            print(f"❌ Error loading target accounts: {e}")
            return []
    
    def send_dm(self, username: str) -> bool:
        """Kirim DM ke satu akun"""
        try:
            # Check if already sent
            if username in self.sent_log['sent']:
                print(f"⏭️ Skip {username} - sudah pernah dikirim")
                return False
            
            print(f"📤 Mengirim DM ke @{username}...")
            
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
            
            print(f"✅ Berhasil kirim ke @{username}")
            return True
            
        except UserNotFound:
            print(f"❌ User @{username} tidak ditemukan")
            self.sent_log['failed'].append({
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'reason': 'User not found'
            })
            return False
            
        except PleaseWaitFewMinutes:
            print(f"⚠️ Rate limit! Instagram minta tunggu beberapa menit...")
            print("⏸️ Menghentikan sementara untuk menghindari ban...")
            raise
            
        except Exception as e:
            print(f"❌ Error mengirim ke @{username}: {e}")
            self.sent_log['failed'].append({
                'username': username,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'reason': str(e)
            })
            return False
    
    def run(self, target_file: str):
        """Run bot untuk mengirim DM ke semua target"""
        print("=" * 60)
        print("🤖 Instagram DM Bot - KreativLabs.id")
        print("=" * 60)
        
        # Login
        if not self.login():
            print("❌ Tidak bisa login. Bot dihentikan.")
            return
        
        # Load target accounts
        target_accounts = self.load_target_accounts(target_file)
        if not target_accounts:
            print("❌ Tidak ada akun target. Bot dihentikan.")
            return
        
        # Filter accounts yang belum dikirim
        sent_usernames = [entry['username'] for entry in self.sent_log['sent']]
        remaining_accounts = [acc for acc in target_accounts if acc not in sent_usernames]
        
        print(f"\n📊 Status:")
        print(f"   Total target: {len(target_accounts)}")
        print(f"   Sudah dikirim: {len(sent_usernames)}")
        print(f"   Sisa: {len(remaining_accounts)}")
        print(f"   Max per hari: {self.max_messages_per_day}")
        
        # Limit by max messages per day
        accounts_to_send = remaining_accounts[:self.max_messages_per_day]
        
        if not accounts_to_send:
            print("\n✅ Semua pesan sudah dikirim!")
            return
        
        print(f"\n🚀 Akan mengirim ke {len(accounts_to_send)} akun...")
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
                    print(f"⏳ Menunggu {delay} detik sebelum pesan berikutnya...")
                    time.sleep(delay)
        
        except PleaseWaitFewMinutes:
            print("\n⚠️ Rate limit tercapai. Simpan progress dan hentikan bot.")
            self.save_log()
        
        except KeyboardInterrupt:
            print("\n\n⚠️ Bot dihentikan oleh user.")
            self.save_log()
        
        except Exception as e:
            print(f"\n❌ Error tidak terduga: {e}")
            self.save_log()
        
        # Final summary
        print("\n" + "=" * 60)
        print("📊 RINGKASAN")
        print("=" * 60)
        print(f"✅ Berhasil: {success_count}")
        print(f"❌ Gagal: {failed_count}")
        print(f"📝 Log disimpan di: {self.log_file}")
        print("=" * 60)


def main():
    """Main function"""
    bot = InstagramDMBot()
    
    # Ganti dengan path file target accounts kamu
    target_file = "target_accounts.txt"
    
    if not os.path.exists(target_file):
        print(f"❌ File {target_file} tidak ditemukan!")
        print(f"💡 Buat file {target_file} dan isi dengan username Instagram (satu per baris)")
        return
    
    bot.run(target_file)


if __name__ == "__main__":
    main()
