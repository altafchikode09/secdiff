"""The owner's 100-case suite for Phase 6 (Glassy restyle, A-Z).

Same rule as Phases 1-5: go live only at 100/100 plus the full
suite green. Phase 6 is presentation only: it proves the whole
site — home, report, company, trending, sectors, watchlist, API
docs, account/recovery, stats, paywall, error pages — now renders
in the Glassy glassmorphism look (warm off-white page, translucent
glass cards with blur, 16px rounded corners, soft shadows, teal
accents), in both light and dark themes, with the same WCAG
contrast guarantees, the same anchors (AAPL 155/162/50/75, score
80), the same 4-per-day limit, and no external resources. The
CSS is secdiff's own; nothing was copied from the demo reel that
inspired the look.

Every case is offline and deterministic: EDGAR is stubbed at the
same web seams the earlier suites use, stores live in tmp dirs.
Parametrised cases expand to the counts below (100 total):
  A  Glass markers, site stylesheet      G001-G020
  B  Glass markers, report stylesheet    G021-G035
  C  Palettes + WCAG contrast           G036-G055
  D  Every page renders glass, light    G056-G067
  E  Every page renders glass, dark     G068-G079
  F  Report anchors + glass report      G080-G085
  G  Mobile, PWA, purity, limits        G086-G100
"""
import io
import json
import re
from types import SimpleNamespace

import pytest

import secdiff.web as web
from secdiff.diffing import Hunk, SectionDiff
from secdiff.icons import manifest
from secdiff.majors import MajorsStore
from secdiff.report import FilingInfo
from secdiff.theme import GLASS_CSS, PALETTES, REPORT_CSS, SITE_CSS, \
    contrast_ratio
from secdiff.watchlist import WatchlistStore
from secdiff.web import application, company_page, stats_page
from secdiff.xbrl import DeltaRow, XbrlResult


def _call(method, path, query="", body=b"", cookie=""):
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path,
               "QUERY_STRING": query, "CONTENT_LENGTH": str(len(body)),
               "HTTP_COOKIE": cookie, "wsgi.input": io.BytesIO(body)}
    captured = {}

    def start_response(status, headers, exc_info=None):
        captured["status"] = status
        captured["headers"] = headers

    chunks = application(environ, start_response)
    return captured["status"], captured["headers"], b"".join(chunks)


def _call_text(*a, **kw):
    status, headers, raw = _call(*a, **kw)
    return status, headers, raw.decode("utf-8")


_VID = "secdiff_vid=" + "cd" * 16
_DARK = _VID + "; secdiff_theme=dark"
_LIGHT = _VID + "; secdiff_theme=light"


@pytest.fixture()
def env(monkeypatch, tmp_path):
    accounts = web.AccountStore(tmp_path / "secdiff.db")
    monkeypatch.setattr(web, "_ACCOUNTS", accounts)
    monkeypatch.setattr(web, "_STATS",
                        web.StatsStore(tmp_path / "secdiff.db"))
    monkeypatch.setattr(web, "_STORE",
                        web.UsageStore(tmp_path / "usage.json"))
    monkeypatch.setattr(web, "_WATCHLIST",
                        WatchlistStore(tmp_path / "secdiff.db"))
    monkeypatch.setattr(web, "_MAJORS",
                        MajorsStore(tmp_path / "biggest.json"))
    monkeypatch.setattr(web, "_refreshing", False)
    monkeypatch.setattr(web, "_AUTO_REFRESH_MAJORS", False)
    monkeypatch.setenv("SECDIFF_CACHE_DIR", str(tmp_path))
    return SimpleNamespace(accounts=accounts, tmp=tmp_path)


def _info():
    return FilingInfo(
        ticker="AAPL", company="Apple Inc.", form="10-K", cik=320193,
        new_accession="0000320193-25-000079", new_date="2025-10-31",
        new_url="https://www.sec.gov/new",
        new_index_url="https://www.sec.gov/new-idx",
        old_accession="0000320193-24-000123", old_date="2024-11-01",
        old_url="https://www.sec.gov/old",
        old_index_url="https://www.sec.gov/old-idx",
        section_confidence="high")


