#!/usr/bin/env python3
"""Unit tests for punkWeb 2.2 core logic (headless, zero DISPLAY required)."""
import os
import tempfile
import punkweb_ui as pw


def run_tests():
    # 1. URL normalization
    assert pw.normalize_url("github.com") == "https://github.com"
    assert pw.normalize_url("https://punklang-dev.github.io") == "https://punklang-dev.github.io"
    assert pw.normalize_url("punk programming language") == "https://duckduckgo.com/?q=punk+programming+language"
    assert pw.normalize_url("") == "https://www.google.es"

    # 2. Expanded EasyList / EasyPrivacy filter engine (125+ domains + path rules + allowlist)
    assert len(pw.TRACKER_DOMAINS) >= 120, f"Expected >=120 tracker domains, got {len(pw.TRACKER_DOMAINS)}"
    assert pw.should_block_url("https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js")
    assert pw.should_block_url("https://sub.doubleclick.net/pixel")
    assert pw.should_block_url("https://static.hotjar.com/c/hotjar.js")
    assert pw.should_block_url("https://coinhive.com/lib/coinhive.min.js")
    assert pw.should_block_url("https://cdn.example.com/telemetry/v1/event")
    assert not pw.should_block_url("https://github.com/punklang-dev/punk")
    assert not pw.should_block_url("https://en.wikipedia.org/wiki/Linux")
    assert not pw.should_block_url("about:blank")
    # Per-site allowlist bypass
    assert not pw.should_block_url(
        "https://www.google-analytics.com/analytics.js",
        page_uri="https://trusted.example.org/docs",
        allowlist={"trusted.example.org"},
    )
    assert pw.should_block_url(
        "https://www.google-analytics.com/analytics.js",
        page_uri="https://other.example.org/docs",
        allowlist={"trusted.example.org"},
    )

    with tempfile.TemporaryDirectory() as td:
        # 3. History persistence, deduplication & recency sorting
        hfile = os.path.join(td, "history.json")
        hist = []
        pw.record_history(hist, "https://github.com/punklang-dev/punk", "punk repo", path=hfile)
        pw.record_history(hist, "https://punklang-dev.github.io", "punk website", path=hfile)
        pw.record_history(hist, "https://github.com/punklang-dev/punk", "punk 0.7.0", path=hfile)
        reloaded = pw.load_history(path=hfile)
        assert len(reloaded) == 2
        assert reloaded[0]["url"] == "https://github.com/punklang-dev/punk"
        assert reloaded[0]["visits"] == 2
        assert reloaded[0]["title"] == "punk 0.7.0"

        # 4. Session save/restore
        sfile = os.path.join(td, "session.json")
        pw.save_session(["https://github.com", "about:blank", "https://wikipedia.org"], 1, True, path=sfile)
        sess = pw.load_session(path=sfile)
        assert sess["tabs"] == ["https://github.com", "https://wikipedia.org"]
        assert sess["active"] == 1
        assert sess["dark"] is True

        # 5. Safe download path sanitization & deduplication
        p1 = pw.safe_download_path(td, "../../etc/passwd")
        assert os.path.dirname(p1) == td and os.path.basename(p1) == "passwd"
        open(p1, "w").close()
        p2 = pw.safe_download_path(td, "passwd")
        assert os.path.basename(p2) == "passwd (1)"

    print(f"ALL PUNKWEB 2.2 TESTS PASSED! ({len(pw.TRACKER_DOMAINS)} EasyList/EasyPrivacy domains verified)")


if __name__ == "__main__":
    run_tests()
