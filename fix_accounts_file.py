"""
Quick fix: Convert JSON to TXT format
"""
import json

# Read JSON file
with open('target_accounts_international_details.json', 'r', encoding='utf-8') as f:
    accounts = json.load(f)

# Write to TXT file
with open('target_accounts_international.txt', 'w', encoding='utf-8') as f:
    f.write("# Real International Business Accounts\n")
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

print(f"✅ Fixed! Wrote {len(accounts)} accounts to target_accounts_international.txt")
print("\nAccounts:")
for acc in accounts:
    print(f"  - @{acc['username']} ({acc['followers']:,} followers)")
