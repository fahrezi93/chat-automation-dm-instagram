"""
Quick test script untuk verifikasi load_target_accounts
"""

# Test loading accounts
with open('target_accounts.txt', 'r', encoding='utf-8') as f:
    accounts = [
        line.strip() 
        for line in f 
        if line.strip() and not line.strip().startswith('#')
    ]

print("=" * 60)
print("📋 TEST LOAD ACCOUNTS")
print("=" * 60)
print(f"\n✅ Total akun yang berhasil di-load: {len(accounts)}")
print("\n📝 Daftar username:")
for i, username in enumerate(accounts, 1):
    print(f"   {i}. @{username}")

print("\n" + "=" * 60)
print(f"✅ Bot akan mengirim DM ke {len(accounts)} akun")
print("=" * 60)
