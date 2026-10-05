import re
from urllib.parse import urlparse, urljoin, parse_qs, unquote
from bs4 import BeautifulSoup
import requests

SHORTLINK_DOMAINS = {
    'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'cutt.ly', 'is.gd', 'buff.ly',
    'shorte.st', 'adf.ly', 'ouo.io', 'linkvertise.com', 'bc.vc', 'clk.sh', 
    'shrinkme.io', 'ibit.ly', 't.ly', 's.id', 'shorturl.at', 'rebrand.ly'
}

COMMON_SOCIAL_DOMAINS = {
    'facebook.com', 'twitter.com', 'x.com', 'instagram.com', 'discord.com',
    'youtube.com', 'tiktok.com', 'line.me', 't.me', 'telegram.org', 'pinterest.com'
}

REDIRECT_PATH_PATTERNS = [
    r'/(?:go|out|redirect|goto|jump|link|adclick|click|r)/',
    r'/(?:aff|ref|affiliate)/',
    r'/(?:banner|ads?)/',
    r'\b(?:redirect|url|target|dest|link|goto|u)=https?%3A%2F%2F',
    r'\b(?:redirect|url|target|dest|link|goto|u)=https?://'
]

AD_KEYWORD_PATTERNS = [
    r'\b(?:banner|ads?|sponsor|affiliate|slot|pgslot|casino|bet|baccarat|ufa|sexybaccarat)\b',
    r'\b(?:popunder|popup|floating|sticky[-_]?banner|sticky[-_]?ad)\b',
    r'\b(?:sidebar[-_]?ad|header[-_]?ad|footer[-_]?ad)\b',
    r'\b(?:gamble|jackpot|huay|หวย|คาสิโน|สล็อต|บาคาร่า|แทงบอล)\b'
]

# Cache to avoid re-resolving the same URL repeatedly
RESOLVE_CACHE = {}

def extract_redirect_target(url):
    """Detect if internal URL is a redirect/shortlink leading to external ad or target."""
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    for key in ['url', 'target', 'dest', 'link', 'goto', 'u', 'redirect', 'to', 'ref', 'affiliate']:
        if key in qs:
            target_val = qs[key][0]
            if target_val.startswith('http://') or target_val.startswith('https://'):
                return target_val
            elif target_val.startswith('//'):
                return 'https:' + target_val
            elif 'http' in target_val:
                match = re.search(r'https?://[^\s&"\']+', unquote(target_val))
                if match:
                    return match.group(0)
    return None

def normalize_domain(netloc):
    """Extract registered domain name lowercase."""
    if not netloc:
        return ''
    domain = netloc.lower().split(':')[0]
    if domain.startswith('www.'):
        domain = domain[4:]
    return domain

def check_live_http_redirect(url, base_domain):
    """
    If URL belongs to same domain or is a shortlink/redirect path,
    probe with a HEAD/GET request to trace if it redirects to an outside ads domain.
    """
    if url in RESOLVE_CACHE:
        return RESOLVE_CACHE[url]

    parsed = urlparse(url)
    target_domain = normalize_domain(parsed.netloc)

    # Check query param first without network
    param_dest = extract_redirect_target(url)
    if param_dest:
        dest_domain = normalize_domain(urlparse(param_dest).netloc)
        if dest_domain and dest_domain != base_domain:
            RESOLVE_CACHE[url] = (True, param_dest, dest_domain)
            return True, param_dest, dest_domain

    # If domain is same or shortlink or matches redirect path, probe live redirect
    is_candidate = (
        target_domain == base_domain and (
            any(re.search(pat, parsed.path, re.IGNORECASE) for pat in REDIRECT_PATH_PATTERNS) or
            parsed.query
        )
    ) or (target_domain in SHORTLINK_DOMAINS)

    if not is_candidate:
        RESOLVE_CACHE[url] = (False, None, None)
        return False, None, None

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Referer': f'https://{base_domain}/'
        }
        resp = requests.head(url, headers=headers, timeout=4, allow_redirects=True, verify=False)
        final_url = resp.url
        final_domain = normalize_domain(urlparse(final_url).netloc)
        if final_domain and final_domain != base_domain and not final_domain.endswith('.' + base_domain):
            RESOLVE_CACHE[url] = (True, final_url, final_domain)
            return True, final_url, final_domain
    except Exception:
        pass

    RESOLVE_CACHE[url] = (False, None, None)
    return False, None, None

