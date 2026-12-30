#!/usr/bin/env python3
"""
punkWeb 2.1 — Ultra-Lightweight Modern Web Browser (WebKit2 4.1 + GTK3)
Chrome-style top tab strip, crisp symbolic vector icons, high-contrast Dark/Light themes,
built-in Ad & Tracker Blocker, Private Tabs, DevTools, Bookmarks, Find-in-Page, and live RAM meter.
"""

import html
import json
import os
import sys
import urllib.parse

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gdk, GLib, Gtk, Pango, WebKit2

CONFIG_DIR = os.path.expanduser("~/.config/punkweb")
BOOKMARKS_FILE = os.path.join(CONFIG_DIR, "bookmarks.json")
DOWNLOADS_DIR = os.path.expanduser("~/Downloads")

DEFAULT_BOOKMARKS = [
    {"name": "Google", "url": "https://www.google.es"},
    {"name": "DuckDuckGo", "url": "https://duckduckgo.com"},
    {"name": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Linux"},
    {"name": "Hacker News", "url": "https://news.ycombinator.com"},
    {"name": "YouTube", "url": "https://www.youtube.com"},
    {"name": "punk GitHub", "url": "https://github.com/punklang-dev/punk"},
]

TRACKER_DOMAINS = (
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "google-analytics.com",
    "googletagmanager.com",
    "adservice.google.",
    "pagead2.googlesyndication.com",
    "connect.facebook.net",
    "pixel.facebook.com",
    "analytics.twitter.com",
    "ads-twitter.com",
    "amazon-adsystem.com",
    "taboola.com",
    "outbrain.com",
    "scorecardresearch.com",
    "quantserve.com",
    "criteo.com",
    "hotjar.com",
    "mixpanel.com",
    "segment.io",
)

DARK_CSS = b"""
window, .background { background-color: #0b1120; color: #e2e8f0; }

/* Row 0: Chrome-style Top Tab Strip */
.tabstrip-box {
    background-color: #090e1a;
    padding: 6px 8px 0 8px;
    border-bottom: 1px solid #1e293b;
}
.tab-pill {
    background-color: #131c2e;
    color: #94a3b8;
    border: 1px solid #1e293b;
    border-bottom: none;
    border-radius: 10px 10px 0 0;
    padding: 5px 8px 5px 12px;
    margin-right: 4px;
    min-height: 28px;
}
.tab-pill:hover { background-color: #1b2740; color: #e2e8f0; }
.tab-pill.active-tab {
    background-color: #1e293b;
    color: #ffffff;
    border-color: #334155;
    border-top: 2px solid #3b82f6;
    font-weight: 600;
}
.tab-pill.private-tab.active-tab {
    border-top: 2px solid #a855f7;
    background-color: #261b3a;
}
button.tab-close-btn {
    background: transparent;
    color: #64748b;
    border: none;
    border-radius: 50%;
    padding: 1px 4px;
    min-width: 18px;
    min-height: 18px;
}
button.tab-close-btn:hover { background-color: #ef4444; color: #ffffff; }
button.new-tab-btn {
    background-color: #131c2e;
    color: #cbd5e1;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 4px 8px;
    margin-bottom: 4px;
    min-width: 28px;
    min-height: 26px;
}
button.new-tab-btn:hover { background-color: #2563eb; color: #ffffff; border-color: #3b82f6; }

/* Row 1: Navigation Toolbar (seamlessly joins active tab) */
.toolbar-box {
    background-color: #1e293b;
    border-bottom: 1px solid #334155;
    padding: 7px 10px;
}
.omnibox-wrap {
    background-color: #0f172a;
    border: 1.5px solid #334155;
    border-radius: 18px;
    padding: 0 10px;
}
.omnibox-wrap:focus-within {
    border-color: #3b82f6;
    background-color: #0b1120;
}
entry.omnibox {
    background: transparent;
    color: #f8fafc;
    border: none;
    box-shadow: none;
    padding: 5px 6px;
    min-height: 26px;
    font-size: 13px;
}
.lock-https { color: #22c55e; }
.lock-http  { color: #f59e0b; }

button.nav-btn {
    background: transparent;
    color: #cbd5e1;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 5px 8px;
    min-width: 30px;
    min-height: 30px;
}
button.nav-btn:hover { background-color: #334155; color: #ffffff; }
button.nav-btn:disabled { color: #475569; }

button.shield-on {
    background-color: #064e3b;
    color: #6ee7b7;
    border: 1px solid #10b981;
    border-radius: 14px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 700;
}
button.shield-on:hover { background-color: #065f46; }
button.shield-off {
    background-color: #334155;
    color: #94a3b8;
    border: 1px solid #475569;
    border-radius: 14px;
    padding: 3px 10px;
    font-size: 12px;
}

/* Row 2: Bookmarks Bar */
.bookmarks-box {
    background-color: #162032;
    border-bottom: 1px solid #263449;
    padding: 4px 10px;
}
button.bm-btn {
    background-color: #1e293b;
    color: #cbd5e1;
    border: 1px solid #2d3c54;
    border-radius: 6px;
    padding: 2px 10px;
    font-size: 12px;
}
button.bm-btn:hover { background-color: #2563eb; color: #ffffff; border-color: #3b82f6; }

/* Progress, Find, Status */
progressbar trough { background-color: #1e293b; min-height: 3px; }
progressbar progress { background-color: #3b82f6; min-height: 3px; }
.find-box { background-color: #1e293b; border-top: 1px solid #334155; padding: 6px 12px; }
.status-box {
    background-color: #090e1a;
    border-top: 1px solid #1e293b;
    padding: 3px 12px;
    color: #94a3b8;
    font-size: 11px;
}
.ram-badge {
    background-color: #131c2e;
    color: #38bdf8;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 1px 8px;
    font-weight: 600;
}
"""

LIGHT_CSS = b"""
window, .background { background-color: #f8fafc; color: #0f172a; }

/* Row 0: Chrome-style Top Tab Strip */
.tabstrip-box {
    background-color: #dce3ec;
    padding: 6px 8px 0 8px;
    border-bottom: 1px solid #cbd5e1;
}
.tab-pill {
    background-color: #e8eef5;
    color: #475569;
    border: 1px solid #cbd5e1;
    border-bottom: none;
    border-radius: 10px 10px 0 0;
    padding: 5px 8px 5px 12px;
    margin-right: 4px;
    min-height: 28px;
}
.tab-pill:hover { background-color: #f1f5f9; color: #0f172a; }
.tab-pill.active-tab {
    background-color: #ffffff;
    color: #0f172a;
    border-color: #cbd5e1;
    border-top: 2px solid #2563eb;
    font-weight: 600;
}
.tab-pill.private-tab.active-tab {
    border-top: 2px solid #9333ea;
    background-color: #faf5ff;
}
button.tab-close-btn {
    background: transparent;
    color: #64748b;
    border: none;
    border-radius: 50%;
    padding: 1px 4px;
    min-width: 18px;
    min-height: 18px;
}
button.tab-close-btn:hover { background-color: #ef4444; color: #ffffff; }
button.new-tab-btn {
    background-color: #e8eef5;
    color: #334155;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 4px 8px;
    margin-bottom: 4px;
    min-width: 28px;
    min-height: 26px;
}
button.new-tab-btn:hover { background-color: #2563eb; color: #ffffff; border-color: #2563eb; }

/* Row 1: Navigation Toolbar */
.toolbar-box {
    background-color: #ffffff;
    border-bottom: 1px solid #cbd5e1;
    padding: 7px 10px;
}
.omnibox-wrap {
    background-color: #f1f5f9;
    border: 1.5px solid #cbd5e1;
    border-radius: 18px;
    padding: 0 10px;
}
.omnibox-wrap:focus-within {
    border-color: #2563eb;
    background-color: #ffffff;
}
entry.omnibox {
    background: transparent;
    color: #0f172a;
    border: none;
    box-shadow: none;
    padding: 5px 6px;
    min-height: 26px;
    font-size: 13px;
}
.lock-https { color: #16a34a; }
.lock-http  { color: #d97706; }

button.nav-btn {
    background: transparent;
    color: #334155;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 5px 8px;
    min-width: 30px;
    min-height: 30px;
}
button.nav-btn:hover { background-color: #e2e8f0; color: #0f172a; }
button.nav-btn:disabled { color: #94a3b8; }

button.shield-on {
    background-color: #dcfce7;
    color: #166534;
    border: 1px solid #22c55e;
    border-radius: 14px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 700;
}
button.shield-on:hover { background-color: #bbf7d0; }
button.shield-off {
    background-color: #e2e8f0;
    color: #64748b;
    border: 1px solid #cbd5e1;
    border-radius: 14px;
    padding: 3px 10px;
    font-size: 12px;
}

/* Row 2: Bookmarks Bar */
.bookmarks-box {
    background-color: #f4f7fb;
    border-bottom: 1px solid #e2e8f0;
    padding: 4px 10px;
}
button.bm-btn {
    background-color: #ffffff;
    color: #334155;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 2px 10px;
    font-size: 12px;
}
button.bm-btn:hover { background-color: #2563eb; color: #ffffff; border-color: #2563eb; }

/* Progress, Find, Status */
progressbar trough { background-color: #e2e8f0; min-height: 3px; }
progressbar progress { background-color: #2563eb; min-height: 3px; }
.find-box { background-color: #f1f5f9; border-top: 1px solid #cbd5e1; padding: 6px 12px; }
.status-box {
    background-color: #eef2f7;
    border-top: 1px solid #cbd5e1;
    padding: 3px 12px;
    color: #475569;
    font-size: 11px;
}
.ram-badge {
    background-color: #ffffff;
    color: #2563eb;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 1px 8px;
    font-weight: 600;
}
"""


def normalize_url(text: str) -> str:
    s = text.strip()
    if not s:
        return "https://www.google.es"
    if s.startswith(("http://", "https://", "file://", "about:")):
        return s
    if " " not in s and "." in s:
        return "https://" + s
    return "https://duckduckgo.com/?q=" + urllib.parse.quote_plus(s)


def load_bookmarks():
    try:
        with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list) and data:
                return data
    except Exception:
        pass
    return list(DEFAULT_BOOKMARKS)