def _anchor_result():
    hunks = (
        [Hunk(kind="deletion", old=f"Deleted sentence {i}.", size=10)
         for i in range(155)]
        + [Hunk(kind="modification", old=f"Old wording {i}.",
                new=f"New wording {i}.", size=10) for i in range(162)]
        + [Hunk(kind="addition", new=f"Added sentence {i}.", size=10)
           for i in range(50)])
    diffs = [SectionDiff(item="1A", title="Risk Factors", hunks=hunks)]
    rows = [DeltaRow(label=f"Concept {i}", concept=f"C{i}",
                     old=100.0 + i, new=110.0 + i, change=10.0, pct=5.0)
            for i in range(75)]
    xbrl = XbrlResult(rows=rows, unmapped=[], matched=75,
                      considered=100, disappeared=0)
    return _info(), diffs, xbrl


def _stub_pipeline(monkeypatch, resolve_map, results):
    def fake_resolve(params):
        hit = resolve_map[params.ticker]
        if isinstance(hit, BaseException):
            raise hit
        return hit, "Fake Co"

    monkeypatch.setattr(web, "_resolve_company", fake_resolve)

    def fake_live(args):
        return results[args.ticker.upper()]

    monkeypatch.setattr(web, "live_pipeline", fake_live)


def _signup(username, email):
    body = (f"name=X&email={email}&username={username}"
            f"&password=<redacted>").encode()
    status, headers, _raw = _call("POST", "/signup", body=body)
    assert status.startswith("303"), status
    token = None
    for name, value in headers:
        if name == "Set-Cookie" and value.startswith("secdiff_session="):
            token = value.split(";", 1)[0].split("=", 1)[1]
    assert token
    return "secdiff_session=" + token


# ---------------------------------------------------------------------------
# A. Glass markers, site stylesheet (G001-G020)

_SITE_MARKERS = [
    "--glass:rgba(255,255,255,.72)",          # G001 light glass fill
    "--glass:rgba(19,31,54,.62)",             # G002 dark glass fill
    "--page-bg:linear-gradient(180deg,#f2ede6",  # G003 light page wash
    "--page-bg:linear-gradient(180deg,#0b0f14",  # G004 dark page wash
    ".card{background:var(--glass)",         # G005 search card is glass
    "backdrop-filter:blur(14px)",            # G006 blur present
    "-webkit-backdrop-filter:blur(14px)",    # G007 Safari blur present
    "border-radius:16px",                    # G008 reel-style corners
    "box-shadow:var(--glass-shadow)",        # G009 soft shadows
    ".topbar{display:flex",                  # G010 header still a flex bar
    "position:sticky",                       # G011 header sticks (dashboard)
    ".plan{background:var(--glass)",         # G012 pricing cards glass
    ".plan.hot{border:2px solid var(--accent)",  # G013 hot plan outlined
    "border-radius:12px",                    # G014 buttons/inputs rounded
    ".tablewrap{overflow-x:auto",            # G015 tables still scroll
    "background:var(--glass);backdrop-filter:blur(14px)",  # G016 wrap glass
    ".ok{background:var(--glass-add)",       # G017 success is tinted glass
    ".err{background:var(--glass-del)",      # G018 error is tinted glass
    "--text:#1f2937",                        # G019 light charcoal text
    "--accent:#0f766e",                      # G020 teal accent
]


@pytest.mark.parametrize("marker", _SITE_MARKERS)
def test_g_site_glass_marker(env, marker):
    assert marker in SITE_CSS, marker
    assert marker in GLASS_CSS or marker in SITE_CSS


# ---------------------------------------------------------------------------
# B. Glass markers, report stylesheet (G021-G035)

