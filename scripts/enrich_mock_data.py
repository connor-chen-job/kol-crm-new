#!/usr/bin/env python3
"""Enrich mock KOL data with proper regions + YouTube/Telegram platforms."""

import re
import random
random.seed(42)

# Known KOL region overrides (handle -> region)
REGION_MAP = {
    # APAC
    'cz_binance': 'APAC', 'heyibinance': 'APAC', 'justinsuntron': 'APAC',
    'SatoshiNakamoto': 'APAC', 'zhusu': 'APAC', 'CryptoHayes': 'APAC',
    'Darrenlautf': 'APAC', 'TheCryptoLark': 'APAC', 'kaborekyriecrypto': 'APAC',
    'wolfyxbt': 'APAC', 'BTCdayu': 'APAC', 'PhyrexNi': 'APAC',
    'taborekrunchbase': 'APAC', 'milesdeutscher': 'APAC',
    'lookonchain': 'APAC', 'Ashcryptoreal': 'APAC',
    # EU
    'StaniKulechov': 'EU', 'AaveAave': 'EU', 'punk6529': 'EU',
    'DefiIgnas': 'EU', 'Route2FI': 'EU', 'bancor': 'EU',
    'IvanOnTech': 'EU', 'themooncarl': 'EU', 'LayahHeilpern': 'EU',
    'MartiniGuyYT': 'EU', 'CryptoMichNL': 'EU', 'KoroushAK': 'EU',
    'MMCrypto': 'EU', 'OfficialTravlad': 'EU',
    # keep CN as is, default US as is
}

# KOLs that should also have YouTube channel
YOUTUBE_KOLS = {
    'VitalikButerin': ('Vitalik Buterin', 420000),
    'elonmusk': ('Elon Musk', 0),
    'APompliano': ('Anthony Pompliano', 580000),
    'AltcoinDailyio': ('Altcoin Daily', 1420000),
    'MMCrypto': ('MMCrypto', 1200000),
    'Ashcryptoreal': ('Ash Crypto', 380000),
    'themooncarl': ('The Moon Carl', 520000),
    'TheCryptoLark': ('The Crypto Lark', 510000),
    'IvanOnTech': ('Ivan on Tech', 490000),
    'intocryptoverse': ('Benjamin Cowen', 820000),
    'CryptoMichNL': ('Michael van de Poppe', 680000),
    'aantonop': ('Andreas Antonopoulos', 430000),
    'LayahHeilpern': ('Layah Heilpern', 180000),
    'milesdeutscher': ('Miles Deutscher', 320000),
    'CryptoGodJohn': ('Crypto God John', 210000),
    'paulbarron': ('Paul Barron Network', 310000),
    'natbrunell': ('Natalie Brunell', 160000),
    'ChicoCrypto': ('Chico Crypto', 350000),
    'MartiniGuyYT': ('Martini Guy', 190000),
    'justinsuntron': ('Justin Sun', 95000),
}

# KOLs that should also have Telegram channel
TELEGRAM_KOLS = {
    'cz_binance': ('CZ Binance', 85000),
    'CryptoHayes': ('BitMEX Arthur', 42000),
    'lookonchain': ('Lookonchain', 68000),
    'DefiIgnas': ('Ignas DeFi', 35000),
    'Route2FI': ('Route 2 FI', 28000),
    'wolfyxbt': ('杀破狼', 52000),
    'BTCdayu': ('大宇', 45000),
    'PhyrexNi': ('Phyrex', 38000),
    '0xcryptowizard': ('0xWizard', 31000),
    'heyibinance': ('Yi He', 22000),
    'justinsuntron': ('Justin Sun TG', 120000),
    'AltCryptoGems': ('AltCryptoGems', 18000),
}