def save_bookmarks(bms):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
            json.dump(bms, f, indent=2)
    except Exception:
        pass


def safe_download_path(directory: str, suggested: str) -> str:
    base = os.path.basename((suggested or "download.bin").replace("\\", "/")).strip()
    if not base or base in (".", ".."):
        base = "download.bin"
    root, ext = os.path.splitext(base)
    candidate = os.path.join(directory, base)
    n = 1
    while os.path.exists(candidate):
        candidate = os.path.join(directory, f"{root} ({n}){ext}")
        n += 1
    return candidate


def get_rss_mb() -> int:
    try:
        with open("/proc/self/status", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 0


class PunkWebBrowser(Gtk.Window):
    def __init__(self, start_url="https://www.google.es"):
        super().__init__(title="punkWeb 2.1")
        self.set_default_size(1320, 840)
        self.connect("destroy", Gtk.main_quit)
        self.connect("key-press-event", self.on_key_press)

        self.dark_mode = True
        self.fullscreen = False
        self.adblock_enabled = True
        self.blocked_count = 0
        self.bookmarks = load_bookmarks()
        self.tabs = []       # list of dicts: {id, wv, pill, label, private}
        self.closed_tabs = []  # stack of recently closed non-private URLs (Ctrl+Shift+T)
        self.active_tab = None
        self._tab_seq = 0

        # Persistent WebKit2 context
        os.makedirs(CONFIG_DIR, exist_ok=True)
        data_mgr = WebKit2.WebsiteDataManager(
            base_data_directory=os.path.join(CONFIG_DIR, "data"),
            base_cache_directory=os.path.join(CONFIG_DIR, "cache"),
        )
        self.web_context = WebKit2.WebContext.new_with_website_data_manager(data_mgr)
        self.web_context.set_cache_model(WebKit2.CacheModel.WEB_BROWSER)
        self.web_context.connect("download-started", self.on_download_started)
        self.private_context = WebKit2.WebContext.new_ephemeral()

        self.css_provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            self.css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        # ROW 0: Chrome-style Top Tab Strip
        tabstrip_outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        tabstrip_outer.get_style_context().add_class("tabstrip-box")
        root.pack_start(tabstrip_outer, False, False, 0)

        self.tabs_scroll = Gtk.ScrolledWindow()
        self.tabs_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.NEVER)
        self.tabs_scroll.set_overlay_scrolling(True)
        self.tabs_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.tabs_scroll.add(self.tabs_box)
        tabstrip_outer.pack_start(self.tabs_scroll, True, True, 0)

        self.btn_newtab = Gtk.Button()
        self.btn_newtab.set_image(Gtk.Image.new_from_icon_name("list-add-symbolic", Gtk.IconSize.MENU))
        self.btn_newtab.get_style_context().add_class("new-tab-btn")
        self.btn_newtab.set_tooltip_text("New Tab (Ctrl+T)")
        self.btn_newtab.connect("clicked", lambda _: self.add_tab("https://www.google.es"))
        tabstrip_outer.pack_start(self.btn_newtab, False, False, 4)

        # Right-side quick mode controls on tab strip
        self.btn_theme = self._icon_btn("weather-clear-symbolic", "Toggle Light / Dark Theme", self.on_toggle_theme)
        self.btn_priv = self._icon_btn("avatar-default-symbolic", "New Private / Incognito Tab (Ctrl+Shift+N)", lambda _: self.add_tab("https://duckduckgo.com", private=True))
        tabstrip_outer.pack_end(self.btn_theme, False, False, 0)
        tabstrip_outer.pack_end(self.btn_priv, False, False, 0)

        # ROW 1: Navigation Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        toolbar.get_style_context().add_class("toolbar-box")
        root.pack_start(toolbar, False, False, 0)

        self.btn_back = self._icon_btn("go-previous-symbolic", "Back (Alt+Left)", lambda _: self.cur_wv() and self.cur_wv().go_back())
        self.btn_fwd = self._icon_btn("go-next-symbolic", "Forward (Alt+Right)", lambda _: self.cur_wv() and self.cur_wv().go_forward())
        self.btn_reload = self._icon_btn("view-refresh-symbolic", "Reload / Stop (Ctrl+R)", self.on_reload_stop)
        self.btn_home = self._icon_btn("go-home-symbolic", "Home", lambda _: self.cur_wv() and self.cur_wv().load_uri("https://www.google.es"))
        for b in (self.btn_back, self.btn_fwd, self.btn_reload, self.btn_home):
            toolbar.pack_start(b, False, False, 0)

        # Pill Omnibox with integrated HTTPS Lock + Star button
        omni_wrap = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        omni_wrap.get_style_context().add_class("omnibox-wrap")
        toolbar.pack_start(omni_wrap, True, True, 6)

        self.lock_icon = Gtk.Image.new_from_icon_name("security-high-symbolic", Gtk.IconSize.MENU)
        self.lock_icon.get_style_context().add_class("lock-https")
        omni_wrap.pack_start(self.lock_icon, False, False, 2)

        self.url_entry = Gtk.Entry()
        self.url_entry.get_style_context().add_class("omnibox")
        self.url_entry.set_placeholder_text("Search or enter URL (Ctrl+L)...")
        self.url_entry.connect("activate", self.on_url_activate)
        omni_wrap.pack_start(self.url_entry, True, True, 0)

        self.btn_star = self._icon_btn("non-starred-symbolic", "Bookmark this page", self.on_toggle_bookmark)
        omni_wrap.pack_end(self.btn_star, False, False, 0)

        # Right-side action pills
        self.btn_shield = Gtk.Button(label="Shield: 0")
        self.btn_shield.set_tooltip_text("Toggle Ad & Tracker Blocker")
        self.btn_shield.connect("clicked", self.on_toggle_adblock)
        self.btn_find = self._icon_btn("edit-find-symbolic", "Find in Page (Ctrl+F)", lambda _: self.open_find())
        self.btn_dev = self._icon_btn("utilities-terminal-symbolic", "Web Inspector / DevTools (F12)", self.on_toggle_devtools)
        toolbar.pack_start(self.btn_shield, False, False, 2)
        toolbar.pack_start(self.btn_find, False, False, 0)
        toolbar.pack_start(self.btn_dev, False, False, 0)

        # ROW 2: Bookmarks Bar
        self.bm_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.bm_box.get_style_context().add_class("bookmarks-box")
        root.pack_start(self.bm_box, False, False, 0)
        self.rebuild_bookmarks_bar()

        # ROW 3: Loading Progress Bar
        self.progress = Gtk.ProgressBar()
        root.pack_start(self.progress, False, False, 0)

        # ROW 4: WebView Stack
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.NONE)
        root.pack_start(self.stack, True, True, 0)

        # ROW 5: Find Bar (Ctrl+F)
        self.find_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.find_box.get_style_context().add_class("find-box")
        self.find_entry = Gtk.Entry()
        self.find_entry.set_placeholder_text("Find in page...")
        self.find_entry.connect("changed", self.on_find_changed)
        self.find_entry.connect("activate", lambda _: self.cur_wv() and self.cur_wv().get_find_controller().search_next())
        self.find_box.pack_start(self.find_entry, False, False, 0)
        self.find_box.pack_start(self._icon_btn("go-up-symbolic", "Previous", lambda _: self.cur_wv() and self.cur_wv().get_find_controller().search_previous()), False, False, 0)
        self.find_box.pack_start(self._icon_btn("go-down-symbolic", "Next", lambda _: self.cur_wv() and self.cur_wv().get_find_controller().search_next()), False, False, 0)
        self.find_box.pack_start(self._icon_btn("window-close-symbolic", "Close Find", lambda _: self.close_find()), False, False, 0)
        root.pack_start(self.find_box, False, False, 0)

        # ROW 6: Status Bar with live RAM badge
        status_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        status_box.get_style_context().add_class("status-box")
        self.status_left = Gtk.Label(label="Ready")
        self.status_left.set_xalign(0)
        self.status_left.set_ellipsize(Pango.EllipsizeMode.END)
        self.ram_label = Gtk.Label(label="punkWeb 2.1 | WebKit2 4.1")
        self.ram_label.get_style_context().add_class("ram-badge")
        status_box.pack_start(self.status_left, True, True, 0)
        status_box.pack_end(self.ram_label, False, False, 0)
        root.pack_start(status_box, False, False, 0)

        self.apply_theme()
        self.update_shield_ui()

        self.show_all()
        self.find_box.hide()
        self.progress.hide()

        self.add_tab(start_url)
        GLib.timeout_add_seconds(3, self._refresh_ram)
        self._refresh_ram()

    def _icon_btn(self, icon_name, tip, cb):
        b = Gtk.Button()
        b.set_image(Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.MENU))
        b.get_style_context().add_class("nav-btn")
        b.set_tooltip_text(tip)
        b.connect("clicked", cb)
        return b

    def _refresh_ram(self):
        rss = get_rss_mb()
        self.ram_label.set_text(f"punkWeb 2.1  |  UI RAM: {rss} MB  |  Blocked: {self.blocked_count}")
        return True

    def apply_theme(self):
        self.css_provider.load_from_data(DARK_CSS if self.dark_mode else LIGHT_CSS)
        ico = "weather-clear-symbolic" if self.dark_mode else "weather-clear-night-symbolic"
        self.btn_theme.set_image(Gtk.Image.new_from_icon_name(ico, Gtk.IconSize.MENU))

    def on_toggle_theme(self, _):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def update_shield_ui(self):
        ctx = self.btn_shield.get_style_context()
        ctx.remove_class("shield-on")
        ctx.remove_class("shield-off")
        if self.adblock_enabled:
            ctx.add_class("shield-on")
            self.btn_shield.set_label(f"Shield: {self.blocked_count}")
        else:
            ctx.add_class("shield-off")
            self.btn_shield.set_label("Shield: OFF")

    def on_toggle_adblock(self, _):
        self.adblock_enabled = not self.adblock_enabled
        self.update_shield_ui()

    def rebuild_bookmarks_bar(self):
        for child in self.bm_box.get_children():
            self.bm_box.remove(child)
        for bm in self.bookmarks:
            btn = Gtk.Button(label=bm["name"])
            btn.get_style_context().add_class("bm-btn")
            btn.set_tooltip_text(bm["url"])
            btn.connect("clicked", lambda _, u=bm["url"]: self.cur_wv() and self.cur_wv().load_uri(u))
            self.bm_box.pack_start(btn, False, False, 0)
        self.bm_box.show_all()

    def on_toggle_bookmark(self, _):
        wv = self.cur_wv()
        if not wv:
            return
        uri = wv.get_uri() or ""
        if not uri:
            return
        if any(b["url"] == uri for b in self.bookmarks):
            self.bookmarks = [b for b in self.bookmarks if b["url"] != uri]
        else:
            title = (wv.get_title() or uri)[:22]
            self.bookmarks.append({"name": title, "url": uri})
        save_bookmarks(self.bookmarks)
        self.rebuild_bookmarks_bar()
        self.update_nav_ui()

    def cur_wv(self):
        return self.active_tab["wv"] if self.active_tab else None

    def _create_webview(self, private=False):
        ctx = self.private_context if private else self.web_context
        wv = WebKit2.WebView.new_with_context(ctx)
        wv._is_private = private

        s = wv.get_settings()
        s.set_enable_javascript(True)
        s.set_enable_webgl(True)
        s.set_enable_webaudio(True)
        s.set_enable_developer_extras(True)
        s.set_enable_smooth_scrolling(True)
        s.set_enable_html5_local_storage(not private)
        s.set_enable_html5_database(not private)
        s.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.ON_DEMAND)

        wv.connect("notify::title", self.on_title_changed)
        wv.connect("notify::uri", self.on_uri_changed)
        wv.connect("notify::estimated-load-progress", self.on_progress_changed)
        wv.connect("load-changed", self.on_load_changed)
        wv.connect("load-failed", self.on_load_failed)
        wv.connect("mouse-target-changed", self.on_hover_link)
        wv.connect("create", self.on_create_popup)
        wv.connect("resource-load-started", self.on_resource_started)
        return wv

    def add_tab(self, url="https://www.google.es", private=False, switch=True):
        self._tab_seq += 1
        tid = f"tab-{self._tab_seq}"
        wv = self._create_webview(private=private)

        # Custom high-contrast tab pill
        ebox = Gtk.EventBox()
        pill = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        pill.get_style_context().add_class("tab-pill")
        if private:
            pill.get_style_context().add_class("private-tab")
        ebox.add(pill)

        lbl = Gtk.Label(label=("Private Tab" if private else "New Tab"))
        lbl.set_width_chars(16)
        lbl.set_max_width_chars(20)
        lbl.set_xalign(0)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        pill.pack_start(lbl, True, True, 0)

        close_btn = Gtk.Button()
        close_btn.set_image(Gtk.Image.new_from_icon_name("window-close-symbolic", Gtk.IconSize.MENU))
        close_btn.get_style_context().add_class("tab-close-btn")
        close_btn.set_focus_on_click(False)
        pill.pack_end(close_btn, False, False, 0)

        tab_obj = {"id": tid, "wv": wv, "ebox": ebox, "pill": pill, "label": lbl, "private": private}
        wv._tab_obj = tab_obj

        ebox.connect("button-press-event", lambda _w, ev, t=tab_obj: self.on_tab_click(t, ev))
        close_btn.connect("clicked", lambda _, t=tab_obj: self.close_tab(t))

        self.tabs.append(tab_obj)
        self.tabs_box.pack_start(ebox, False, False, 0)
        self.stack.add_named(wv, tid)
        ebox.show_all()
        wv.show()

        if url:
            wv.load_uri(normalize_url(url))
        if switch or self.active_tab is None:
            self.switch_to_tab(tab_obj)
        return wv

    def on_tab_click(self, tab_obj, ev):
        if ev.button == 2:
            self.close_tab(tab_obj)
        else:
            self.switch_to_tab(tab_obj)
        return True

    def switch_to_tab(self, tab_obj):
        for t in self.tabs:
            t["pill"].get_style_context().remove_class("active-tab")
        tab_obj["pill"].get_style_context().add_class("active-tab")
        self.active_tab = tab_obj
        self.stack.set_visible_child_name(tab_obj["id"])
        self.update_nav_ui()

    def close_tab(self, tab_obj):
        if tab_obj not in self.tabs:
            return
        if not tab_obj["private"]:
            uri = tab_obj["wv"].get_uri() or ""
            if uri and not uri.startswith("about:"):
                self.closed_tabs.append(uri)
                if len(self.closed_tabs) > 25:
                    self.closed_tabs.pop(0)
        idx = self.tabs.index(tab_obj)
        self.tabs.remove(tab_obj)
        self.tabs_box.remove(tab_obj["ebox"])
        self.stack.remove(tab_obj["wv"])
        tab_obj["wv"].destroy()
        tab_obj["ebox"].destroy()
        if not self.tabs:
            Gtk.main_quit()
            return
        if self.active_tab == tab_obj:
            self.switch_to_tab(self.tabs[min(idx, len(self.tabs) - 1)])

    def update_nav_ui(self):
        wv = self.cur_wv()
        if not wv:
            return
        uri = wv.get_uri() or ""
        title = wv.get_title() or "punkWeb 2.1"
        self.set_title(f"{title} — punkWeb 2.1")
        if not self.url_entry.has_focus():
            self.url_entry.set_text(uri)
        self.btn_back.set_sensitive(wv.can_go_back())
        self.btn_fwd.set_sensitive(wv.can_go_forward())

        # HTTPS lock indicator
        lctx = self.lock_icon.get_style_context()
        lctx.remove_class("lock-https")
        lctx.remove_class("lock-http")
        if uri.startswith("https://"):
            self.lock_icon.set_from_icon_name("security-high-symbolic", Gtk.IconSize.MENU)
            lctx.add_class("lock-https")
        else:
            self.lock_icon.set_from_icon_name("security-medium-symbolic", Gtk.IconSize.MENU)
            lctx.add_class("lock-http")

        # Bookmark star
        is_bm = any(b["url"] == uri for b in self.bookmarks)
        star_ico = "starred-symbolic" if is_bm else "non-starred-symbolic"
        self.btn_star.set_image(Gtk.Image.new_from_icon_name(star_ico, Gtk.IconSize.MENU))

        # Reload / Stop icon
        r_ico = "process-stop-symbolic" if wv.is_loading() else "view-refresh-symbolic"
        self.btn_reload.set_image(Gtk.Image.new_from_icon_name(r_ico, Gtk.IconSize.MENU))

    def on_create_popup(self, wv, nav_action):
        req = nav_action.get_request()
        uri = req.get_uri() if req else ""
        if uri:
            return self.add_tab(uri, private=getattr(wv, "_is_private", False), switch=True)
        return None

    def on_resource_started(self, _wv, _resource, request):
        if not self.adblock_enabled:
            return
        uri = (request.get_uri() or "").lower()
        for dom in TRACKER_DOMAINS:
            if dom in uri:
                request.set_uri("about:blank")
                self.blocked_count += 1
                GLib.idle_add(self.update_shield_ui)
                break

    def on_title_changed(self, wv, _):
        title = wv.get_title() or wv.get_uri() or "New Tab"
        t = wv._tab_obj
        prefix = "[Private] " if t["private"] else ""
        t["label"].set_text(prefix + title)
        if wv == self.cur_wv():
            self.set_title(f"{title} — punkWeb 2.1")

    def on_uri_changed(self, wv, _):
        if wv == self.cur_wv():
            self.update_nav_ui()

    def on_progress_changed(self, wv, _):
        if wv != self.cur_wv():
            return
        p = wv.get_estimated_load_progress()
        if 0.0 < p < 1.0:
            self.progress.show()
            self.progress.set_fraction(p)
        else:
            self.progress.hide()

    def on_load_changed(self, wv, event):
        if wv != self.cur_wv():
            return
        if event == WebKit2.LoadEvent.STARTED:
            self.status_left.set_text("Loading...")
        elif event == WebKit2.LoadEvent.FINISHED:
            self.progress.hide()
            self.status_left.set_text("Ready")
        self.update_nav_ui()

    def on_load_failed(self, wv, _event, failing_uri, err):
        # Ignore intentional cancellations (e.g. fast navigation away or stop button)
        if err and getattr(err, "code", None) == 302:
            return False
        bg = "#0f172a" if self.dark_mode else "#f8fafc"
        card = "#1e293b" if self.dark_mode else "#ffffff"
        fg = "#f1f5f9" if self.dark_mode else "#0f172a"
        sub = "#94a3b8" if self.dark_mode else "#475569"
        safe_uri = html.escape(failing_uri or "")
        safe_msg = html.escape(str(err.message if err and hasattr(err, "message") else err))
        page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Connection Error</title>