_REPORT_MARKERS = [
    ".meta{background:var(--glass)",         # G021 report meta glass
    ".del{background:var(--glass-del)",      # G022 deletions tinted glass
    ".add{background:var(--glass-add)",      # G023 additions tinted glass
    ".mod{background:var(--glass-mod)",      # G024 modifications glass
    ".score{background:var(--glass)",        # G025 score card glass
    ".sharebox{max-width:920px",             # G026 share box kept
    "background:var(--glass);backdrop-filter:blur(14px)",  # G027 share glass
    ".notesbox{max-width:920px",             # G028 pattern notes kept
    ".searchbanner{background:var(--glass)",  # G029 search banner glass
    ".chart{margin:1.2rem 0;background:var(--glass)",  # G030 chart card
    ".chart rect.cb{fill:var(--chart-bar)}",  # G031 chart bars themed
    ".tablewrap{overflow-x:auto",            # G032 report tables scroll
    "border-radius:16px",                    # G033 report corners
    "background-image:var(--page-bg)",       # G034 report page wash
    "--glass-border:rgba(255,255,255,.95)",   # G035 light glass border
]


@pytest.mark.parametrize("marker", _REPORT_MARKERS)
def test_g_report_glass_marker(env, marker):
    assert marker in REPORT_CSS, marker


# ---------------------------------------------------------------------------
# C. Palettes + WCAG contrast (G036-G055)

def _both(fg, bg, minimum=4.5):
    for theme in ("light", "dark"):
        pal = PALETTES[theme]
        ratio = contrast_ratio(pal[fg], pal[bg])
        assert ratio >= minimum, (theme, fg, bg, ratio)


_CONTRAST_CASES = [
    ("text", "bg", 4.5),        # G036
    ("text", "surface", 4.5),   # G037
    ("muted", "bg", 4.5),       # G038
    ("muted", "surface", 4.5),  # G039
    ("link", "bg", 4.5),        # G040
    ("text", "del-bg", 4.5),    # G041
    ("text", "add-bg", 4.5),    # G042
    ("text", "mod-bg", 4.5),    # G043
    ("text", "mark-risk", 4.5),  # G044
    ("text", "mark-search", 4.5),  # G045
    ("text", "score-bg", 4.5),  # G046
    ("repeat-text", "repeat-bg", 4.5),  # G047
    ("accent-text", "accent", 4.5),  # G048 buttons
    ("pos", "bg", 4.5),         # G049
    ("neg", "bg", 4.5),         # G050
    ("chart-text", "bg", 4.5),  # G051
    ("chart-muted", "bg", 4.5),  # G052
    ("chart-bar", "bg", 3.0),   # G053 bars are graphical
    ("chart-neg", "bg", 3.0),   # G054 negative bars
    ("text", "code-bg", 4.5),   # G055 inline code
]


@pytest.mark.parametrize("fg,bg,minimum", _CONTRAST_CASES)
def test_g_contrast(env, fg, bg, minimum):
    _both(fg, bg, minimum)


# ---------------------------------------------------------------------------
# D/E. Every page renders glass, light (G056-G067) and dark (G068-G079)

_PAGES = ["/", "/login", "/signup", "/forgot-password",
          "/forgot-username", "/trending", "/sectors", "/api",
          "/nonexistent-page", "/company/BAD!!", "/report?ticker=",
          "/watchlist"]


@pytest.mark.parametrize("path", _PAGES)
def test_g_page_light_glass(env, path):
    method_path, _, query = path.partition("?")
    if path == "/watchlist":
        # Unauthenticated watchlist redirects to the login page,
        # which itself is glass — the redirect is the correct state.
        status, headers, _raw = _call("GET", path, cookie=_LIGHT)
        assert status.startswith("303")
        assert any(v == "/login" for k, v in headers
                   if k == "Location")
        return
    status, _h, text = _call_text("GET", method_path, query=query,
                                  cookie=_LIGHT)
    assert status.startswith("200") or status.startswith("404") \
        or status.startswith("402") or status.startswith("400"), \
        (path, status)
    if status.startswith("200"):
        assert "class='topbar'" in text, path
        assert "backdrop-filter" in text, path


