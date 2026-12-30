#!/usr/bin/env python3
"""
punkWeb 2.2 — Ultra-Lightweight Modern Web Browser (WebKit2 4.1 + GTK3)
Chrome-style top tab strip, crisp symbolic vector icons, high-contrast Dark/Light themes,
125+ EasyList/EasyPrivacy Ad & Tracker Engine with per-site allowlist, persistent History
with Omnibox autocomplete, Session Restore, Zoom pill, Private Tabs, DevTools, Bookmarks,
Find-in-Page, and live RAM telemetry.
"""

import html
import json
import os
import sys
import time
import urllib.parse

CONFIG_DIR = os.path.expanduser("~/.config/punkweb")
BOOKMARKS_FILE = os.path.join(CONFIG_DIR, "bookmarks.json")
HISTORY_FILE = os.path.join(CONFIG_DIR, "history.json")
SESSION_FILE = os.path.join(CONFIG_DIR, "session.json")
ALLOWLIST_FILE = os.path.join(CONFIG_DIR, "allowlist.json")
DOWNLOADS_DIR = os.path.expanduser("~/Downloads")
APP_VERSION = "2.2"

DEFAULT_BOOKMARKS = [
    {"name": "Google", "url": "https://www.google.es"},
    {"name": "DuckDuckGo", "url": "https://duckduckgo.com"},
    {"name": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Linux"},
    {"name": "Hacker News", "url": "https://news.ycombinator.com"},
    {"name": "YouTube", "url": "https://www.youtube.com"},
    {"name": "punk GitHub", "url": "https://github.com/punklang-dev/punk"},
]

# Curated 125+ EasyList / EasyPrivacy / Telemetry / Ad-Network / Crypto-Miner hostnames
TRACKER_DOMAINS = frozenset({
    # Google Ads & Analytics
    "doubleclick.net", "googlesyndication.com", "googleadservices.com",
    "google-analytics.com", "googletagmanager.com", "googletagservices.com",
    "pagead2.googlesyndication.com", "adservice.google.com", "adservice.google.es",
    "fundingchoicesmessages.google.com", "tpc.googlesyndication.com",
    # Meta / Facebook / Instagram tracking
    "connect.facebook.net", "pixel.facebook.com", "an.facebook.com",
    "graph.instagram.com",
    # X / Twitter / TikTok / Snap / LinkedIn / Pinterest Ads
    "analytics.twitter.com", "ads-twitter.com", "ads-api.twitter.com",
    "analytics.tiktok.com", "ads.tiktok.com", "sc-static.net", "tr.snapchat.com",
    "ads.linkedin.com", "px.ads.linkedin.com", "ct.pinterest.com", "trk.pinterest.com",
    # Amazon / Microsoft / Yahoo / Verizon Ads & Telemetry
    "amazon-adsystem.com", "aax.amazon-adsystem.com", "fls-na.amazon.com",
    "bat.bing.com", "ads.msn.com", "c.msn.com", "vortex.data.microsoft.com",
    "telemetry.microsoft.com", "advertising.com", "adtech.de", "ads.yahoo.com",
    "analytics.yahoo.com", "gemini.yahoo.com",
    # Programmatic Ad Networks & SSP/DSP Exchanges
    "adnxs.com", "ib.adnxs.com", "rubiconproject.com", "fastlane.rubiconproject.com",
    "pubmatic.com", "ads.pubmatic.com", "openx.net", "rtb.openx.net",
    "casalemedia.com", "indexww.com", "criteo.com", "criteo.net", "gum.criteo.com",
    "taboola.com", "cdn.taboola.com", "trc.taboola.com", "outbrain.com",
    "widgets.outbrain.com", "mgid.com", "revcontent.com", "zergnet.com",
    "sharethrough.com", "triplelift.com", "33across.com", "sonobi.com",
    "sovrn.com", "lijit.com", "smartadserver.com", "teads.tv", "a.teads.tv",
    "spotxchange.com", "springserve.com", "yieldmo.com", "media.net",
    "contextual.media.net", "adform.net", "track.adform.net", "bidswitch.net",
    "rlcdn.com", "pippio.com", "crwdcntrl.net", "bluekai.com", "bkrtx.com",
    "exelator.com", "demdex.net", "dpm.demdex.net", "omtrdc.net", "2o7.net",
    "everesttech.net", "krxd.net", "mathtag.com", "pixel.mathtag.com",
    "rfihub.com", "turn.com", "tapad.com", "id5-sync.com", "liadm.com",
    "liveintent.com", "adsrvr.org", "match.adsrvr.org", "eyeota.net",
    "serving-sys.com", "flashtalking.com", "sizmek.com", "moatads.com",
    "doubleverify.com", "adsafeprotected.com", "iasds01.com", "zedo.com",
    "propellerads.com", "popads.net", "popcash.net", "exoclick.com",
    "adsterra.com", "trafficjunky.net", "juicyads.com",
    # Analytics, Session Replay & Error Telemetry
    "scorecardresearch.com", "sb.scorecardresearch.com", "quantserve.com",
    "pixel.quantserve.com", "hotjar.com", "static.hotjar.com", "vars.hotjar.com",
    "fullstory.com", "rs.fullstory.com", "mouseflow.com", "crazyegg.com",
    "luckyorange.com", "clarity.ms", "mixpanel.com", "api.mixpanel.com",
    "segment.io", "api.segment.io", "cdn.segment.com", "amplitude.com",
    "api.amplitude.com", "heapanalytics.com", "kissmetrics.com", "chartbeat.com",
    "static.chartbeat.com", "parsely.com", "newrelic.com", "js-agent.newrelic.com",
    "bam.nr-data.net", "browser-intake-datadoghq.com", "sentry-cdn.com",
    "bugsnag.com", "optimizely.com", "logx.optimizely.com", "braze.com",
    "onesignal.com", "cdn.onesignal.com", "branch.io", "app.link",
    # In-browser Crypto-Miners
    "coinhive.com", "coin-hive.com", "authedmine.com", "cryptoloot.pro",
    "minero.cc", "webminepool.com", "jsecoin.com",
})

TRACKER_PATH_TOKENS = (
    "/pagead/",
    "/adserver/",
    "/ads/js/",
    "/gtag/js",
    "/pixel.gif",
    "/beacon.js",
    "/telemetry/",
    "doubleclick.net/",
    "googlesyndication.com/",
)


def normalize_url(text: str) -> str:
    s = (text or "").strip()
    if not s:
        return "https://www.google.es"
    if s.startswith(("http://", "https://", "file://", "about:")):
        return s
    if " " not in s and "." in s:
        return "https://" + s
    return "https://duckduckgo.com/?q=" + urllib.parse.quote_plus(s)


def extract_host(uri: str) -> str:
    try:
        return (urllib.parse.urlparse(uri).hostname or "").lower()
    except Exception:
        return ""


def should_block_url(req_uri: str, page_uri: str = "", allowlist=None) -> bool:
    if not req_uri or req_uri.startswith(("about:", "file:", "data:")):
        return False
    if allowlist:
        page_host = extract_host(page_uri)
        if page_host and any(page_host == a or page_host.endswith("." + a) for a in allowlist):
            return False
    low = req_uri.lower()
    host = extract_host(low)
    if host:
        parts = host.split(".")
        for i in range(len(parts) - 1):
            suffix = ".".join(parts[i:])
            if suffix in TRACKER_DOMAINS:
                return True
    for tok in TRACKER_PATH_TOKENS:
        if tok in low:
            return True
    return False


def _load_json(path: str, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _save_json(path: str, data) -> None:
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, path)
    except Exception:
        pass


def load_bookmarks(path: str = BOOKMARKS_FILE):
    data = _load_json(path, None)
    if isinstance(data, list) and data:
        return data
    return list(DEFAULT_BOOKMARKS)


def save_bookmarks(bms, path: str = BOOKMARKS_FILE):
    _save_json(path, bms)


def load_history(path: str = HISTORY_FILE):
    data = _load_json(path, [])
    return data if isinstance(data, list) else []


def record_history(history: list, url: str, title: str, path: str = HISTORY_FILE, max_items: int = 500):
    if not url or not url.startswith(("http://", "https://")):
        return history
    now = int(time.time())
    clean_title = (title or url).strip()[:120]
    found = None
    for item in history:
        if item.get("url") == url:
            found = item
            break
    if found:
        found["title"] = clean_title
        found["visits"] = int(found.get("visits", 1)) + 1
        found["ts"] = now
    else:
        history.append({"url": url, "title": clean_title, "visits": 1, "ts": now})
    history.sort(key=lambda x: (x.get("ts", 0), x.get("visits", 1)), reverse=True)
    del history[max_items:]
    _save_json(path, history)
    return history


def load_allowlist(path: str = ALLOWLIST_FILE) -> set:
    data = _load_json(path, [])
    return set(x.lower() for x in data if isinstance(x, str))


def save_allowlist(al: set, path: str = ALLOWLIST_FILE) -> None:
    _save_json(path, sorted(al))


def load_session(path: str = SESSION_FILE) -> dict:
    data = _load_json(path, {})
    return data if isinstance(data, dict) else {}


def save_session(urls: list, active_idx: int, dark_mode: bool, path: str = SESSION_FILE) -> None:
    clean_urls = [u for u in urls if isinstance(u, str) and u.startswith(("http://", "https://"))]
    _save_json(path, {"tabs": clean_urls[:24], "active": max(0, active_idx), "dark": bool(dark_mode)})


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
    border-top: 2px solid #38bdf8;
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

/* Row 1: Navigation Toolbar */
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
    border-color: #38bdf8;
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

button.zoom-pill {
    background-color: #1e3a5f;
    color: #7dd3fc;
    border: 1px solid #0284c7;
    border-radius: 12px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}
button.zoom-pill:hover { background-color: #0284c7; color: #ffffff; }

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
progressbar progress { background-color: #38bdf8; min-height: 3px; }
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

button.zoom-pill {
    background-color: #dbeafe;
    color: #1d4ed8;
    border: 1px solid #60a5fa;
    border-radius: 12px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}
button.zoom-pill:hover { background-color: #2563eb; color: #ffffff; }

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


def run_gui(cli_url=None):
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    gi.require_version("WebKit2", "4.1")
    from gi.repository import Gdk, GLib, Gtk, Pango, WebKit2

    class PunkWebBrowser(Gtk.Window):
        def __init__(self, start_url=None):
            super().__init__(title=f"punkWeb {APP_VERSION}")
            self.set_default_size(1340, 850)
            self.connect("delete-event", self.on_window_close)
            self.connect("destroy", Gtk.main_quit)
            self.connect("key-press-event", self.on_key_press)

            sess = load_session()
            self.dark_mode = bool(sess.get("dark", True))
            self.is_fullscreen = False
            self.adblock_enabled = True
            self.blocked_count = 0
            self.bookmarks = load_bookmarks()
            self.history = load_history()
            self.allowlist = load_allowlist()
            self.tabs = []
            self.closed_tabs = []
            self.active_tab = None
            self._tab_seq = 0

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

            # ROW 0: Top Tab Strip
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

            self.btn_theme = self._icon_btn("weather-clear-symbolic", "Toggle Light / Dark Theme", self.on_toggle_theme)
            self.btn_hist = self._icon_btn("document-open-recent-symbolic", "Browsing History (Ctrl+H)", self.on_show_history)
            self.btn_priv = self._icon_btn("avatar-default-symbolic", "New Private / Incognito Tab (Ctrl+Shift+N)", lambda _: self.add_tab("https://duckduckgo.com", private=True))
            tabstrip_outer.pack_end(self.btn_theme, False, False, 0)
            tabstrip_outer.pack_end(self.btn_hist, False, False, 0)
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

            # Pill Omnibox + Autocomplete + HTTPS Lock + Zoom Pill + Star
            omni_wrap = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            omni_wrap.get_style_context().add_class("omnibox-wrap")
            toolbar.pack_start(omni_wrap, True, True, 6)

            self.lock_icon = Gtk.Image.new_from_icon_name("security-high-symbolic", Gtk.IconSize.MENU)
            self.lock_icon.get_style_context().add_class("lock-https")
            omni_wrap.pack_start(self.lock_icon, False, False, 2)

            self.url_entry = Gtk.Entry()
            self.url_entry.get_style_context().add_class("omnibox")
            self.url_entry.set_placeholder_text("Search or enter URL (Ctrl+L) — autocomplete from history & bookmarks...")
            self.url_entry.connect("activate", self.on_url_activate)

            # Smart Omnibox EntryCompletion (URL + Title matching)
            self.omni_store = Gtk.ListStore(str, str)
            comp = Gtk.EntryCompletion()
            comp.set_model(self.omni_store)
            comp.set_text_column(0)
            comp.set_inline_completion(False)
            comp.set_popup_completion(True)
            comp.set_minimum_key_length(1)
            comp.set_match_func(self._omni_match, None)
            title_cell = Gtk.CellRendererText()
            title_cell.set_property("foreground", "#94a3b8")
            title_cell.set_property("ellipsize", Pango.EllipsizeMode.END)
            comp.pack_end(title_cell, True)
            comp.add_attribute(title_cell, "text", 1)
            comp.connect("match-selected", self._omni_selected)
            self.url_entry.set_completion(comp)
            self._rebuild_omni_store()
            omni_wrap.pack_start(self.url_entry, True, True, 0)

            self.btn_zoom = Gtk.Button(label="100%")
            self.btn_zoom.get_style_context().add_class("zoom-pill")
            self.btn_zoom.set_tooltip_text("Click to reset zoom to 100% (Ctrl+0)")
            self.btn_zoom.connect("clicked", lambda _: self.set_zoom(1.0))
            omni_wrap.pack_end(self.btn_zoom, False, False, 2)

            self.btn_star = self._icon_btn("non-starred-symbolic", "Bookmark this page", self.on_toggle_bookmark)
            omni_wrap.pack_end(self.btn_star, False, False, 0)

            # Right-side controls
            self.btn_shield = Gtk.Button(label="Shield: 0")
            self.btn_shield.set_tooltip_text("Ad & Tracker Blocker (125+ EasyList/EasyPrivacy rules)\nLeft-click: Toggle | Right-click: Allowlist current site")
            self.btn_shield.connect("clicked", self.on_toggle_adblock)
            self.btn_shield.connect("button-press-event", self.on_shield_button)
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

            # ROW 5: Find Bar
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

            # ROW 6: Status Bar
            status_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            status_box.get_style_context().add_class("status-box")
            self.status_left = Gtk.Label(label="Ready")
            self.status_left.set_xalign(0)
            self.status_left.set_ellipsize(Pango.EllipsizeMode.END)
            self.ram_label = Gtk.Label(label=f"punkWeb {APP_VERSION} | WebKit2 4.1")
            self.ram_label.get_style_context().add_class("ram-badge")
            status_box.pack_start(self.status_left, True, True, 0)
            status_box.pack_end(self.ram_label, False, False, 0)
            root.pack_start(status_box, False, False, 0)

            self.apply_theme()
            self.update_shield_ui()

            self.show_all()
            self.find_box.hide()
            self.progress.hide()
            self.btn_zoom.hide()

            # Restore previous session tabs if no explicit CLI URL overrides
            saved_tabs = sess.get("tabs", [])
            if start_url:
                self.add_tab(start_url)
            elif saved_tabs:
                act = min(int(sess.get("active", 0)), len(saved_tabs) - 1)
                for i, u in enumerate(saved_tabs):
                    self.add_tab(u, switch=(i == act))
            else:
                self.add_tab("https://www.google.es")

            GLib.timeout_add_seconds(3, self._refresh_ram)
            self._refresh_ram()

        def _icon_btn(self, icon_name, tip, cb):
            b = Gtk.Button()
            b.set_image(Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.MENU))
            b.get_style_context().add_class("nav-btn")
            b.set_tooltip_text(tip)
            b.connect("clicked", cb)
            return b

        def _rebuild_omni_store(self):
            self.omni_store.clear()
            seen = set()
            for bm in self.bookmarks:
                u = bm.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    self.omni_store.append([u, f"★ {bm.get('name', u)}"])
            for h in self.history[:200]:
                u = h.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    self.omni_store.append([u, h.get("title", "")[:60]])

        def _omni_match(self, _comp, key, tree_iter, _data):
            k = (key or "").strip().lower()
            if not k:
                return False
            url = (self.omni_store.get_value(tree_iter, 0) or "").lower()
            title = (self.omni_store.get_value(tree_iter, 1) or "").lower()
            return k in url or k in title

        def _omni_selected(self, _comp, model, tree_iter):
            url = model.get_value(tree_iter, 0)
            if url and self.cur_wv():
                self.url_entry.set_text(url)
                self.cur_wv().load_uri(url)
                self.cur_wv().grab_focus()
            return True

        def _persist_session(self):
            urls = [t["wv"].get_uri() or "" for t in self.tabs if not t["private"]]
            act = 0
            if self.active_tab and not self.active_tab["private"]:
                non_priv = [t for t in self.tabs if not t["private"]]
                if self.active_tab in non_priv:
                    act = non_priv.index(self.active_tab)
            save_session(urls, act, self.dark_mode)

        def on_window_close(self, *_):
            self._persist_session()
            return False

        def _refresh_ram(self):
            rss = get_rss_mb()
            self.ram_label.set_text(
                f"punkWeb {APP_VERSION}  |  UI RAM: {rss} MB  |  Blocked: {self.blocked_count}  |  History: {len(self.history)}"
            )
            return True

        def apply_theme(self):
            self.css_provider.load_from_data(DARK_CSS if self.dark_mode else LIGHT_CSS)
            ico = "weather-clear-symbolic" if self.dark_mode else "weather-clear-night-symbolic"
            self.btn_theme.set_image(Gtk.Image.new_from_icon_name(ico, Gtk.IconSize.MENU))

        def on_toggle_theme(self, _):
            self.dark_mode = not self.dark_mode
            self.apply_theme()
            self._persist_session()

        def update_shield_ui(self):
            ctx = self.btn_shield.get_style_context()
            ctx.remove_class("shield-on")
            ctx.remove_class("shield-off")
            wv = self.cur_wv()
            host = extract_host(wv.get_uri() if wv else "")
            is_allowed = bool(host and host in self.allowlist)
            if self.adblock_enabled and not is_allowed:
                ctx.add_class("shield-on")
                self.btn_shield.set_label(f"Shield: {self.blocked_count}")
            elif is_allowed:
                ctx.add_class("shield-off")
                self.btn_shield.set_label("Shield: Allow")
            else:
                ctx.add_class("shield-off")
                self.btn_shield.set_label("Shield: OFF")

        def on_toggle_adblock(self, _):
            self.adblock_enabled = not self.adblock_enabled
            self.update_shield_ui()

        def on_shield_button(self, _w, ev):
            if ev.button == 3:
                wv = self.cur_wv()
                host = extract_host(wv.get_uri() if wv else "")
                if host:
                    if host in self.allowlist:
                        self.allowlist.remove(host)
                        self.status_left.set_text(f"Shield re-enabled for {host}")
                    else:
                        self.allowlist.add(host)
                        self.status_left.set_text(f"Allowlisted {host} in Shield")
                    save_allowlist(self.allowlist)
                    self.update_shield_ui()
                return True
            return False

        def set_zoom(self, level: float):
            wv = self.cur_wv()
            if not wv:
                return
            z = max(0.3, min(3.0, round(level, 2)))
            wv.set_zoom_level(z)
            self._update_zoom_ui(z)

        def _update_zoom_ui(self, z: float):
            pct = int(round(z * 100))
            if pct == 100:
                self.btn_zoom.hide()
            else:
                self.btn_zoom.set_label(f"{pct}%")
                self.btn_zoom.show()

        def on_show_history(self, _=None):
            dlg = Gtk.Dialog(title=f"Browsing History ({len(self.history)} entries)", transient_for=self, flags=0)
            dlg.set_default_size(680, 440)
            dlg.add_button("Clear History", Gtk.ResponseType.REJECT)
            dlg.add_button("Close", Gtk.ResponseType.CLOSE)

            box = dlg.get_content_area()
            scroll = Gtk.ScrolledWindow()
            scroll.set_vexpand(True)
            listbox = Gtk.ListBox()
            for item in self.history[:100]:
                row = Gtk.ListBoxRow()
                hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
                hb.set_margin_start(8)
                hb.set_margin_end(8)
                hb.set_margin_top(4)
                hb.set_margin_bottom(4)
                title_lbl = Gtk.Label(label=item.get("title", item["url"])[:54])
                title_lbl.set_xalign(0)
                url_lbl = Gtk.Label(label=item["url"][:56])
                url_lbl.set_xalign(1)
                hb.pack_start(title_lbl, True, True, 0)
                hb.pack_end(url_lbl, False, False, 0)
                row.add(hb)
                row._hist_url = item["url"]
                listbox.add(row)

            def on_row_act(_lb, row):
                if getattr(row, "_hist_url", None):
                    self.add_tab(row._hist_url)
                    dlg.response(Gtk.ResponseType.CLOSE)

            listbox.connect("row-activated", on_row_act)
            scroll.add(listbox)
            box.pack_start(scroll, True, True, 0)
            dlg.show_all()
            resp = dlg.run()
            if resp == Gtk.ResponseType.REJECT:
                self.history.clear()
                _save_json(HISTORY_FILE, self.history)
                self._rebuild_omni_store()
                self.status_left.set_text("Browsing history cleared")
            dlg.destroy()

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
            self._rebuild_omni_store()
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
                self._persist_session()
                Gtk.main_quit()
                return
            if self.active_tab == tab_obj:
                self.switch_to_tab(self.tabs[min(idx, len(self.tabs) - 1)])
            self._persist_session()

        def update_nav_ui(self):
            wv = self.cur_wv()
            if not wv:
                return
            uri = wv.get_uri() or ""
            title = wv.get_title() or f"punkWeb {APP_VERSION}"
            self.set_title(f"{title} — punkWeb {APP_VERSION}")
            if not self.url_entry.has_focus():
                self.url_entry.set_text(uri)
            self.btn_back.set_sensitive(wv.can_go_back())
            self.btn_fwd.set_sensitive(wv.can_go_forward())
            self._update_zoom_ui(wv.get_zoom_level())

            lctx = self.lock_icon.get_style_context()
            lctx.remove_class("lock-https")
            lctx.remove_class("lock-http")
            if uri.startswith("https://"):
                self.lock_icon.set_from_icon_name("security-high-symbolic", Gtk.IconSize.MENU)
                lctx.add_class("lock-https")
            else:
                self.lock_icon.set_from_icon_name("security-medium-symbolic", Gtk.IconSize.MENU)
                lctx.add_class("lock-http")

            is_bm = any(b["url"] == uri for b in self.bookmarks)
            star_ico = "starred-symbolic" if is_bm else "non-starred-symbolic"
            self.btn_star.set_image(Gtk.Image.new_from_icon_name(star_ico, Gtk.IconSize.MENU))

            r_ico = "process-stop-symbolic" if wv.is_loading() else "view-refresh-symbolic"
            self.btn_reload.set_image(Gtk.Image.new_from_icon_name(r_ico, Gtk.IconSize.MENU))
            self.update_shield_ui()

        def on_create_popup(self, wv, nav_action):
            req = nav_action.get_request()
            uri = req.get_uri() if req else ""
            if uri:
                return self.add_tab(uri, private=getattr(wv, "_is_private", False), switch=True)
            return None

        def on_resource_started(self, wv, _resource, request):
            if not self.adblock_enabled:
                return
            req_uri = request.get_uri() or ""
            page_uri = wv.get_uri() or ""
            if should_block_url(req_uri, page_uri, self.allowlist):
                request.set_uri("about:blank")
                self.blocked_count += 1
                GLib.idle_add(self.update_shield_ui)

        def on_title_changed(self, wv, _):
            title = wv.get_title() or wv.get_uri() or "New Tab"
            t = wv._tab_obj
            prefix = "[Private] " if t["private"] else ""
            t["label"].set_text(prefix + title)
            if wv == self.cur_wv():
                self.set_title(f"{title} — punkWeb {APP_VERSION}")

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
            if event == WebKit2.LoadEvent.FINISHED:
                if not getattr(wv, "_is_private", False):
                    uri = wv.get_uri() or ""
                    title = wv.get_title() or uri
                    if uri.startswith(("http://", "https://")):
                        record_history(self.history, uri, title)
                        self._rebuild_omni_store()
                        self._persist_session()
            if wv != self.cur_wv():
                return
            if event == WebKit2.LoadEvent.STARTED:
                self.status_left.set_text("Loading...")
            elif event == WebKit2.LoadEvent.FINISHED:
                self.progress.hide()
                self.status_left.set_text("Ready")
            self.update_nav_ui()

        def on_load_failed(self, wv, _event, failing_uri, err):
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
            if ctrl and k == "h":
                self.on_show_history()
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
                if self.is_fullscreen:
                    self.unfullscreen()
                else:
                    self.fullscreen()
                self.is_fullscreen = not self.is_fullscreen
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
                    self.set_zoom(wv.get_zoom_level() + 0.1)
                return True
            if ctrl and k in ("minus", "KP_Subtract"):
                wv = self.cur_wv()
                if wv:
                    self.set_zoom(wv.get_zoom_level() - 0.1)
                return True
            if ctrl and k == "0":
                self.set_zoom(1.0)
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

    PunkWebBrowser(cli_url)
    Gtk.main()


def main():
    cli_url = sys.argv[1] if len(sys.argv) > 1 else None
    run_gui(cli_url)


if __name__ == "__main__":
    main()
