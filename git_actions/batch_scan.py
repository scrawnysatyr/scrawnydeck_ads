import os
import sys

# Ensure root folder is in sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import scanner
import filter_manager
import urllib3

urllib3.disable_warnings()

# Windows/Linux UTF-8 output safe
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

URL_LIST_FILE = os.path.join(os.path.dirname(__file__), "url.txt")
OUTPUT_FILTER_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "adblock_filterlist.txt")

def read_urls(file_path):
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return []
    urls = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                if not line.startswith("http://") and not line.startswith("https://"):
                    line = "https://" + line
                urls.append(line)
    return urls

def main():
    print("============================================================")
    print(" 🚀 GitHub Action Batch Adblock Scanner")
    print(f" URL List   : {URL_LIST_FILE}")
    print(f" Output List: {OUTPUT_FILTER_FILE}")
    print("============================================================")

    urls = read_urls(URL_LIST_FILE)
    if not urls:
        print("⚠️ No URLs found in url.txt. Exiting.")
        return

    print(f"Found {len(urls)} URL(s) to scan.\n")

    total_added_all = 0

    for idx, url in enumerate(urls, 1):
        print(f"[{idx}/{len(urls)}] Scanning: {url}")
        try:
            scan_res, _ = scanner.fetch_and_scan(url)
            ads = scan_res.get('ads', [])
            base_domain = scan_res.get('base_domain', 'unknown')

            rules = []
            for ad in ads:
                rules.extend(ad.get('suggested_rules', []))

            rules = list(dict.fromkeys(rules))

            added_count, total_count = filter_manager.append_or_patch_rules(
                OUTPUT_FILTER_FILE,
                base_domain,
                rules
            )
            print(f"     ✅ Domain [{base_domain}]: +{added_count} new rule(s). (Total: {total_count})")
            total_added_all += added_count
        except Exception as e:
            print(f"     ❌ Error scanning {url}: {e}")

    print("\n============================================================")
    print(f"🎉 Batch Scan Completed! Total new rules added across sites: {total_added_all}")
    print(f"Filter file location: {OUTPUT_FILTER_FILE}")
    print("============================================================")

if __name__ == "__main__":
    # Add root folder to sys.path so it imports scanner and filter_manager directly
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)
    main()