<style>body{{margin:0;font-family:system-ui,sans-serif;background:{bg};color:{fg};display:flex;align-items:center;justify-content:center;min-height:100vh}}
.box{{background:{card};padding:32px 36px;border-radius:14px;max-width:520px;box-shadow:0 12px 36px rgba(0,0,0,.25)}}
h2{{margin:0 0 10px;font-size:20px}}p{{color:{sub};line-height:1.5;word-break:break-word}}
button{{margin-top:16px;background:#2563eb;color:#fff;border:none;border-radius:8px;padding:9px 18px;font-size:14px;font-weight:600;cursor:pointer}}
button:hover{{background:#1d4ed8}}</style></head><body><div class="box">
<h2>Unable to load page</h2><p><strong>{safe_uri}</strong></p><p>{safe_msg}</p>
<button onclick="location.reload()">Try Again</button></div></body></html>"""
        wv.load_alternate_html(page, failing_uri or "about:blank", None)
        return True

    def on_hover_link(self, wv, hit, _):
        if wv != self.cur_wv():
            return
        self.status_left.set_text(hit.get_link_uri() if hit.context_is_link() else "Ready")

    def on_url_activate(self, entry):
        wv = self.cur_wv()
        if wv:
            wv.load_uri(normalize_url(entry.get_text()))
            wv.grab_focus()

    def on_reload_stop(self, _):
        wv = self.cur_wv()
        if not wv:
            return
        if wv.is_loading():
            wv.stop_loading()
        else:
            wv.reload()

    def on_toggle_devtools(self, _):
        wv = self.cur_wv()
        if wv:
            wv.get_inspector().show()

    def open_find(self):
        self.find_box.show_all()
        self.find_entry.grab_focus()

    def on_find_changed(self, entry):
        wv = self.cur_wv()
        if wv:
            wv.get_find_controller().search(entry.get_text(), WebKit2.FindOptions.CASE_INSENSITIVE, 500)

    def close_find(self):
        self.find_box.hide()
        wv = self.cur_wv()
        if wv:
            wv.get_find_controller().search_finish()
            wv.grab_focus()

    def on_download_started(self, _ctx, download):
        os.makedirs(DOWNLOADS_DIR, exist_ok=True)
        download.connect("decide-destination", self._on_dl_dest)
        download.connect("finished", lambda d: self.status_left.set_text(f"Downloaded: {d.get_destination()}"))

    def _on_dl_dest(self, download, suggested):
        dest = safe_download_path(DOWNLOADS_DIR, suggested)
        download.set_destination("file://" + dest)
        self.status_left.set_text(f"Downloading {os.path.basename(dest)}...")
        return True

    def on_key_press(self, _win, ev):
        ctrl = bool(ev.state & Gdk.ModifierType.CONTROL_MASK)
        shift = bool(ev.state & Gdk.ModifierType.SHIFT_MASK)
        alt = bool(ev.state & Gdk.ModifierType.MOD1_MASK)
        k = Gdk.keyval_name(ev.keyval)

        if ctrl and shift and k in ("T", "t"):
            if self.closed_tabs:
                self.add_tab(self.closed_tabs.pop(), private=False)
            return True
        if ctrl and k == "t":
            self.add_tab("https://www.google.es")
            self.url_entry.grab_focus()
            return True
        if ctrl and shift and k in ("N", "n"):
            self.add_tab("https://duckduckgo.com", private=True)
            return True
        if ctrl and k == "w":
            if self.active_tab:
                self.close_tab(self.active_tab)
            return True
        if ctrl and k in ("Tab", "ISO_Left_Tab") and len(self.tabs) > 1:
            idx = self.tabs.index(self.active_tab)
            delta = -1 if (shift or k == "ISO_Left_Tab") else 1
            self.switch_to_tab(self.tabs[(idx + delta) % len(self.tabs)])
            return True
        if ctrl and k in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
            n = int(k)
            target_idx = len(self.tabs) - 1 if n == 9 else min(n - 1, len(self.tabs) - 1)
            if 0 <= target_idx < len(self.tabs):
                self.switch_to_tab(self.tabs[target_idx])
            return True
        if k == "F11":
            if self.fullscreen:
                self.unfullscreen()
            else:
                self.fullscreen()
            self.fullscreen = not self.fullscreen
            return True
        if ctrl and k == "l":
            self.url_entry.grab_focus()
            self.url_entry.select_region(0, -1)
            return True
        if (ctrl and k == "r") or k == "F5":
            self.on_reload_stop(None)
            return True
        if ctrl and k == "f":
            self.open_find()
            return True
        if k == "Escape" and self.find_box.is_visible():
            self.close_find()
            return True
        if k == "F12" or (ctrl and shift and k in ("I", "i")):
            self.on_toggle_devtools(None)
            return True
        if ctrl and k in ("plus", "equal", "KP_Add"):
            wv = self.cur_wv()
            if wv:
                wv.set_zoom_level(min(3.0, wv.get_zoom_level() + 0.1))
            return True
        if ctrl and k in ("minus", "KP_Subtract"):
            wv = self.cur_wv()
            if wv:
                wv.set_zoom_level(max(0.3, wv.get_zoom_level() - 0.1))
            return True
        if ctrl and k == "0":
            wv = self.cur_wv()
            if wv:
                wv.set_zoom_level(1.0)
            return True
        if alt and k == "Left":
            wv = self.cur_wv()
            if wv:
                wv.go_back()
            return True
        if alt and k == "Right":
            wv = self.cur_wv()
            if wv:
                wv.go_forward()
            return True
        return False


def main():
    start_url = sys.argv[1] if len(sys.argv) > 1 else "https://www.google.es"
    PunkWebBrowser(start_url)
    Gtk.main()


if __name__ == "__main__":
    main()
