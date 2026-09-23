import os
import re
from datetime import datetime

DEFAULT_FILTER_FILE = "adblock_filterlist.txt"

def is_sticky_rule(rule_text):
    """Identify if a rule targets sticky/floating banners."""
    lower_r = rule_text.lower()
    sticky_keywords = ['sticky', 'fixed', 'float', 'bottom', 'topbar', 'header-ad', 'footer-ad']
    return any(k in lower_r for k in sticky_keywords)

def parse_filter_file(file_path):
    """
    Parse filter file preserving domains, date sub-headers, and individual rules.
    Structure:
    {
       domain: {
           date_str: [ (rule_str, timestamp_comment), ... ]
       }
    }
    """
    if not os.path.exists(file_path):
        return {}, []

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    header_lines = []
    domain_sections = {}
    current_domain = None
    current_date = None

    domain_regex = re.compile(r"^!\s*===+\s*\[\s*(.+?)\s*\]\s*===+")
    date_regex = re.compile(r"^!\s*---+\s*Date:\s*([0-9-]+)\s*---+$")

    for line in lines:
        cleaned = line.rstrip("\r\n")
        
        m_dom = domain_regex.match(cleaned)
        if m_dom:
            current_domain = m_dom.group(1).strip().lower()
            if current_domain not in domain_sections:
                domain_sections[current_domain] = {}
            current_date = "General"
            continue

        m_date = date_regex.match(cleaned)
        if m_date and current_domain:
            current_date = m_date.group(1).strip()
            if current_date not in domain_sections[current_domain]:
                domain_sections[current_domain][current_date] = []
            continue

        if current_domain:
            if not cleaned or cleaned.startswith("! Last Updated:") or cleaned.startswith("! ---"):
                continue
            
            rule_text, comment = split_rule_and_comment(cleaned)
            if rule_text:
                if current_date not in domain_sections[current_domain]:
                    domain_sections[current_domain][current_date] = []
                domain_sections[current_domain][current_date].append((rule_text, comment))
        else:
            header_lines.append(cleaned)

    return domain_sections, header_lines

def split_rule_and_comment(line):
    """Separate raw rule and any trailing inline comment."""
    cleaned = line.strip()
    if not cleaned or cleaned.startswith("!"):
        return None, None
    if " ! Added at: " in cleaned:
        parts = cleaned.split(" ! Added at: ", 1)
        return parts[0].strip(), parts[1].strip()
    return cleaned, None

def sort_rules_sticky_first(rule_items):
    """Sort rules placing sticky/floating banner rules at the very top."""
    sticky_rules = []
    other_rules = []
    for r_text, comment in rule_items:
        if is_sticky_rule(r_text):
            sticky_rules.append((r_text, comment))
        else:
            other_rules.append((r_text, comment))
    return sticky_rules + other_rules

def append_or_patch_rules(file_path, base_domain, new_rules):
    """
    Patch filter file grouped by domain, with sticky/floating rules at the TOPMOST
    of each domain list, then sub-grouped by date added.
    Only creates/updates the date section if NEW rules are actually added!
    """
    base_domain = base_domain.strip().lower()
    domain_sections, header_lines = parse_filter_file(file_path)

    existing_domain_rules = set()
    if base_domain in domain_sections:
        for d_group, rule_list in domain_sections[base_domain].items():
            for rule_text, _ in rule_list:
                existing_domain_rules.add(rule_text)

    now = datetime.now()
    today_date = now.strftime("%Y-%m-%d")
    timestamp_full = now.strftime("%Y-%m-%d %H:%M:%S")

    truly_new_rules = []
    for r in new_rules:
        r = r.strip()
        if not r or r.startswith("!"):
            continue
        if r not in existing_domain_rules:
            truly_new_rules.append(r)
            existing_domain_rules.add(r)

    # If NO new rules to add, do NOT modify the file
    if not truly_new_rules:
        total_rules = len(existing_domain_rules)
        return 0, total_rules

    if base_domain not in domain_sections:
        domain_sections[base_domain] = {}

    if today_date not in domain_sections[base_domain]:
        domain_sections[base_domain][today_date] = []

    for r in truly_new_rules:
        domain_sections[base_domain][today_date].append((r, timestamp_full))

    # Reconstruct file output with sticky rules at the TOPMOST of each domain
    output_lines = []
    if not header_lines:
        output_lines.extend([
            "! Title: ScrawnyFilter Custom Adblock List",
            "! Format: uBlock Origin / AdGuard / Brave compatible",
            "! Order: Sticky/Floating Banners placed at TOPMOST of each domain section",
            "! -------------------------------------------------------------",
            ""
        ])
    else:
        output_lines.extend(header_lines)
        if output_lines and output_lines[-1] != "":
            output_lines.append("")

    for dom in sorted(domain_sections.keys()):
        dates_dict = domain_sections[dom]
        output_lines.append(f"! ==================== [ {dom} ] ====================")
        
        # Sort dates
        for date_key in sorted(dates_dict.keys()):
            rule_items = dates_dict[date_key]
            if not rule_items:
                continue
            
            if date_key != "General":
                output_lines.append(f"! --- Date: {date_key} ---")

            # Place sticky/floating banner rules at the top of the section
            sorted_items = sort_rules_sticky_first(rule_items)

            for rule_text, comment in sorted_items:
                if comment:
                    output_lines.append(f"{rule_text} ! Added at: {comment}")
                else:
                    output_lines.append(rule_text)
            output_lines.append("") # space between date blocks

        if output_lines and output_lines[-1] == "":
            pass
        else:
            output_lines.append("")

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines).rstrip() + "\n")

    return len(truly_new_rules), len(existing_domain_rules)