def is_external_or_ad(url, base_domain):
    """Check if the URL points to external domain, shortener, or ad pattern."""
    if not url or url.startswith('javascript:') or url.startswith('#') or url.startswith('data:'):
        return False, None, 'invalid'
    
    parsed = urlparse(url)
    target_domain = normalize_domain(parsed.netloc)
    
    if not target_domain:
        # Relative link, check if it's a redirect pattern
        for pat in REDIRECT_PATH_PATTERNS:
            if re.search(pat, parsed.path, re.IGNORECASE):
                return True, None, 'internal_redirect'
        return False, None, 'internal'
    
    # Check shortener
    if target_domain in SHORTLINK_DOMAINS:
        return True, target_domain, 'shortlink'
    
    # Check external domain
    if target_domain != base_domain and not target_domain.endswith('.' + base_domain):
        if target_domain in COMMON_SOCIAL_DOMAINS:
            return True, target_domain, 'social_link'
        return True, target_domain, 'external_ad'
    
    # Internal domain with redirect path
    for pat in REDIRECT_PATH_PATTERNS:
        if re.search(pat, parsed.path, re.IGNORECASE) or re.search(pat, parsed.query, re.IGNORECASE):
            return True, target_domain, 'internal_redirect'
            
    return False, target_domain, 'internal'

def build_unique_css_selector(el, soup):
    """Generate a clean CSS selector for cosmetic hiding."""
    # Check ID
    el_id = el.get('id')
    if el_id and not re.search(r'\d{6,}', el_id):
        clean_id = el_id.strip()
        if re.match(r'^[a-zA-Z_-][a-zA-Z0-9_-]*$', clean_id):
            return f"#{clean_id}"
            
    # Check classes
    classes = el.get('class', [])
    meaningful_classes = [c for c in classes if not re.search(r'\d{6,}', c)]
    if meaningful_classes:
        tag = el.name
        class_str = '.'.join(meaningful_classes[:2])
        return f"{tag}.{class_str}"
        
    # Check href for links
    if el.name == 'a' and el.get('href'):
        href = el.get('href')
        parsed = urlparse(href)
        if parsed.netloc:
            domain = normalize_domain(parsed.netloc)
            return f'a[href*="{domain}"]'
            
    # Parent path
    parts = []
    curr = el
    while curr and curr.name and curr.name != '[document]' and len(parts) < 3:
        p_id = curr.get('id')
        if p_id and re.match(r'^[a-zA-Z_-][a-zA-Z0-9_-]*$', p_id):
            parts.insert(0, f"#{p_id}")
            break
        cls = curr.get('class', [])
        if cls:
            parts.insert(0, f"{curr.name}.{cls[0]}")
        else:
            parts.insert(0, curr.name)
        curr = curr.parent
        
    return " > ".join(parts) if parts else el.name

