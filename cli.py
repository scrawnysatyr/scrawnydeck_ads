import argparse
import sys
import scanner
import filter_manager
import urllib3

urllib3.disable_warnings()

# Ensure utf-8 output on Windows console
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def main():
    parser = argparse.ArgumentParser(
        description="ScrawnyFilter CLI - Scan website, detect banner/sticky ads & shortlinks, and patch filterlist.txt"
    )
    parser.add_argument("url", help="Target URL to scan (e.g. https://www.up-manga.com/...)")
    parser.add_argument("-o", "--output", default="adblock_filterlist.txt", help="Output filter file to auto-update/patch (default: adblock_filterlist.txt)")
    parser.add_argument("--sticky-only", action="store_true", help="Only extract sticky and floating banners")
    parser.add_argument("--json", action="store_true", help="Output raw JSON analysis")

    args = parser.parse_args()

    url = args.url.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    print(f"============================================================")
    print(f" [ScrawnyFilter] CLI Scanner")
    print(f" Target URL : {url}")
    print(f" Filter File: {args.output}")
    print(f"============================================================")
    print("Scanning webpage...")

    try:
        scan_res, _ = scanner.fetch_and_scan(url)
    except Exception as e:
        print(f"Error fetching or scanning URL: {e}", file=sys.stderr)
        sys.exit(1)

    ads = scan_res['ads']
    if args.sticky_only:
        ads = [a for a in ads if a['is_sticky']]

    print(f"Scan completed! Found {len(ads)} ads on domain '{scan_res['base_domain']}'.")
    print("-" * 60)

    # Collect rules
    rules_to_add = []
    for i, ad in enumerate(ads, 1):
        sticky_flag = "[STICKY]" if ad['is_sticky'] else ""
        print(f"[{i:02d}] {sticky_flag} {ad['type']} -> {ad['target_domain']}")
        print(f"     URL: {ad['target_url'][:80]}")
        if ad['image_url']:
            print(f"     IMG: {ad['image_url'][:80]}")
        if ad.get('nested_redirect'):
            print(f"     REDIRECT: {ad['nested_redirect']}")
        print(f"     RULES: {', '.join(ad['suggested_rules'])}")
        rules_to_add.extend(ad['suggested_rules'])

    print("-" * 60)
    # Deduplicate rules before patching
    rules_to_add = list(dict.fromkeys(rules_to_add))
    
    # Auto-patch and save to file sectioned by domain and stamped with datetime
    added_count, total_count = filter_manager.append_or_patch_rules(
        args.output,
        scan_res['base_domain'],
        rules_to_add
    )

    print(f"File updated: {args.output}")
    print(f"   + {added_count} new rule(s) added under section '[ {scan_res['base_domain']} ]'")
    print(f"   = {total_count} total rule(s) active for this domain")
    print("Done!")

if __name__ == "__main__":
    main()
