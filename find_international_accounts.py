"""
Find Real International Business Accounts from Instagram
Based on popular business hashtags
"""

import os
import time
import random
import json
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired
from dotenv import load_dotenv

load_dotenv()

class InternationalAccountFinder:
    def __init__(self):
        self.client = Client()
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        
        # Popular business hashtags by category
        self.hashtags = {
            'usa_general': ['smallbusiness', 'shoplocal', 'supportsmallbusiness', 'entrepreneur', 'startup'],
            'usa_food': ['coffeeshop', 'bakery', 'foodtruck', 'restaurant', 'cafe'],
            'usa_fashion': ['boutique', 'fashionbrand', 'clothingbrand', 'jewelry'],
            'usa_creative': ['graphicdesign', 'webdesign', 'photographer', 'designer'],
            'usa_wellness': ['yogastudio', 'fitness', 'gym', 'wellness'],
            
            'uk': ['ukbusiness', 'uksmallbusiness', 'madeinbritain', 'londonbusiness'],
            'canada': ['canadianbusiness', 'madeincanada', 'torontobusiness', 'vancouverbusiness'],
            'australia': ['australianbusiness', 'ausbusiness', 'sydneybusiness', 'melbournebusiness'],
        }
    
    def login(self):
        """Login to Instagram"""
        try:
            print(f"🔐 Logging in as {self.username}...")
            
            session_file = f"session_{self.username}.json"
            if os.path.exists(session_file):
                print("📂 Loading session...")
                self.client.load_settings(session_file)
                self.client.login(self.username, self.password)
                try:
                    self.client.get_timeline_feed()
                    print("✅ Session valid!")
                    return True
                except LoginRequired:
                    print("⚠️ Session expired, re-login...")
            
            self.client.login(self.username, self.password)
            self.client.dump_settings(session_file)
            print("✅ Login successful!")
            return True
            
        except Exception as e:
            print(f"❌ Login failed: {e}")
            return False
    
    def find_accounts_by_hashtag(self, hashtag, max_accounts=20):
        """Find business accounts from a hashtag"""
        print(f"\n🔍 Searching #{hashtag}...")
        accounts = []
        
        try:
            # Get top posts from hashtag
            medias = self.client.hashtag_medias_top(hashtag, amount=30)
            
            seen_users = set()
            error_count = 0
            
            for media in medias:
                user = media.user
                username = user.username
                
                # Skip if already added
                if username in seen_users:
                    continue
                
                seen_users.add(username)
                
                # Check if it's a business account with retry
                retry_count = 0
                max_retries = 2
                
                while retry_count < max_retries:
                    try:
                        # Longer delay to avoid rate limit
                        time.sleep(random.uniform(3, 6))
                        
                        user_info = self.client.user_info(user.pk)
                        
                        # Filter criteria
                        is_business = user_info.is_business
                        is_verified = user_info.is_verified
                        follower_count = user_info.follower_count
                        
                        # We want: business accounts, not verified, 500-50K followers
                        if is_business and not is_verified and 500 <= follower_count <= 50000:
                            accounts.append({
                                'username': username,
                                'followers': follower_count,
                                'category': user_info.category if hasattr(user_info, 'category') else 'N/A',
                                'bio': user_info.biography[:50] if user_info.biography else ''
                            })
                            print(f"  ✅ Found: @{username} ({follower_count:,} followers)")
                            
                            if len(accounts) >= max_accounts:
                                return accounts
                        
                        break  # Success, exit retry loop
                        
                    except KeyError as e:
                        error_count += 1
                        retry_count += 1
                        if 'data' in str(e):
                            print(f"  ⚠️ Rate limit warning for @{username}, waiting...")
                            time.sleep(random.uniform(10, 15))
                            if retry_count >= max_retries:
                                print(f"  ⏭️ Skip @{username} after {max_retries} retries")
                                break
                        else:
                            break
                    
                    except Exception as e:
                        print(f"  ⚠️ Skip @{username}: {str(e)[:50]}")
                        break
                
                # If too many errors, stop this hashtag
                if error_count >= 5:
                    print(f"  ⚠️ Too many errors, stopping this hashtag")
                    break
            
        except Exception as e:
            print(f"  ❌ Error searching #{hashtag}: {str(e)[:100]}")
        
        return accounts
    
    def find_all_accounts(self, accounts_per_hashtag=10, categories=None):
        """Find accounts from multiple hashtags"""
        all_accounts = {}
        
        # Select categories to search
        if categories is None:
            categories = ['usa_general', 'usa_food', 'usa_fashion', 'uk', 'canada', 'australia']
        
        print("=" * 60)
        print("🌍 Finding International Business Accounts")
        print("=" * 60)
        
        for category in categories:
            if category not in self.hashtags:
                continue
            
            print(f"\n📂 Category: {category.upper()}")
            hashtags = self.hashtags[category]
            
            for hashtag in hashtags:
                accounts = self.find_accounts_by_hashtag(hashtag, accounts_per_hashtag)
                
                # Add to collection (avoid duplicates)
                for acc in accounts:
                    if acc['username'] not in all_accounts:
                        all_accounts[acc['username']] = acc
                
                # Longer delay between hashtags to avoid rate limit
                delay = random.randint(20, 30)
                print(f"  ⏳ Wait {delay}s before next hashtag...")
                time.sleep(delay)
                
                # Stop if we have enough
                if len(all_accounts) >= 300:
                    print(f"\n✅ Reached target: {len(all_accounts)} accounts")
                    break
            
            if len(all_accounts) >= 300:
                break
        
        return list(all_accounts.values())
    
    def save_to_file(self, accounts, filename='target_accounts_international.txt'):
        """Save accounts to file"""
        try:
            # Backup existing file
            if os.path.exists(filename):
                backup = filename.replace('.txt', '_old.txt')
                os.rename(filename, backup)
                print(f"📦 Backed up old file to: {backup}")
            
            # Write new file
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("# Real International Business Accounts\n")
                f.write(f"# Auto-generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total: {len(accounts)} accounts\n\n")
                
                # Group by follower count
                small = [a for a in accounts if a['followers'] < 5000]
                medium = [a for a in accounts if 5000 <= a['followers'] < 20000]
                large = [a for a in accounts if a['followers'] >= 20000]
                
                if small:
                    f.write("# === Small Businesses (500-5K followers) ===\n")
                    for acc in small:
                        f.write(f"{acc['username']}\n")
                    f.write("\n")
                
                if medium:
                    f.write("# === Medium Businesses (5K-20K followers) ===\n")
                    for acc in medium:
                        f.write(f"{acc['username']}\n")
                    f.write("\n")
                
                if large:
                    f.write("# === Larger Businesses (20K-50K followers) ===\n")
                    for acc in large:
                        f.write(f"{acc['username']}\n")
            
            print(f"\n✅ Saved {len(accounts)} accounts to: {filename}")
            
            # Save detailed JSON
            json_file = filename.replace('.txt', '_details.json')
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(accounts, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved details to: {json_file}")
            
        except Exception as e:
            print(f"❌ Error saving file: {e}")


def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║   International Business Account Finder                 ║
║   Find REAL business accounts from Instagram hashtags   ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    finder = InternationalAccountFinder()
    
    # Login
    if not finder.login():
        print("\n❌ Cannot login. Please check your credentials in .env file")
        return
    
    print("\n" + "=" * 60)
    print("OPTIONS:")
    print("1. Quick search (30-50 accounts, ~15 minutes) ← RECOMMENDED")
    print("2. Medium search (50-100 accounts, ~30 minutes)")
    print("3. Full search (100-150 accounts, ~45 minutes)")
    print("4. Custom search")
    print("=" * 60)
    print("\n⚠️ Note: Slower to avoid Instagram rate limits")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == '1':
        # Quick: 5 accounts per hashtag, 2 categories
        print("\n🚀 Quick search mode (SAFE)...")
        accounts = finder.find_all_accounts(
            accounts_per_hashtag=5,
            categories=['usa_general', 'usa_food']
        )
    
    elif choice == '2':
        # Medium: 8 accounts per hashtag, 3 categories
        print("\n🚀 Medium search mode...")
        accounts = finder.find_all_accounts(
            accounts_per_hashtag=8,
            categories=['usa_general', 'usa_food', 'uk']
        )
    
    elif choice == '3':
        # Full: 10 accounts per hashtag, 4 categories
        print("\n🚀 Full search mode...")
        accounts = finder.find_all_accounts(
            accounts_per_hashtag=10,
            categories=['usa_general', 'usa_food', 'uk', 'canada']
        )
    
    elif choice == '4':
        # Custom
        print("\nAvailable categories:")
        print("- usa_general (smallbusiness, entrepreneur, etc.)")
        print("- usa_food (coffeeshop, bakery, etc.)")
        print("- usa_fashion (boutique, clothing, etc.)")
        print("- usa_creative (design, photography, etc.)")
        print("- usa_wellness (yoga, fitness, etc.)")
        print("- uk (UK businesses)")
        print("- canada (Canadian businesses)")
        print("- australia (Australian businesses)")
        
        cats = input("\nEnter categories (comma-separated): ").strip().split(',')
        cats = [c.strip() for c in cats]
        per_tag = int(input("Accounts per hashtag (5-20): ").strip() or "10")
        
        accounts = finder.find_all_accounts(
            accounts_per_hashtag=per_tag,
            categories=cats
        )
    
    else:
        print("❌ Invalid choice")
        return
    
    # Save results
    if accounts:
        print("\n" + "=" * 60)
        print(f"📊 RESULTS: Found {len(accounts)} real business accounts")
        print("=" * 60)
        
        # Show sample
        print("\n📋 Sample accounts:")
        for acc in accounts[:10]:
            print(f"  @{acc['username']} - {acc['followers']:,} followers - {acc['category']}")
        
        if len(accounts) > 10:
            print(f"  ... and {len(accounts) - 10} more")
        
        # Save
        finder.save_to_file(accounts)
        
        print("\n" + "=" * 60)
        print("✅ DONE! You can now run the DM bot:")
        print("   python instagram_dm_bot_en.py")
        print("=" * 60)
    else:
        print("\n❌ No accounts found. Try different hashtags or check your connection.")


if __name__ == "__main__":
    main()