def build_url_based_rules(base_domain, target_url, nested_redirect_url=None):
    """
    Build clean, URL-based element hiding filters that specifically block
    any image/element wrapped in that ad URL, plus optional network rule.
    NEVER block the website's own domain or internal content links!
    """
    rules = []
    
    def extract_filter_url_token(raw_url):
        if not raw_url:
            return None
        p = urlparse(raw_url)
        netloc = normalize_domain(p.netloc)
        path = p.path.rstrip('/')
        
        # NEVER block the site's own home/domain or internal manga pages!
        if netloc == base_domain or netloc.endswith('.' + base_domain):
            # Only allow if it's an explicit redirect script path with parameters
            if not any(re.search(pat, path, re.IGNORECASE) for pat in REDIRECT_PATH_PATTERNS):
                return None
            if not path or path == '/':
                return None
            return f"{netloc}{path}"

        if not netloc:
            return None

        # External ad domain or shortlink
        if path and len(path) > 1 and len(path) < 40 and not path.endswith(('.html', '.htm', '.php')):
            return f"{netloc}{path}"
        return netloc

    token = extract_filter_url_token(target_url)
    if token:
        rules.append(f"{base_domain}##a[href*=\"{token}\"]")

    if nested_redirect_url:
        nested_token = extract_filter_url_token(nested_redirect_url)
        if nested_token and nested_token != token:
            rules.append(f"{base_domain}##a[href*=\"{nested_token}\"]")

    return rules