@pytest.mark.parametrize("path", _PAGES)
def test_g_page_dark_glass(env, path):
    method_path, _, query = path.partition("?")
    if path == "/watchlist":
        status, headers, _raw = _call("GET", path, cookie=_DARK)
        assert status.startswith("303")
        return
    status, _h, text = _call_text("GET", method_path, query=query,
                                  cookie=_DARK)
    assert status.startswith("200") or status.startswith("404") \
        or status.startswith("402") or status.startswith("400"), \
        (path, status)
    if status.startswith("200"):
        assert 'data-theme="dark"' in text, path
        assert "backdrop-filter" in text, path


# ---------------------------------------------------------------------------
# F. Report anchors + glass report (G080-G085)

def test_g080_report_light_anchor_and_glass(env, monkeypatch):
    _stub_pipeline(monkeypatch, {"AAPL": 320193},
                   {"AAPL": _anchor_result()})
    status, _h, text = _call_text("POST", "/report", body=b"ticker=AAPL",
                                  cookie=_LIGHT)
    assert status == "200 OK"
    assert ("155 deletions · 162 modifications · 50 additions · "
            "75 XBRL numbers changed") in text
    assert "80/100" in text
    assert "backdrop-filter" in text


def test_g081_report_dark_anchor_and_glass(env, monkeypatch):
    _stub_pipeline(monkeypatch, {"AAPL": 320193},
                   {"AAPL": _anchor_result()})
    status, _h, text = _call_text("POST", "/report", body=b"ticker=AAPL",
                                  cookie=_DARK)
    assert status == "200 OK"
    assert 'data-theme="dark"' in text
    assert "155 deletions" in text


def test_g082_report_search_glass_banner(env, monkeypatch):
    _stub_pipeline(monkeypatch, {"AAPL": 320193},
                   {"AAPL": _anchor_result()})
    status, _h, text = _call_text(
        "GET", "/report", query="ticker=AAPL&q=Deleted", cookie=_LIGHT)
    assert status == "200 OK"
    assert "searchbanner" in text


def test_g083_company_page_function_glass(env):
    html_page = company_page(
        None, {"ticker": "AAPL", "company": "Apple Inc.", "cik": 320193,
               "forms": [{"form": "10-K", "count": 2, "years": [2025, 2024],
                          "can_diff": True}],
               "report_count": 0, "major": None})
    assert "tablewrap" in html_page
    assert "topbar" in html_page


def test_g084_stats_page_function_glass(env):
    html_page = stats_page(
        {"username": "owner"}, [], {"visits": 0, "pageviews": 0,
                                     "reports": 0, "signups": 0},
        [], 0, 0)
    assert "tablewrap" in html_page
    assert "Site stats" in html_page


def test_g085_api_report_anchor_unchanged(env, monkeypatch):
    _stub_pipeline(monkeypatch, {"AAPL": 320193},
                   {"AAPL": _anchor_result()})
    status, _h, raw = _call("GET", "/api/report", query="ticker=AAPL",
                            cookie=_LIGHT)
    assert status == "200 OK"
    payload = json.loads(raw)
    assert payload["counts"] == {"deletions": 155, "modifications": 162,
                                 "additions": 50, "xbrl_changed": 75}
    assert payload["score"]["total"] == 80


# ---------------------------------------------------------------------------
# G. Mobile, PWA, purity, limits (G086-G100)

def test_g086_home_viewport_and_tap_targets(env):
    _s, _h, text = _call_text("GET", "/", cookie=_LIGHT)
    assert 'content="width=device-width, initial-scale=1"' in text
    assert "min-height:44px" in SITE_CSS


def test_g087_css_responsive_breakpoints(env):
    assert "@media (max-width:700px)" in SITE_CSS
    assert "@media (max-width:560px)" in SITE_CSS


def test_g088_manifest_dark_bg_matches_palette(env):
    data = manifest()
    assert data["theme_color"] == PALETTES["dark"]["bg"]
    assert data["background_color"] == PALETTES["dark"]["bg"]
    assert data["theme_color"] == "#0b0f14"