def main():
    data_path = 'frontend/src/mock/data.ts'
    content = open(data_path).read()

    # 1. Fix regions
    for handle, region in REGION_MAP.items():
        # Match: handle: 'xxx', url: '...', ... and replace the region_id in the parent KOL entry
        # This is tricky with regex, so we'll do a different approach:
        # Find the line with this handle and trace back to region_id
        pattern = rf"(handle: '{handle}')"
        if pattern_match := re.search(pattern, content, re.IGNORECASE):
            pos = pattern_match.start()
            # Find the region_id before this handle (in the parent object)
            # Look backwards for region_id: 'XX'
            chunk = content[max(0, pos-500):pos]
            region_match = re.search(r"region_id: '(\w+)'", chunk)
            if region_match:
                old_region = region_match.group(0)
                new_region = f"region_id: '{region}'"
                # Replace only this specific occurrence
                full_start = max(0, pos-500) + region_match.start()
                full_end = max(0, pos-500) + region_match.end()
                content = content[:full_start] + new_region + content[full_end:]

    # 2. Add YouTube platforms to selected KOLs
    for handle, (yt_name, yt_subs) in YOUTUBE_KOLS.items():
        pattern = rf"(handle: '{handle}', url: 'https://x\.com/{handle}'.*?last_scraped_at: '[^']+', created_at: '[^']+', updated_at: null \}})"
        match = re.search(pattern, content, re.DOTALL)
        if match and yt_subs > 0:
            existing = match.group(0)
            # Generate YouTube stats
            yt_views = int(yt_subs * random.uniform(0.5, 2.0) * random.uniform(5, 15))
            yt_likes = int(yt_views * random.uniform(0.02, 0.06))
            pid = f"p-yt-{handle[:8]}"
            kid_match = re.search(rf"kol_id: '(k-\d+)'.*?handle: '{handle}'", content)
            kid = kid_match.group(1) if kid_match else 'k-000'

            yt_entry = (
                f",\n    {{ id: '{pid}', kol_id: '{kid}', platform: 'youtube', "
                f"handle: '{yt_name}', url: 'https://youtube.com/@{handle}', "
                f"followers: {yt_subs}, engagement_rate: {round(random.uniform(2.0, 6.0), 1)}, "
                f"last_post_time: '2026-03-{random.randint(18,22):02d}T{random.randint(8,20):02d}:00:00Z', "
                f"avg_views_7d: {yt_views}, avg_likes_7d: {yt_likes}, "
                f"avg_retweets_7d: null, "
                f"last_scraped_at: '2026-03-22T00:00:00Z', "
                f"created_at: '2026-01-01T00:00:00Z', updated_at: null }}"
            )
            content = content.replace(existing, existing + yt_entry)

    # 3. Add Telegram platforms
    for handle, (tg_name, tg_members) in TELEGRAM_KOLS.items():
        pattern = rf"(handle: '{handle}', url: 'https://x\.com/{handle}'.*?updated_at: null \}})"
        match = re.search(pattern, content, re.DOTALL)
        if match:
            existing_end = match.end()
            # Check if we already added a youtube entry after this
            next_chunk = content[existing_end:existing_end+10]

            pid = f"p-tg-{handle[:8]}"
            kid_match = re.search(rf"kol_id: '(k-\d+)'.*?handle: '{handle}'", content)
            kid = kid_match.group(1) if kid_match else 'k-000'

            tg_entry = (
                f",\n    {{ id: '{pid}', kol_id: '{kid}', platform: 'telegram', "
                f"handle: '{tg_name}', url: 'https://t.me/{handle}', "
                f"followers: {tg_members}, engagement_rate: {round(random.uniform(5.0, 15.0), 1)}, "
                f"last_post_time: '2026-03-{random.randint(19,22):02d}T{random.randint(6,22):02d}:00:00Z', "
                f"avg_views_7d: {int(tg_members * random.uniform(2, 8))}, avg_likes_7d: {int(tg_members * random.uniform(0.1, 0.5))}, "
                f"avg_retweets_7d: null, "
                f"last_scraped_at: '2026-03-22T00:00:00Z', "
                f"created_at: '2026-01-01T00:00:00Z', updated_at: null }}"
            )

            # Find the closing ]} of this KOL's platforms array — insert before it
            # The pattern is: ...updated_at: null },\n  ]}
            # We need to find the last platform entry and add after it
            search_from = match.start()
            # Find the next "]}" after the match
            bracket_pos = content.find('],\n  }', existing_end - 5)
            if bracket_pos == -1:
                bracket_pos = content.find(']\n  }', existing_end - 5)
            if bracket_pos > 0:
                content = content[:bracket_pos] + tg_entry + content[bracket_pos:]

    open(data_path, 'w').write(content)

    # Verify
    regions = re.findall(r"region_id: '(\w+)'", content)
    from collections import Counter
    rc = Counter(regions)
    print('Updated region distribution:')
    for r, count in rc.most_common():
        print(f'  {r}: {count}')

    platforms = re.findall(r"platform: '(\w+)'", content)
    pc = Counter(platforms)
    print(f'\nUpdated platform distribution:')
    for p, count in pc.most_common():
        print(f'  {p}: {count}')


if __name__ == '__main__':
    main()