def scan_page_content(target_url, html_content):
    """Scan HTML and identify ad banners, sticky bars, external affiliate links, etc."""
    soup = BeautifulSoup(html_content, 'html.parser')
    base_parsed = urlparse(target_url)
    base_domain = normalize_domain(base_parsed.netloc)
    
    ads_found = []
    seen_signatures = set()
    
    # 1. Inspect all <a> anchor elements
    for a in soup.find_all('a'):
        href = a.get('href', '').strip()
        if not href or href == '#' or href.startswith('javascript:'):
            continue
            
        full_href = urljoin(target_url, href)
        is_ad, target_domain, ad_type = is_external_or_ad(full_href, base_domain)
        
        # Check inside redirect param without network
        nested_target = extract_redirect_target(full_href)

        # If it is same domain but looks like a redirect link, check if it redirects to external ads
        if not is_ad or target_domain == base_domain:
            has_redirect, final_dest, redirected_domain = check_live_http_redirect(full_href, base_domain)
            if has_redirect:
                is_ad = True
                nested_target = final_dest
                target_domain = redirected_domain
                ad_type = 'same_domain_redirect_to_ad'

        if nested_target and not target_domain:
            nested_domain = normalize_domain(urlparse(nested_target).netloc)
            if nested_domain:
                target_domain = nested_domain
                is_ad = True
                ad_type = 'redirect_target'

        # Find banner images inside the link
        img = a.find('img') or a.find('picture')
        img_src = None
        if img:
            if img.name == 'picture':
                sub_img = img.find('img')
                img_src = sub_img.get('src') or sub_img.get('data-src') if sub_img else None
            else:
                img_src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
            if img_src:
                img_src = urljoin(target_url, img_src)
                
        # Look for CSS background image in style
        style_attr = a.get('style', '')
        if not img_src and 'background' in style_attr:
            bg_match = re.search(r'url\([\'"]?(.*?)[\'"]?\)', style_attr)
            if bg_match:
                img_src = urljoin(target_url, bg_match.group(1))

        # Check if parent or container is sticky/fixed
        is_sticky = False
        sticky_role = None
        parent = a
        parent_levels = 0
        container_selector = None
        outermost_sticky_node = None

        while parent and parent.name and parent.name != '[document]' and parent_levels < 8:
            p_style = parent.get('style', '').lower()
            p_class = " ".join(parent.get('class', [])).lower()
            p_id = (parent.get('id') or '').lower()
            
            if 'fixed' in p_style or 'sticky' in p_style or 'sticky' in p_class or 'float' in p_class or 'fixed' in p_class:
                is_sticky = True
                sticky_role = 'Floating / Sticky Banner'
                outermost_sticky_node = parent
            elif ('banner' in p_class or 'banner' in p_id or 'ads' in p_class or 'ads' in p_id) and not outermost_sticky_node:
                sticky_role = 'Ad Banner Container'
                outermost_sticky_node = parent

            parent = parent.parent
            parent_levels += 1

        if outermost_sticky_node:
            container_selector = build_unique_css_selector(outermost_sticky_node, soup)

        # Check ad keywords
        link_str = f"{a.get('class', [])} {a.get('id', '')} {href}".lower()
        keyword_match = any(re.search(pat, link_str) for pat in AD_KEYWORD_PATTERNS)
        
        # Decide if this should be flagged
        if is_ad or img_src or is_sticky or keyword_match:
            # Exclude standard social links unless they are banner ads
            if ad_type == 'social_link' and not is_sticky and not ('banner' in (img_src or '').lower()):
                continue

            # Pure URL-based rule blocking the element containing that URL
            block_rules = build_url_based_rules(base_domain, full_href, nested_target)

            # If it's a sticky container, also add cosmetic rule for container so no empty floating box stays
            if container_selector and is_sticky:
                block_rules.append(f"{base_domain}##{container_selector}")

            # Also generate network block rule for external domain (ignore social domains)
            if target_domain and target_domain != base_domain and target_domain not in COMMON_SOCIAL_DOMAINS:
                block_rules.append(f"||{target_domain}^")

            selector = container_selector or build_unique_css_selector(a, soup)

            signature = (img_src or '', full_href, selector)
            if signature not in seen_signatures:
                seen_signatures.add(signature)
                
                category_label = "Sticky Banner" if is_sticky else ("Redirect Ad" if ad_type == 'same_domain_redirect_to_ad' else ("Shortlink Ad" if ad_type == 'shortlink' else ("External Ad" if ad_type == 'external_ad' else "Banner Ad")))
                
                ads_found.append({
                    'id': f"ad_{len(ads_found) + 1}",
                    'title': f"{category_label}: {target_domain or 'Local Banner'}",
                    'type': sticky_role if is_sticky else ('Image Banner' if img_src else 'Ad Link'),
                    'is_sticky': is_sticky,
                    'image_url': img_src,
                    'target_url': full_href,
                    'nested_redirect': nested_target,
                    'target_domain': target_domain or 'internal',
                    'ad_category': ad_type,
                    'selector': block_rules[0] if block_rules else selector, # URL-based selector
                    'suggested_rules': list(dict.fromkeys(block_rules))
                })

    # 2. Check iframes (ignore social domains like facebook.com)
    for iframe in soup.find_all('iframe'):
        src = iframe.get('src') or iframe.get('data-src') or ''
        full_src = urljoin(target_url, src)
        is_ad, iframe_domain, ad_type = is_external_or_ad(full_src, base_domain)
        
        # Skip legitimate social media embed iframes (Facebook plugins, Discord, Twitter, etc.)
        if iframe_domain in COMMON_SOCIAL_DOMAINS or ad_type == 'social_link':
            continue

        rules = []
        if iframe_domain and iframe_domain != base_domain:
            rules.append(f"{base_domain}##iframe[src*=\"{iframe_domain}\"]")
            rules.append(f"||{iframe_domain}^")
            
        ads_found.append({
            'id': f"ad_{len(ads_found) + 1}",
            'title': f"Embedded Iframe: {iframe_domain or 'Local'}",
            'type': 'Ad / Embed Iframe',
            'is_sticky': False,
            'image_url': None,
            'target_url': full_src,
            'nested_redirect': None,
            'target_domain': iframe_domain or 'iframe',
            'ad_category': 'iframe',
            'selector': rules[0] if rules else f"{base_domain}##iframe",
            'suggested_rules': list(dict.fromkeys(rules))
        })

    return {
        'target_url': target_url,
        'base_domain': base_domain,
        'total_ads_detected': len(ads_found),
        'ads': ads_found
    }

def fetch_and_scan(url):
    """Fetch website HTML using desktop User-Agent and run scan."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9,th;q=0.8',
        'Referer': 'https://www.google.com/'
    }
    response = requests.get(url, headers=headers, timeout=20, verify=False)
    response.encoding = response.apparent_encoding or 'utf-8'
    html = response.text
    scan_result = scan_page_content(url, html)
    return scan_result, html
