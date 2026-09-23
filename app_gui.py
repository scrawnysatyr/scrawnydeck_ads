import os
import io
import sys
import threading
import requests
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import scanner
import filter_manager
import urllib3

urllib3.disable_warnings()

# Theme Colors
BG_DARK = "#0f172a"
BG_CARD = "#1e293b"
BG_CARD_BLOCKED = "#450a0a"
BG_INPUT = "#334155"
TEXT_WHITE = "#f8fafc"
TEXT_MUTED = "#94a3b8"
ACCENT = "#6366f1"
SUCCESS = "#10b981"
DANGER = "#ef4444"
WARNING = "#f59e0b"

class NativeFilterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ScrawnyFilter Studio - Native Adblock Generator")
        self.geometry("1280x820")
        self.minsize(1000, 650)
        self.configure(bg=BG_DARK)

        self.current_scan_data = None
        self.blocked_ad_ids = set()
        self.image_cache = {}
        self.preview_mode = tk.StringVar(value="after") # "before" or "after"

        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TLabel", background=BG_DARK, foreground=TEXT_WHITE, font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=BG_DARK, foreground=TEXT_WHITE, font=("Segoe UI", 13, "bold"))
        style.configure("Muted.TLabel", background=BG_DARK, foreground=TEXT_MUTED, font=("Segoe UI", 9))
        
        style.configure("TButton", font=("Segoe UI", 9, "bold"), background=BG_INPUT, foreground=TEXT_WHITE, borderwidth=0, padding=6)
        style.map("TButton", background=[("active", ACCENT)])

        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background=ACCENT, foreground="#ffffff", padding=8)
        style.map("Primary.TButton", background=[("active", "#4f46e5")])

        style.configure("Success.TButton", font=("Segoe UI", 9, "bold"), background=SUCCESS, foreground="#ffffff", padding=6)
        style.map("Success.TButton", background=[("active", "#059669")])

        style.configure("Danger.TButton", font=("Segoe UI", 9, "bold"), background=DANGER, foreground="#ffffff", padding=6)
        style.map("Danger.TButton", background=[("active", "#dc2626")])

    def build_ui(self):
        # 1. Top Header & Search Bar
        top_frame = tk.Frame(self, bg=BG_DARK, pady=12, padx=16)
        top_frame.pack(fill=tk.X)

        title_lbl = tk.Label(top_frame, text="🛡️ ScrawnyFilter - Native Adblock Studio", font=("Segoe UI", 15, "bold"), bg=BG_DARK, fg=TEXT_WHITE)
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(top_frame, text="Scan web pages, detect image ads, sticky bars & shortlinks, toggle adblock preview, and export rules.", font=("Segoe UI", 9), bg=BG_DARK, fg=TEXT_MUTED)
        subtitle_lbl.pack(anchor="w", pady=(2, 10))

        # URL Input Row
        search_box = tk.Frame(top_frame, bg=BG_DARK)
        search_box.pack(fill=tk.X)

        url_lbl = tk.Label(search_box, text="URL:", font=("Segoe UI", 10, "bold"), bg=BG_DARK, fg=TEXT_WHITE)
        url_lbl.pack(side=tk.LEFT, padx=(0, 8))

        self.url_var = tk.StringVar(value="https://www.up-manga.com/the-dark-swordsman-returns-%e0%b8%95%e0%b8%ad%e0%b8%99%e0%b8%97%e0%b8%b5%e0%b9%88-2/")
        self.url_entry = tk.Entry(search_box, textvariable=self.url_var, font=("Segoe UI", 10), bg=BG_INPUT, fg=TEXT_WHITE, insertbackground="white", relief="flat")
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6, padx=(0, 10))

        self.scan_btn = tk.Button(search_box, text="⚡ Scan Website", font=("Segoe UI", 10, "bold"), bg=ACCENT, fg="white", activebackground="#4f46e5", activeforeground="white", relief="flat", padx=16, pady=4, cursor="hand2", command=self.on_start_scan)
        self.scan_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.auto_save_var = tk.BooleanVar(value=True)
        self.auto_save_chk = tk.Checkbutton(search_box, text="💾 Auto-Save to Filterlist (.txt)", variable=self.auto_save_var, bg=BG_DARK, fg=TEXT_WHITE, selectcolor=BG_INPUT, activebackground=BG_DARK, activeforeground=TEXT_WHITE, font=("Segoe UI", 9, "bold"))
        self.auto_save_chk.pack(side=tk.LEFT, padx=(0, 10))

        self.export_btn = tk.Button(search_box, text="📥 Export As...", font=("Segoe UI", 10, "bold"), bg=SUCCESS, fg="white", activebackground="#059669", activeforeground="white", relief="flat", padx=14, pady=4, cursor="hand2", command=self.on_export_rules)
        self.export_btn.pack(side=tk.LEFT)

        # 2. Main Content Split View (Left: Detected Ads, Right: Before/After Adblock Preview)
        content_paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg="#1e293b", sashwidth=4, bd=0)
        content_paned.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))

        # --- LEFT PANEL: Ads List ---
        left_panel = tk.Frame(content_paned, bg=BG_DARK)
        content_paned.add(left_panel, width=540)

        left_header = tk.Frame(left_panel, bg=BG_DARK, pady=6)
        left_header.pack(fill=tk.X)

        self.ads_count_lbl = tk.Label(left_header, text="🎯 Detected Ads (0)", font=("Segoe UI", 11, "bold"), bg=BG_DARK, fg=TEXT_WHITE)
        self.ads_count_lbl.pack(side=tk.LEFT)

        btn_block_all = tk.Button(left_header, text="Block All", font=("Segoe UI", 8, "bold"), bg=BG_INPUT, fg=TEXT_WHITE, relief="flat", padx=8, pady=2, cursor="hand2", command=lambda: self.toggle_all(True))
        btn_block_all.pack(side=tk.RIGHT, padx=4)

        btn_clear_all = tk.Button(left_header, text="Clear All", font=("Segoe UI", 8, "bold"), bg=BG_INPUT, fg=TEXT_WHITE, relief="flat", padx=8, pady=2, cursor="hand2", command=lambda: self.toggle_all(False))
        btn_clear_all.pack(side=tk.RIGHT, padx=4)

        # Scrollable canvas for ad cards
        canvas_frame = tk.Frame(left_panel, bg=BG_DARK)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.cards_canvas = tk.Canvas(canvas_frame, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=self.cards_canvas.yview)
        self.cards_container = tk.Frame(self.cards_canvas, bg=BG_DARK)

        self.cards_container.bind("<Configure>", lambda e: self.cards_canvas.configure(scrollregion=self.cards_canvas.bbox("all")))
        self.cards_window = self.cards_canvas.create_window((0, 0), window=self.cards_container, anchor="nw")
        self.cards_canvas.configure(yscrollcommand=scrollbar.set)

        self.cards_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.cards_canvas.bind('<Configure>', lambda e: self.cards_canvas.itemconfig(self.cards_window, width=e.width))
        self.cards_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Initial Empty State
        self.empty_label = tk.Label(self.cards_container, text="No ads scanned yet.\nEnter URL and click 'Scan Website' above.", font=("Segoe UI", 11), bg=BG_DARK, fg=TEXT_MUTED, pady=80)
        self.empty_label.pack(fill=tk.BOTH, expand=True)

        # --- RIGHT PANEL: Before / After Preview & Active Rules ---
        right_panel = tk.Frame(content_paned, bg=BG_DARK)
        content_paned.add(right_panel)

        right_header = tk.Frame(right_panel, bg=BG_DARK, pady=6)
        right_header.pack(fill=tk.X)

        toggle_frame = tk.Frame(right_header, bg="#1e293b", padx=3, pady=3)
        toggle_frame.pack(side=tk.LEFT)

        self.btn_before = tk.Button(toggle_frame, text="Original Page (Before)", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg=TEXT_MUTED, relief="flat", padx=12, pady=4, cursor="hand2", command=lambda: self.switch_mode("before"))
        self.btn_before.pack(side=tk.LEFT)

        self.btn_after = tk.Button(toggle_frame, text="🛡️ Adblocked (After)", font=("Segoe UI", 9, "bold"), bg=ACCENT, fg="white", relief="flat", padx=12, pady=4, cursor="hand2", command=lambda: self.switch_mode("after"))
        self.btn_after.pack(side=tk.LEFT)

        self.mode_status_lbl = tk.Label(right_header, text="Showing adblocked preview (blocked elements hidden)", font=("Segoe UI", 9), bg=BG_DARK, fg="#38bdf8")
        self.mode_status_lbl.pack(side=tk.RIGHT)

        # Notebook tabs on right: 1) Simulation View, 2) Filter Rules List
        notebook = ttk.Notebook(right_panel)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        # Tab 1: Visual Representation
        self.sim_tab = tk.Frame(notebook, bg=BG_CARD)
        notebook.add(self.sim_tab, text="  👁️ Live Adblock Visualizer  ")

        self.sim_canvas = tk.Canvas(self.sim_tab, bg=BG_CARD, highlightthickness=0)
        sim_scrollbar = tk.Scrollbar(self.sim_tab, orient="vertical", command=self.sim_canvas.yview)
        self.sim_container = tk.Frame(self.sim_canvas, bg=BG_CARD)

        self.sim_container.bind("<Configure>", lambda e: self.sim_canvas.configure(scrollregion=self.sim_canvas.bbox("all")))
        self.sim_window = self.sim_canvas.create_window((0, 0), window=self.sim_container, anchor="nw")
        self.sim_canvas.configure(yscrollcommand=sim_scrollbar.set)

        self.sim_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sim_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.sim_canvas.bind('<Configure>', lambda e: self.sim_canvas.itemconfig(self.sim_window, width=e.width))

        self.sim_empty = tk.Label(self.sim_container, text="Run a scan to simulate webpage elements and before/after blocking.", font=("Segoe UI", 11), bg=BG_CARD, fg=TEXT_MUTED, pady=80)
        self.sim_empty.pack(fill=tk.BOTH, expand=True)

        # Tab 2: Raw Filter Rules Output
        rules_tab = tk.Frame(notebook, bg=BG_CARD, padx=12, pady=12)
        notebook.add(rules_tab, text="  📋 Generated Rules (uBlock / AdGuard)  ")

        rules_top = tk.Frame(rules_tab, bg=BG_CARD)
        rules_top.pack(fill=tk.X, pady=(0, 6))

        self.rules_summary_lbl = tk.Label(rules_top, text="Active Filter Rules: 0", font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=TEXT_WHITE)
        self.rules_summary_lbl.pack(side=tk.LEFT)

        copy_btn = tk.Button(rules_top, text="📋 Copy Rules to Clipboard", font=("Segoe UI", 8, "bold"), bg=BG_INPUT, fg=TEXT_WHITE, relief="flat", padx=10, pady=3, cursor="hand2", command=self.copy_rules_clipboard)
        copy_btn.pack(side=tk.RIGHT)

        self.rules_text = tk.Text(rules_tab, bg="#0b0f19", fg="#38bdf8", insertbackground="white", font=("Consolas", 10), wrap="none", relief="flat", padx=10, pady=10)
        rules_scroll_y = tk.Scrollbar(rules_tab, orient="vertical", command=self.rules_text.yview)
        self.rules_text.configure(yscrollcommand=rules_scroll_y.set)
        self.rules_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        rules_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Status Bar
        self.status_bar = tk.Label(self, text="Ready", font=("Segoe UI", 9), bg="#0b0f19", fg=TEXT_MUTED, anchor="w", padx=16, pady=4)
        self.status_bar.pack(fill=tk.X)

    def _on_mousewheel(self, event):
        self.cards_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_start_scan(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a valid website URL.")
            return

        self.scan_btn.config(state="disabled", text="⏳ Scanning...")
        self.status_bar.config(text=f"Fetching and scanning: {url} ...", fg="#38bdf8")

        # Run scan in background thread so UI doesn't freeze
        threading.Thread(target=self._scan_worker, args=(url,), daemon=True).start()

    def _scan_worker(self, url):
        try:
            if not url.startswith("http://") and not url.startswith("https://"):
                url = "https://" + url

            result, html = scanner.fetch_and_scan(url)
            self.after(0, lambda: self._on_scan_completed(result))
        except Exception as e:
            self.after(0, lambda: self._on_scan_failed(str(e)))

    def _on_scan_failed(self, err_msg):
        self.scan_btn.config(state="normal", text="⚡ Scan Website")
        self.status_bar.config(text=f"Scan failed: {err_msg}", fg=DANGER)
        messagebox.showerror("Scan Error", f"Failed to scan site:\n{err_msg}")

    def _on_scan_completed(self, result):
        self.scan_btn.config(state="normal", text="⚡ Scan Website")
        self.current_scan_data = result
        self.blocked_ad_ids = set(ad['id'] for ad in result['ads']) # block all by default
        
        self.ads_count_lbl.config(text=f"🎯 Detected Ads ({len(result['ads'])})")
        self.status_bar.config(text=f"Scan complete: {result['total_ads_detected']} ads detected on {result['base_domain']}.", fg=SUCCESS)

        self.render_cards()
        self.update_preview()
        self.update_rules_text()

        if self.auto_save_var.get():
            self.auto_save_rules()

    def render_cards(self):
        for widget in self.cards_container.winfo_children():
            widget.destroy()

        if not self.current_scan_data or not self.current_scan_data['ads']:
            tk.Label(self.cards_container, text="No ads detected on this page.", font=("Segoe UI", 11), bg=BG_DARK, fg=TEXT_MUTED, pady=80).pack()
            return

        for ad in self.current_scan_data['ads']:
            ad_id = ad['id']
            is_blocked = ad_id in self.blocked_ad_ids

            card = tk.Frame(self.cards_container, bg=BG_CARD_BLOCKED if is_blocked else BG_CARD, pady=10, padx=12, highlightthickness=1, highlightbackground=DANGER if is_blocked else "#334155")
            card.pack(fill=tk.X, expand=True, pady=6, padx=4)

            # Header inside card
            head = tk.Frame(card, bg=card['bg'])
            head.pack(fill=tk.X)

            badge_text = "📌 STICKY BANNER" if ad['is_sticky'] else ("🔗 SHORTLINK AD" if ad['ad_category'] == 'shortlink' else "🖼️ BANNER AD")
            badge_color = DANGER if ad['is_sticky'] else ("#a855f7" if ad['ad_category'] == 'shortlink' else WARNING)
            
            badge_lbl = tk.Label(head, text=badge_text, font=("Segoe UI", 7, "bold"), bg=badge_color, fg="white", padx=4, pady=1)
            badge_lbl.pack(side=tk.LEFT)

            id_lbl = tk.Label(head, text=f"#{ad_id}", font=("Consolas", 8), bg=card['bg'], fg=TEXT_MUTED)
            id_lbl.pack(side=tk.RIGHT)

            # Thumbnail placeholder / image
            if ad['image_url']:
                img_frame = tk.Frame(card, bg="#000000", height=60)
                img_frame.pack(fill=tk.X, pady=6)

                img_lbl = tk.Label(img_frame, text="⏳ Loading image...", bg="#000000", fg=TEXT_MUTED, font=("Segoe UI", 8))
                img_lbl.pack(fill=tk.BOTH, expand=True, pady=10)

                # Fetch image async
                threading.Thread(target=self._load_image_async, args=(ad['image_url'], img_lbl), daemon=True).start()

            # Domain & URL
            domain_lbl = tk.Label(card, text=f"Target: {ad['target_domain']}", font=("Segoe UI", 9, "bold"), bg=card['bg'], fg=TEXT_WHITE, anchor="w")
            domain_lbl.pack(fill=tk.X, pady=(2, 0))

            url_lbl = tk.Label(card, text=ad['target_url'], font=("Segoe UI", 8), bg=card['bg'], fg=TEXT_MUTED, anchor="w")
            url_lbl.pack(fill=tk.X)

            if ad.get('nested_redirect'):
                red_lbl = tk.Label(card, text=f"↳ Redirect: {ad['nested_redirect']}", font=("Segoe UI", 8), bg=card['bg'], fg=WARNING, anchor="w")
                red_lbl.pack(fill=tk.X)

            # Selector
            sel_lbl = tk.Label(card, text=f"Selector: {ad['selector']}", font=("Consolas", 8), bg=card['bg'], fg="#38bdf8", anchor="w")
            sel_lbl.pack(fill=tk.X, pady=(2, 6))

            # Action button
            btn_text = "✓ In Blocklist (Click to Allow)" if is_blocked else "+ Add to Blocklist"
            btn_bg = DANGER if is_blocked else BG_INPUT
            toggle_btn = tk.Button(card, text=btn_text, font=("Segoe UI", 8, "bold"), bg=btn_bg, fg="white", activebackground=ACCENT, relief="flat", padx=10, pady=3, cursor="hand2", command=lambda a_id=ad_id: self.toggle_ad(a_id))
            toggle_btn.pack(anchor="e")

    def _load_image_async(self, img_url, label_widget):
        try:
            if img_url in self.image_cache:
                photo = self.image_cache[img_url]
                self.after(0, lambda: self._apply_image_label(label_widget, photo))
                return

            resp = requests.get(img_url, timeout=6, verify=False)
            if resp.status_code == 200:
                raw_img = Image.open(io.BytesIO(resp.content))
                raw_img.thumbnail((380, 80))
                photo = ImageTk.PhotoImage(raw_img)
                self.image_cache[img_url] = photo
                self.after(0, lambda: self._apply_image_label(label_widget, photo))
            else:
                self.after(0, lambda: label_widget.config(text=f"[Image: {os.path.basename(img_url[:30])}]"))
        except Exception:
            self.after(0, lambda: label_widget.config(text=f"[Image banner: {img_url[:40]}...]"))

    def _apply_image_label(self, label_widget, photo):
        try:
            label_widget.config(image=photo, text="")
            label_widget.image = photo
        except Exception:
            pass

    def toggle_ad(self, ad_id):
        if ad_id in self.blocked_ad_ids:
            self.blocked_ad_ids.remove(ad_id)
        else:
            self.blocked_ad_ids.add(ad_id)
        self.render_cards()
        self.update_preview()
        self.update_rules_text()

    def toggle_all(self, block):
        if not self.current_scan_data:
            return
        if block:
            self.blocked_ad_ids = set(ad['id'] for ad in self.current_scan_data['ads'])
        else:
            self.blocked_ad_ids.clear()
        self.render_cards()
        self.update_preview()
        self.update_rules_text()

    def switch_mode(self, mode):
        self.preview_mode.set(mode)
        if mode == "before":
            self.btn_before.config(bg=ACCENT, fg="white")
            self.btn_after.config(bg="#1e293b", fg=TEXT_MUTED)
            self.mode_status_lbl.config(text="Original mode: All ads and sticky bars visible", fg=WARNING)
        else:
            self.btn_after.config(bg=ACCENT, fg="white")
            self.btn_before.config(bg="#1e293b", fg=TEXT_MUTED)
            self.mode_status_lbl.config(text="Adblock mode: Blocked banners and sticky containers hidden", fg="#38bdf8")
        self.update_preview()

    def update_preview(self):
        for widget in self.sim_container.winfo_children():
            widget.destroy()

        if not self.current_scan_data:
            tk.Label(self.sim_container, text="Run a scan to simulate webpage elements and before/after blocking.", font=("Segoe UI", 11), bg=BG_CARD, fg=TEXT_MUTED, pady=80).pack()
            return

        mode = self.preview_mode.get()
        ads = self.current_scan_data['ads']

        # Header of simulated page
        header_bar = tk.Frame(self.sim_container, bg="#0f172a", pady=8, padx=12)
        header_bar.pack(fill=tk.X, pady=(0, 10))
        tk.Label(header_bar, text=f"🌐 Simulated Website Layout: {self.current_scan_data['base_domain']}", font=("Segoe UI", 10, "bold"), bg="#0f172a", fg=TEXT_WHITE).pack(side=tk.LEFT)
        tk.Label(header_bar, text=f"Mode: {'ORIGINAL (UNFILTERED)' if mode == 'before' else 'ADBLOCKED (FILTER APPLIED)'}", font=("Segoe UI", 9, "bold"), bg="#0f172a", fg=WARNING if mode == 'before' else SUCCESS).pack(side=tk.RIGHT)

        # Content blocks simulation
        shown_count = 0
        hidden_count = 0

        for i, ad in enumerate(ads):
            is_blocked = ad['id'] in self.blocked_ad_ids

            if mode == "after" and is_blocked:
                hidden_count += 1
                continue # Element is hidden by cosmetic rule!

            shown_count += 1
            # Render visible ad box
            box_bg = "#3b0764" if ad['is_sticky'] else "#1e1b4b"
            border_c = DANGER if ad['is_sticky'] else ACCENT
            box = tk.Frame(self.sim_container, bg=box_bg, pady=8, padx=12, highlightthickness=1, highlightbackground=border_c)
            box.pack(fill=tk.X, expand=True, pady=4, padx=8)

            role_prefix = "📌 [STICKY FLOATING AD]" if ad['is_sticky'] else "🖼️ [BANNER AD]"
            lbl = tk.Label(box, text=f"{role_prefix} -> {ad['target_domain']}", font=("Segoe UI", 9, "bold"), bg=box_bg, fg=TEXT_WHITE, anchor="w")
            lbl.pack(fill=tk.X)

            sub_lbl = tk.Label(box, text=f"URL: {ad['target_url'][:85]}...", font=("Segoe UI", 8), bg=box_bg, fg=TEXT_MUTED, anchor="w")
            sub_lbl.pack(fill=tk.X)

            # If user has an image cached, display it
            if ad['image_url'] and ad['image_url'] in self.image_cache:
                img_lbl = tk.Label(box, image=self.image_cache[ad['image_url']], bg="#000000")
                img_lbl.image = self.image_cache[ad['image_url']]
                img_lbl.pack(pady=4)

        summary_box = tk.Frame(self.sim_container, bg="#0f172a", pady=12, padx=12)
        summary_box.pack(fill=tk.X, pady=16, padx=8)

        if mode == "after":
            res_text = f"🛡️ Simulation Result: {hidden_count} ad elements hidden / blocked. ({shown_count} allowed elements remaining)"
            color = SUCCESS
        else:
            res_text = f"⚠️ Original Page: All {shown_count} ad banners and sticky elements are visible."
            color = WARNING

        tk.Label(summary_box, text=res_text, font=("Segoe UI", 10, "bold"), bg="#0f172a", fg=color).pack()

    def get_active_rules(self):
        if not self.current_scan_data:
            return []
        sticky_rules = []
        normal_rules = []
        seen = set()
        
        # Prioritize ads marked as sticky
        for ad in self.current_scan_data['ads']:
            if ad['id'] in self.blocked_ad_ids:
                for r in ad['suggested_rules']:
                    if r not in seen:
                        seen.add(r)
                        if ad['is_sticky'] or filter_manager.is_sticky_rule(r):
                            sticky_rules.append(r)
                        else:
                            normal_rules.append(r)
        return sticky_rules + normal_rules

    def update_rules_text(self):
        rules = self.get_active_rules()
        self.rules_summary_lbl.config(text=f"Active Filter Rules: {len(rules)}")
        self.rules_text.delete("1.0", tk.END)

        if not rules:
            self.rules_text.insert(tk.END, "! No rules generated yet. Select ads on the left.")
            return

        header = [
            f"! Title: Custom Ad Filterlist ({self.current_scan_data['base_domain'] if self.current_scan_data else 'Generic'})",
            f"! Generated by: ScrawnyFilter Native Studio",
            f"! Format: uBlock Origin / AdGuard / Brave compatible",
            f"! Total Rules: {len(rules)}",
            "! ----------------------------------------------------------------",
            ""
        ]
        self.rules_text.insert(tk.END, "\n".join(header + rules))

    def copy_rules_clipboard(self):
        rules = self.get_active_rules()
        if not rules:
            messagebox.showinfo("Clipboard", "No rules to copy.")
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(rules))
        messagebox.showinfo("Clipboard", "Filter rules copied to clipboard!")

    def auto_save_rules(self):
        if not self.current_scan_data:
            return
        rules = self.get_active_rules()
        if not rules:
            return
        base_domain = self.current_scan_data['base_domain']
        file_path = "adblock_filterlist.txt"
        added_count, total_count = filter_manager.append_or_patch_rules(file_path, base_domain, rules)
        self.status_bar.config(
            text=f"Auto-saved: {added_count} new rule(s) patched to {file_path} under [{base_domain}]. Total: {total_count}",
            fg=SUCCESS
        )

    def on_export_rules(self):
        rules = self.get_active_rules()
        if not rules:
            messagebox.showwarning("Export", "Please select at least one ad to export rules.")
            return

        domain = self.current_scan_data['base_domain'] if self.current_scan_data else "filterlist"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"{domain}_filterlist.txt",
            filetypes=[("Text Filterlist", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            header = [
                f"! Title: Custom Ad Filterlist ({domain})",
                f"! Generated by: ScrawnyFilter Native Studio",
                f"! Format: uBlock Origin / AdGuard / Brave compatible",
                f"! Total Rules: {len(rules)}",
                "! ----------------------------------------------------------------",
                ""
            ]
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(header + rules))
            messagebox.showinfo("Success", f"Filter list exported successfully to:\n{file_path}")

def main():
    app = NativeFilterApp()
    app.mainloop()

if __name__ == "__main__":
    main()
