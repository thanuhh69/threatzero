"""Dark/Light theme toggle and polished UI animations for ScamShield Bharat.

Injects a floating icon-only Sun/Moon theme toggle in the top-right corner,
persists user theme preference in browser localStorage, applies readable light
and dark theme variables across all ScamShield components and Streamlit widgets,
and adds smooth card/dashboard/button/icon/loading animations.
"""
import json
import os

import streamlit as st
import streamlit.components.v1 as components

THEME_STORAGE_KEY = "scamshield_theme_v1"
TOGGLE_BTN_ID = "scamshield-theme-toggle"
THEME_STYLE_ID = "scamshield-theme-styles"


def build_theme_and_ui_css() -> str:
    return f"""
:root,
html[data-ss-theme="light"] {{
  --ss-bg: #FFFFFF;
  --ss-bg-soft: #F5F7FB;
  --ss-card-bg: #FFFFFF;
  --ss-card-soft: #F5F7FB;
  --ss-border: #E3E8F2;
  --ss-border-hover: #BFDBFE;
  --ss-text: #0F172A;
  --ss-heading: #0B1F4B;
  --ss-muted: #5B6B86;
  --ss-body: #43526E;
  --ss-hint: #7A889F;
  --ss-primary: #1D4ED8;
  --ss-primary-bright: #2563EB;
  --ss-primary-hover: #0B1F4B;
  --ss-code-bg: #F1F4FA;
  --ss-code-text: #0B1F4B;
  --ss-warn-bg: #FFF7E6;
  --ss-warn-border: #F3D9A4;
  --ss-warn-text: #7A4B00;
  --ss-input-bg: #FFFFFF;
  --ss-input-border: #D5DCEB;
  --ss-shadow-sm: 0 2px 6px rgba(11, 31, 75, 0.05);
  --ss-shadow-md: 0 10px 24px rgba(11, 31, 75, 0.09);
  --ss-toggle-bg: rgba(255, 255, 255, 0.94);
  --ss-toggle-border: #D5DCEB;
  --ss-toggle-color: #0B1F4B;
  --ss-toggle-shadow: 0 4px 14px rgba(15, 23, 42, 0.10);
}}

html[data-ss-theme="dark"] {{
  --ss-bg: #0B1120;
  --ss-bg-soft: #111827;
  --ss-card-bg: #131C31;
  --ss-card-soft: #17223B;
  --ss-border: #24324D;
  --ss-border-hover: #3B82F6;
  --ss-text: #F1F5F9;
  --ss-heading: #F8FAFC;
  --ss-muted: #94A3B8;
  --ss-body: #CBD5E1;
  --ss-hint: #94A3B8;
  --ss-primary: #3B82F6;
  --ss-primary-bright: #60A5FA;
  --ss-primary-hover: #2563EB;
  --ss-code-bg: #1E293B;
  --ss-code-text: #E2E8F0;
  --ss-warn-bg: #2B2112;
  --ss-warn-border: #854D0E;
  --ss-warn-text: #FDE68A;
  --ss-input-bg: #0F172A;
  --ss-input-border: #334155;
  --ss-shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.30);
  --ss-shadow-md: 0 12px 28px rgba(0, 0, 0, 0.44);
  --ss-toggle-bg: rgba(19, 28, 49, 0.94);
  --ss-toggle-border: #334155;
  --ss-toggle-color: #FBBF24;
  --ss-toggle-shadow: 0 4px 16px rgba(0, 0, 0, 0.38);
}}

/* ---------- Theme-aware App & Sidebar Surfaces ---------- */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"] {{
  background-color: var(--ss-bg) !important;
  color: var(--ss-text) !important;
  transition: background-color 0.25s ease, color 0.25s ease;
}}

section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {{
  background-color: var(--ss-bg-soft) !important;
  border-right-color: var(--ss-border) !important;
  color: var(--ss-text) !important;
  transition: background-color 0.25s ease, border-color 0.25s ease;
}}

h1, h2, h3, h4,
.stApp h1, .stApp h2, .stApp h3 {{
  color: var(--ss-heading) !important;
  transition: color 0.25s ease;
}}

.ss-sub {{
  color: var(--ss-muted) !important;
}}

.ss-card {{
  background: var(--ss-card-bg) !important;
  border: 1px solid var(--ss-border) !important;
  box-shadow: var(--ss-shadow-sm) !important;
  animation: ssFadeSlideUp 0.42s cubic-bezier(0.16, 1, 0.3, 1) both;
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 0.22s ease,
              border-color 0.22s ease,
              background-color 0.25s ease;
}}

.ss-card:hover {{
  transform: translateY(-2px);
  box-shadow: var(--ss-shadow-md) !important;
  border-color: var(--ss-border-hover) !important;
}}

.ss-card.soft {{
  background: var(--ss-card-soft) !important;
}}

.ss-hero {{
  background: var(--ss-card-bg) !important;
  border: 1px solid var(--ss-border) !important;
  border-left: 6px solid var(--ss-primary) !important;
  box-shadow: var(--ss-shadow-sm) !important;
  animation: ssHeroEnter 0.46s cubic-bezier(0.16, 1, 0.3, 1) both;
  transition: background-color 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}}

.ss-hero h2 {{
  color: var(--ss-heading) !important;
}}

.ss-hero p {{
  color: var(--ss-body) !important;
}}

.ss-kpi .l {{
  color: var(--ss-muted) !important;
}}

.ss-kpi .v {{
  color: var(--ss-heading) !important;
}}

.ss-kpi .h {{
  color: var(--ss-hint) !important;
}}

.ss-ind {{
  background: var(--ss-card-bg) !important;
  border-color: var(--ss-border) !important;
  animation: ssFadeSlideUp 0.38s cubic-bezier(0.16, 1, 0.3, 1) both;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.25s ease;
}}

.ss-ind:hover {{
  transform: translateY(-1.5px);
  box-shadow: var(--ss-shadow-sm) !important;
}}

.ss-ind .t {{
  color: var(--ss-heading) !important;
}}

.ss-ind .pts {{
  color: var(--ss-primary-bright) !important;
}}

.ss-ind .pts.z {{
  color: var(--ss-hint) !important;
}}

.ss-ind code {{
  background: var(--ss-code-bg) !important;
  color: var(--ss-code-text) !important;
}}

.ss-ind .w {{
  color: var(--ss-body) !important;
}}

.ss-note {{
  background: var(--ss-card-soft) !important;
  border-color: var(--ss-border) !important;
  color: var(--ss-body) !important;
  animation: ssFadeSlideUp 0.38s cubic-bezier(0.16, 1, 0.3, 1) both;
  transition: background-color 0.25s ease, border-color 0.25s ease, color 0.25s ease;
}}

.ss-warn {{
  background: var(--ss-warn-bg) !important;
  border-color: var(--ss-warn-border) !important;
  color: var(--ss-warn-text) !important;
  transition: background-color 0.25s ease, border-color 0.25s ease, color 0.25s ease;
}}

/* ---------- Dark Theme Readability for Native Streamlit Controls ---------- */
html[data-ss-theme="dark"] .stApp p,
html[data-ss-theme="dark"] .stApp li,
html[data-ss-theme="dark"] .stApp label,
html[data-ss-theme="dark"] .stApp [data-testid="stWidgetLabel"] *,
html[data-ss-theme="dark"] .stApp [data-testid="stMarkdownContainer"] p,
html[data-ss-theme="dark"] .stApp [data-testid="stMarkdownContainer"] li {{
  color: var(--ss-text) !important;
}}

html[data-ss-theme="dark"] [data-testid="stCaptionContainer"],
html[data-ss-theme="dark"] [data-testid="stCaptionContainer"] * {{
  color: var(--ss-muted) !important;
}}

html[data-ss-theme="dark"] section[data-testid="stSidebar"] a,
html[data-ss-theme="dark"] section[data-testid="stSidebar"] span,
html[data-ss-theme="dark"] section[data-testid="stSidebar"] p {{
  color: #E2E8F0 !important;
}}

html[data-ss-theme="dark"] section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {{
  background-color: rgba(59, 130, 246, 0.14) !important;
}}

html[data-ss-theme="dark"] section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {{
  background-color: rgba(59, 130, 246, 0.22) !important;
}}

html[data-ss-theme="dark"] [data-testid="stLogo"],
html[data-ss-theme="dark"] section[data-testid="stSidebar"] img[alt="Logo"] {{
  filter: brightness(1.45) contrast(1.08);
}}

html[data-ss-theme="dark"] textarea,
html[data-ss-theme="dark"] input,
html[data-ss-theme="dark"] [data-baseweb="input"] > div,
html[data-ss-theme="dark"] [data-baseweb="textarea"] > div,
html[data-ss-theme="dark"] [data-baseweb="select"] > div {{
  background-color: var(--ss-input-bg) !important;
  color: var(--ss-text) !important;
  border-color: var(--ss-input-border) !important;
}}

html[data-ss-theme="dark"] [data-baseweb="select"] span,
html[data-ss-theme="dark"] [data-baseweb="select"] svg,
html[data-ss-theme="dark"] [data-baseweb="input"] input {{
  color: var(--ss-text) !important;
  fill: var(--ss-text) !important;
}}

html[data-ss-theme="dark"] [data-baseweb="popover"],
html[data-ss-theme="dark"] [data-baseweb="menu"],
html[data-ss-theme="dark"] [role="listbox"] {{
  background-color: #131C31 !important;
  color: #F1F5F9 !important;
  border: 1px solid #334155 !important;
}}

html[data-ss-theme="dark"] [role="option"] {{
  background-color: #131C31 !important;
  color: #F1F5F9 !important;
}}

html[data-ss-theme="dark"] [role="option"]:hover,
html[data-ss-theme="dark"] [role="option"][aria-selected="true"] {{
  background-color: #1E3A8A !important;
  color: #FFFFFF !important;
}}

html[data-ss-theme="dark"] div.stButton > button:not([kind="primary"]),
html[data-ss-theme="dark"] div.stDownloadButton > button:not([kind="primary"]),
html[data-ss-theme="dark"] div[data-testid="stFormSubmitButton"] > button:not([kind="primary"]) {{
  background-color: #131C31 !important;
  color: #F1F5F9 !important;
  border-color: #334155 !important;
}}

html[data-ss-theme="dark"] div.stButton > button:not([kind="primary"]):hover {{
  background-color: #1E293B !important;
  border-color: #60A5FA !important;
  color: #FFFFFF !important;
}}

html[data-ss-theme="dark"] [data-testid="stFileUploaderDropzone"] {{
  background-color: #131C31 !important;
  border-color: #334155 !important;
  color: #E2E8F0 !important;
}}

html[data-ss-theme="dark"] [data-testid="stDataFrame"] {{
  border: 1px solid #24324D !important;
  border-radius: 12px !important;
  overflow: hidden;
}}

html[data-ss-theme="dark"] [data-testid="stDataFrame"] canvas {{
  filter: invert(0.90) hue-rotate(180deg);
}}

html[data-ss-theme="dark"] [data-testid="stPlotlyChart"] {{
  background: var(--ss-card-bg);
  border: 1px solid var(--ss-border);
  border-radius: 14px;
  padding: 6px 8px;
}}

html[data-ss-theme="dark"] .js-plotly-plot .gtitle,
html[data-ss-theme="dark"] .js-plotly-plot .xtitle,
html[data-ss-theme="dark"] .js-plotly-plot .ytitle,
html[data-ss-theme="dark"] .js-plotly-plot .xtick text,
html[data-ss-theme="dark"] .js-plotly-plot .ytick text,
html[data-ss-theme="dark"] .js-plotly-plot .legendtext,
html[data-ss-theme="dark"] .js-plotly-plot .numbers,
html[data-ss-theme="dark"] .js-plotly-plot .annotation-text {{
  fill: #E2E8F0 !important;
}}

html[data-ss-theme="dark"] .js-plotly-plot .gridlayer path {{
  stroke: #1E293B !important;
}}

html[data-ss-theme="dark"] a {{
  color: #60A5FA !important;
}}

html[data-ss-theme="dark"] hr {{
  border-color: #24324D !important;
}}

/* ---------- Interactive Button, Icon & Loading Animations ---------- */
div.stButton > button,
div.stDownloadButton > button,
div[data-testid="stFormSubmitButton"] > button {{
  transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 0.2s ease,
              background-color 0.2s ease,
              border-color 0.2s ease !important;
}}

div.stButton > button:hover,
div.stDownloadButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
  transform: translateY(-1.5px);
  box-shadow: 0 8px 18px rgba(29, 78, 216, 0.16);
}}

div.stButton > button:active,
div.stDownloadButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {{
  transform: translateY(0) scale(0.985);
}}

div.stButton > button span[data-testid="stIconMaterial"],
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] span[data-testid="stIconMaterial"] {{
  display: inline-block;
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);
}}

div.stButton > button:hover span[data-testid="stIconMaterial"],
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover span[data-testid="stIconMaterial"] {{
  transform: scale(1.12);
}}

[data-testid="stPlotlyChart"] {{
  animation: ssFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) both;
}}

[data-testid="stSpinner"] {{
  animation: ssSpinnerPulse 1.4s ease-in-out infinite;
}}

/* ---------- Top-Right Floating Icon-Only Theme Toggle ---------- */
#{TOGGLE_BTN_ID} {{
  position: fixed;
  top: 14px;
  right: 18px;
  z-index: 99990;
  width: 42px;
  height: 42px;
  padding: 0;
  border-radius: 999px;
  border: 1px solid var(--ss-toggle-border);
  background: var(--ss-toggle-bg);
  color: var(--ss-toggle-color);
  box-shadow: var(--ss-toggle-shadow);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1),
              background-color 0.25s ease,
              border-color 0.25s ease,
              color 0.25s ease,
              box-shadow 0.2s ease;
  -webkit-tap-highlight-color: transparent;
}}

#{TOGGLE_BTN_ID}:hover {{
  transform: translateY(-1px) scale(1.06);
  border-color: var(--ss-primary-bright);
  box-shadow: 0 8px 20px rgba(37, 99, 235, 0.22);
}}

#{TOGGLE_BTN_ID}:active {{
  transform: scale(0.95);
}}

#{TOGGLE_BTN_ID}:focus-visible {{
  outline: 3px solid #93C5FD;
  outline-offset: 3px;
}}

#{TOGGLE_BTN_ID} svg {{
  width: 20px;
  height: 20px;
  display: block;
  transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1);
}}

#{TOGGLE_BTN_ID}:hover svg {{
  transform: rotate(18deg) scale(1.08);
}}

#{TOGGLE_BTN_ID}.ss-theme-spin svg {{
  transform: rotate(360deg);
}}

/* ---------- Animations ---------- */
@keyframes ssHeroEnter {{
  0% {{ opacity: 0; transform: translateY(12px); }}
  100% {{ opacity: 1; transform: translateY(0); }}
}}

@keyframes ssFadeSlideUp {{
  0% {{ opacity: 0; transform: translateY(10px); }}
  100% {{ opacity: 1; transform: translateY(0); }}
}}

@keyframes ssSpinnerPulse {{
  0%, 100% {{ opacity: 1; }}
  50% {{ opacity: 0.65; }}
}}

/* ---------- Responsive Polish ---------- */
@media (max-width: 768px) {{
  .block-container {{
    padding-top: 3.4rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }}
  #{TOGGLE_BTN_ID} {{
    top: 10px;
    right: 12px;
    width: 40px;
    height: 40px;
  }}
}}

@media (prefers-reduced-motion: reduce) {{
  .ss-card,
  .ss-hero,
  .ss-ind,
  .ss-note,
  [data-testid="stPlotlyChart"],
  [data-testid="stSpinner"],
  #{TOGGLE_BTN_ID},
  #{TOGGLE_BTN_ID} svg {{
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }}
}}
"""


