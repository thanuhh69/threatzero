import os

from streamlit.testing.v1 import AppTest

from scamshield import theme_and_ui

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")


def test_theme_css_has_light_dark_toggle_and_animations():
    css = theme_and_ui.build_theme_and_ui_css()
    assert 'html[data-ss-theme="light"]' in css
    assert 'html[data-ss-theme="dark"]' in css
    assert f"#{theme_and_ui.TOGGLE_BTN_ID}" in css
    assert "position: fixed;" in css
    assert "top: 14px;" in css
    assert "right: 18px;" in css
    for kf in ("@keyframes ssHeroEnter", "@keyframes ssFadeSlideUp", "@keyframes ssSpinnerPulse"):
        assert kf in css
    assert "@media (max-width: 768px)" in css
    assert "@media (prefers-reduced-motion: reduce)" in css


def test_theme_html_persists_preference_and_switches_sun_moon():
    html_doc = theme_and_ui.build_theme_html()
    assert theme_and_ui.THEME_STORAGE_KEY in html_doc
    assert "localStorage" in html_doc
    assert "MOON_SVG" in html_doc and "SUN_SVG" in html_doc
    assert 'data-theme-icon' in html_doc
    assert 'data-ss-theme' in html_doc


def test_theme_and_ui_integrates_on_all_pages(tmp_path, monkeypatch):
    db = str(tmp_path / "theme.db")
    monkeypatch.setenv("SCAMSHIELD_DB", db)
    for page_fn in ("page_overview", "page_message", "page_url", "page_image", "page_intel", "page_incident"):
        monkeypatch.setenv("SCAMSHIELD_TEST_PAGE", page_fn)
        at = AppTest.from_file(APP_PATH, default_timeout=20)
        at.run()
        assert not at.exception, f"Exception on {page_fn}: {at.exception}"
        assert at.session_state["theme_ui_mounted"] is True
        assert at.session_state["welcome_popup_mounted"] is True