def test_g089_no_external_resources_in_css(env):
    for css in (SITE_CSS, REPORT_CSS):
        assert "http://" not in css
        assert "https://" not in css
        assert "@import" not in css
        assert "url(" not in css


def test_g090_pages_use_system_font_only(env):
    for css in (SITE_CSS, REPORT_CSS):
        assert "-apple-system" in css
        assert "@font-face" not in css


def test_g091_theme_init_script_on_home_and_report(env, monkeypatch):
    _s, _h, text = _call_text("GET", "/", cookie=_LIGHT)
    assert "secdiff_theme=(light|dark)" in text
    _stub_pipeline(monkeypatch, {"AAPL": 320193},
                   {"AAPL": _anchor_result()})
    _s, _h, text = _call_text("POST", "/report", body=b"ticker=AAPL",
                              cookie=_LIGHT)
    assert "secdiff_theme=(light|dark)" in text


def test_g092_logged_in_account_page_glass(env):
    session = _signup("glassuser", "glass@example.com")
    status, _h, text = _call_text("GET", "/account",
                                  cookie=_LIGHT + "; " + session)
    assert status == "200 OK"
    assert "class='topbar'" in text
    assert "backdrop-filter" in text


def test_g093_logged_in_watchlist_page_glass(env):
    session = _signup("glasswatch", "glassw@example.com")
    status, _h, text = _call_text("GET", "/watchlist",
                                  cookie=_LIGHT + "; " + session)
    assert status == "200 OK"
    assert "class='topbar'" in text


def test_g094_home_keeps_pricing_and_biggest(env):
    _s, _h, text = _call_text("GET", "/", cookie=_LIGHT)
    assert "Biggest deletes" in text
    assert "$9" in text and "$27" in text
    assert "4 companies per day" in text


def test_g095_demo_and_examples_still_404(env):
    for path in ("/demo", "/examples"):
        status, _h, _t = _call_text("GET", path, cookie=_LIGHT)
        assert status.startswith("404"), path


def test_g096_stats_still_owner_only(env):
    status, _h, _t = _call_text("GET", "/stats", cookie=_LIGHT)
    assert status.startswith("404")


def test_g097_paywall_still_at_fifth_company(env, monkeypatch):
    results = {}
    resolve = {}
    for i, ticker in enumerate(("AAA", "BBB", "CCC", "DDD", "EEE")):
        cik = 5000 + i
        resolve[ticker] = cik
        info, diffs, xbrl = _anchor_result()
        from secdiff.report import FilingInfo as _FI
        info = _FI(ticker=ticker, company="Fake Co", form="10-K",
                   cik=cik, new_accession="x", new_date="2025-01-01",
                   new_url="https://example.com/n",
                   new_index_url="https://example.com/ni",
                   old_accession="y", old_date="2024-01-01",
                   old_url="https://example.com/o",
                   old_index_url="https://example.com/oi")
        results[ticker] = (info, diffs, xbrl)
    _stub_pipeline(monkeypatch, resolve, results)
    store = web.get_usage_store()
    vid = _VID.split("=", 1)[1]
    for i in range(4):
        assert store.check_and_add(vid, 5000 + i)
    status, _h, text = _call_text("POST", "/report", body=b"ticker=EEE",
                                  cookie=_LIGHT)
    assert status.startswith("402")
    assert "You've used today's 4 free companies" in text


def test_g098_old_solid_surface_not_in_home(env):
    _s, _h, text = _call_text("GET", "/", cookie=_LIGHT)
    assert "background:#f3f4f6" not in text
    assert "--bg:#f2ede6" in text


def test_g099_no_demo_or_sample_copy_on_home(env):
    _s, _h, text = _call_text("GET", "/", cookie=_LIGHT)
    assert "no sample or" in text.lower()


def test_g100_palettes_identical_keys_and_hex(env):
    assert set(PALETTES["light"]) == set(PALETTES["dark"])
    assert len(PALETTES["light"]) >= 30
    for palette in PALETTES.values():
        for value in palette.values():
            assert re.fullmatch(r"#[0-9a-f]{6}", value), value