def build_theme_html() -> str:
    css_json = json.dumps(build_theme_and_ui_css())
    key_json = json.dumps(THEME_STORAGE_KEY)
    btn_id_json = json.dumps(TOGGLE_BTN_ID)
    style_id_json = json.dumps(THEME_STYLE_ID)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;overflow:hidden;">
<script>
(function () {{
  const THEME_KEY = {key_json};
  const BTN_ID = {btn_id_json};
  const STYLE_ID = {style_id_json};

  const MOON_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  const SUN_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';

  function getHostWindow() {{
    try {{
      if (window.parent && window.parent.document) {{
        return window.parent;
      }}
    }} catch (_err) {{}}
    return window;
  }}

  const hostWin = getHostWindow();
  const hostDoc = hostWin.document;

  // Collapse tiny iframe container so it adds zero layout height
  try {{
    const frame = window.frameElement;
    if (frame) {{
      frame.style.height = "0px";
      frame.style.width = "0px";
      frame.style.border = "0";
      frame.style.position = "absolute";
      frame.style.pointerEvents = "none";
      const container = frame.closest('[data-testid="stElementContainer"], .element-container');
      if (container) {{
        container.style.height = "0px";
        container.style.minHeight = "0px";
        container.style.margin = "0px";
        container.style.padding = "0px";
        container.style.overflow = "hidden";
      }}
    }}
  }} catch (_err) {{}}

  function readSavedTheme() {{
    try {{
      const v = hostWin.localStorage && hostWin.localStorage.getItem(THEME_KEY);
      if (v === "dark" || v === "light") return v;
    }} catch (_err) {{}}
    try {{
      const v = window.localStorage && window.localStorage.getItem(THEME_KEY);
      if (v === "dark" || v === "light") return v;
    }} catch (_err) {{}}
    return hostWin.__scamshieldTheme === "dark" ? "dark" : "light";
  }}

  function saveTheme(theme) {{
    hostWin.__scamshieldTheme = theme;
    try {{
      if (hostWin.localStorage) hostWin.localStorage.setItem(THEME_KEY, theme);
    }} catch (_err) {{}}
    try {{
      if (window.localStorage) window.localStorage.setItem(THEME_KEY, theme);
    }} catch (_err) {{}}
  }}

  // Inject styles once into host head
  let styleEl = hostDoc.getElementById(STYLE_ID);
  if (!styleEl) {{
    styleEl = hostDoc.createElement("style");
    styleEl.id = STYLE_ID;
    styleEl.textContent = {css_json};
    (hostDoc.head || hostDoc.documentElement).appendChild(styleEl);
  }}

  function updateButton(btn, theme) {{
    const isDark = theme === "dark";
    btn.innerHTML = isDark ? SUN_SVG : MOON_SVG;
    btn.setAttribute("data-theme-icon", isDark ? "sun" : "moon");
    btn.setAttribute("aria-label", isDark ? "Switch to light theme" : "Switch to dark theme");
    btn.setAttribute("aria-pressed", isDark ? "true" : "false");
    btn.setAttribute("title", isDark ? "Switch to light theme" : "Switch to dark theme");
  }}

  function applyTheme(theme) {{
    hostDoc.documentElement.setAttribute("data-ss-theme", theme);
    const btn = hostDoc.getElementById(BTN_ID);
    if (btn) {{
      updateButton(btn, theme);
    }}
  }}

  // Apply persisted theme immediately
  const initialTheme = readSavedTheme();
  applyTheme(initialTheme);

  // Mount floating top-right icon-only toggle button once
  let btn = hostDoc.getElementById(BTN_ID);
  if (!btn) {{
    btn = hostDoc.createElement("button");
    btn.id = BTN_ID;
    btn.type = "button";
    updateButton(btn, initialTheme);
    btn.addEventListener("click", function () {{
      const current = hostDoc.documentElement.getAttribute("data-ss-theme") === "dark" ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      saveTheme(next);
      applyTheme(next);
      btn.classList.remove("ss-theme-spin");
      void btn.offsetWidth;
      btn.classList.add("ss-theme-spin");
      hostWin.setTimeout(function () {{
        btn.classList.remove("ss-theme-spin");
      }}, 340);
    }});
    hostDoc.body.appendChild(btn);
  }} else {{
    updateButton(btn, initialTheme);
  }}
}})();
</script>
</body>
</html>
"""


def render_theme_and_ui() -> None:
    """Mount the Dark/Light theme toggle and UI animation styles."""
    if os.environ.get("SCAMSHIELD_DISABLE_THEME_UI") == "1":
        return
    st.session_state.setdefault("theme_ui_mounted", False)
    html_doc = build_theme_html()
    if hasattr(st, "iframe"):
        st.iframe(html_doc, height=1, width=1)
    else:
        components.html(html_doc, height=0, scrolling=False)
    st.session_state["theme_ui_mounted"] = True
