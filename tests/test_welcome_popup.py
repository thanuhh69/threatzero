import os
import re

from streamlit.testing.v1 import AppTest

from scamshield import welcome_popup

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")


def test_welcome_markup_contains_exact_required_content():
    markup = welcome_popup.build_overlay_markup()
    for required in (
        "CYBER FRAUD?",
        "ACT IMMEDIATELY!",
        "1930",
        "National Cyber Crime Helpline",
        "Report cybercrime online through the Government of India's official portal:",
        "https://cybercrime.gov.in/",
        "Protect yourself and report financial cyber fraud immediately. Quick reporting can help authorities take timely action.",
        "CONTINUE TO SCAMSHIELD",
    ):
        assert required in markup, f"Missing required text: {required!r}"

    # Official portal link opens in new tab safely
    assert 'href="https://cybercrime.gov.in/"' in markup
    assert 'target="_blank"' in markup
    assert 'rel="noopener noreferrer"' in markup


def test_welcome_css_animations_palette_responsive_and_a11y():
    css = welcome_popup.build_welcome_css()
    # Brand & alert palette colors
    for color in ("#2563EB", "#0F172A", "#DC2626", "#EFF6FF", "#FFFFFF", "#64748B"):
        assert color in css, f"Expected palette color {color} in CSS"

    # Keyframe animations
    for kf in (
        "@keyframes ssOverlayIn",
        "@keyframes ssShieldSequence",
        "@keyframes ssBlueGlow",
        "@keyframes ssShieldScan",
        "@keyframes ssCircularPulse",
        "@keyframes ssCardFadeIn",
        "@keyframes ssNumberPulse",
        "@keyframes ssPhoneRing",
    ):
        assert kf in css, f"Missing keyframe {kf}"

    # Responsive + reduced motion + focus indicators
    assert "@media (max-width: 480px)" in css
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert ":focus-visible" in css
    assert "ss-w-closing" in css


def test_welcome_js_session_storage_timing_and_guards():
    html_doc = welcome_popup.build_welcome_html()
    assert f"const DURATION_MS = {welcome_popup.ANIMATION_DURATION_MS};" in html_doc
    assert welcome_popup.ANIMATION_DURATION_MS == 3000
    assert "sessionStorage" in html_doc
    assert "localStorage" not in html_doc
    # Guards against duplicate mounting and Streamlit rerun restart
    assert "hostDoc.getElementById(OVERLAY_ID)" in html_doc
    assert "isDismissed()" in html_doc
    assert "hostWin.setTimeout(showAlertCard, DURATION_MS)" in html_doc
    # Verify balanced script tag and no syntax placeholders left
    assert html_doc.count("<script>") == 1 and html_doc.count("</script>") == 1
    assert not re.search(r"\{\{[a-zA-Z0-9_]+\}\}", html_doc)


def test_welcome_popup_integrates_across_all_pages_without_errors(tmp_path, monkeypatch):
    db = str(tmp_path / "welcome.db")
    monkeypatch.setenv("SCAMSHIELD_DB", db)

    for page_fn in ("page_overview", "page_message", "page_url", "page_image", "page_intel", "page_incident"):
        monkeypatch.setenv("SCAMSHIELD_TEST_PAGE", page_fn)
        at = AppTest.from_file(APP_PATH, default_timeout=20)
        at.run()
        assert not at.exception, f"Exception on {page_fn}: {at.exception}"
        assert at.session_state["welcome_popup_mounted"] is True
