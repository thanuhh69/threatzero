"""Animated Cyber Safety Welcome Experience for ScamShield Bharat.

Displays a 3-second animated ScamShield shield intro followed by the Government
of India 1930 National Cyber Crime Helpline alert card once per browser session.
Runs purely in the browser (CSS keyframes + JavaScript + sessionStorage) so
Streamlit reruns never restart the animation and Python never blocks.
"""
import json
import os

import streamlit as st
import streamlit.components.v1 as components

SESSION_STORAGE_KEY = "scamshield_welcome_dismissed_v1"
OVERLAY_ID = "scamshield-welcome-overlay"
STYLE_ID = "scamshield-welcome-styles"
ANIMATION_DURATION_MS = 3000
DISMISS_DURATION_MS = 320
HELPLINE_NUMBER = "1930"
OFFICIAL_PORTAL_URL = "https://cybercrime.gov.in/"


def build_welcome_css() -> str:
    return f"""
#{OVERLAY_ID} {{
  position: fixed;
  inset: 0;
  z-index: 999999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: clamp(14px, 3vw, 28px);
  box-sizing: border-box;
  min-height: 100vh;
  min-height: 100dvh;
  overflow-y: auto;
  overflow-x: hidden;
  font-family: 'Manrope', 'Segoe UI', system-ui, -apple-system, sans-serif;
  color: #0F172A;
  background:
    radial-gradient(circle at 20% 20%, rgba(37, 99, 235, 0.10) 0%, rgba(37, 99, 235, 0) 46%),
    radial-gradient(circle at 82% 78%, rgba(29, 78, 216, 0.09) 0%, rgba(29, 78, 216, 0) 48%),
    linear-gradient(155deg, #FFFFFF 0%, #F5F9FF 52%, #EFF6FF 100%);
  animation: ssOverlayIn 0.48s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  transition: opacity 0.32s ease, transform 0.32s ease;
}}

#{OVERLAY_ID}::before {{
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(37, 99, 235, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(37, 99, 235, 0.045) 1px, transparent 1px);
  background-size: 40px 40px;
  mask-image: radial-gradient(circle at center, rgba(0, 0, 0, 0.72) 0%, rgba(0, 0, 0, 0) 75%);
  -webkit-mask-image: radial-gradient(circle at center, rgba(0, 0, 0, 0.72) 0%, rgba(0, 0, 0, 0) 75%);
}}

#{OVERLAY_ID}.ss-w-closing {{
  opacity: 0 !important;
  transform: scale(1.015);
  pointer-events: none;
}}

#{OVERLAY_ID} * {{
  box-sizing: border-box;
}}

.ss-w-stage {{
  position: relative;
  z-index: 1;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}}

/* ---------- Phase 1: 3-second Shield Animation ---------- */
.ss-w-shield-stage {{
  max-width: 440px;
  padding: 20px 16px;
  transition: opacity 0.36s ease, transform 0.36s ease;
}}

.ss-w-shield-stage.ss-stage-hidden {{
  display: none !important;
}}

.ss-w-shield-stage.ss-stage-leaving {{
  opacity: 0;
  transform: scale(0.95);
}}

.ss-w-shield-scene {{
  position: relative;
  width: clamp(148px, 34vw, 186px);
  height: clamp(148px, 34vw, 186px);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
}}

.ss-w-glow {{
  position: absolute;
  inset: 10px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(37, 99, 235, 0.28) 0%, rgba(37, 99, 235, 0.10) 48%, rgba(37, 99, 235, 0) 74%);
  animation: ssBlueGlow 3s ease-in-out forwards;
}}

.ss-w-pulse {{
  position: absolute;
  inset: 14px;
  border-radius: 50%;
  border: 2px solid rgba(37, 99, 235, 0.36);
  opacity: 0;
  transform: scale(0.76);
  pointer-events: none;
}}

.ss-w-pulse-1 {{
  animation: ssCircularPulse 1.05s cubic-bezier(0.22, 1, 0.36, 1) 1.5s forwards;
}}

.ss-w-pulse-2 {{
  animation: ssCircularPulse 1.05s cubic-bezier(0.22, 1, 0.36, 1) 1.82s forwards;
}}

.ss-w-shield-wrap {{
  position: relative;
  width: clamp(104px, 24vw, 128px);
  height: clamp(114px, 26vw, 140px);
  display: flex;
  align-items: center;
  justify-content: center;
  transform-origin: center center;
  animation: ssShieldSequence 3s cubic-bezier(0.22, 1, 0.36, 1) forwards;
  filter: drop-shadow(0 14px 26px rgba(15, 23, 42, 0.16));
}}

.ss-w-shield-svg {{
  width: 100%;
  height: 100%;
  display: block;
}}

.ss-w-scan-beam {{
  opacity: 0;
  transform: translateX(-96px);
  animation: ssShieldScan 1.0s ease-in-out 1.5s forwards;
}}

.ss-w-brand-title {{
  margin: 0;
  font-size: clamp(1.45rem, 4.4vw, 1.95rem);
  font-weight: 800;
  letter-spacing: 0.04em;
  color: #0F172A;
  line-height: 1.2;
  opacity: 0;
  animation: ssTextRise 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.2s forwards;
}}

.ss-w-brand-accent {{
  color: #2563EB;
}}

.ss-w-brand-sub {{
  margin: 8px 0 0;
  font-size: clamp(0.9rem, 2.5vw, 1rem);
  font-weight: 600;
  color: #64748B;
  letter-spacing: 0.02em;
  opacity: 0;
  animation: ssTextRise 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.32s forwards;
}}

.ss-w-progress {{
  width: 180px;
  height: 4px;
  border-radius: 999px;
  background: rgba(37, 99, 235, 0.14);
  overflow: hidden;
  margin-top: 22px;
}}

.ss-w-progress-fill {{
  height: 100%;
  width: 0%;
  border-radius: 999px;
  background: linear-gradient(90deg, #2563EB, #1D4ED8);
  animation: ssProgressBar 3s linear forwards;
}}

/* ---------- Phase 2: Cyber Safety Alert Card (1930) ---------- */
.ss-w-alert-card {{
  display: none;
  width: 100%;
  max-width: 540px;
  background: #FFFFFF;
  border: 1px solid #DBEAFE;
  border-top: 5px solid #2563EB;
  border-radius: 20px;
  padding: clamp(22px, 4.5vw, 38px) clamp(18px, 4.5vw, 36px);
  box-shadow:
    0 22px 50px rgba(37, 99, 235, 0.13),
    0 6px 18px rgba(15, 23, 42, 0.06);
  text-align: center;
  position: relative;
  z-index: 2;
}}

.ss-w-alert-card.ss-card-visible {{
  display: block;
  animation: ssCardFadeIn 0.45s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}}

.ss-w-card-badge {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: #EFF6FF;
  border: 1px solid #BFDBFE;
  color: #1D4ED8;
  font-size: 0.8rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  margin-bottom: 14px;
}}

.ss-w-card-heading {{
  margin: 0;
  color: #0F172A;
  font-size: clamp(1.35rem, 4.4vw, 1.8rem);
  font-weight: 800;
  line-height: 1.24;
  letter-spacing: -0.015em;
}}

.ss-w-card-heading-line {{
  display: block;
}}

.ss-w-helpline-box {{
  margin: 18px 0 16px;
  padding: clamp(16px, 3.6vw, 22px) 16px;
  border-radius: 16px;
  background: linear-gradient(180deg, #FEF2F2 0%, #FFF7F7 100%);
  border: 1px solid #FECACA;
}}

.ss-w-helpline-row {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: clamp(10px, 2.6vw, 16px);
}}

.ss-w-phone-icon {{
  width: clamp(46px, 11vw, 56px);
  height: clamp(46px, 11vw, 56px);
  border-radius: 14px;
  background: #EFF6FF;
  border: 1px solid #BFDBFE;
  color: #2563EB;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 14px rgba(37, 99, 235, 0.14);
  animation: ssPhoneRing 2.6s ease-in-out infinite;
  flex-shrink: 0;
}}

.ss-w-helpline-number {{
  font-size: clamp(3.15rem, 11vw, 4.5rem);
  font-weight: 900;
  line-height: 1;
  letter-spacing: 0.06em;
  color: #DC2626;
  text-shadow: 0 4px 18px rgba(220, 38, 38, 0.18);
  animation: ssNumberPulse 2.4s ease-in-out infinite;
}}

.ss-w-helpline-label {{
  margin-top: 8px;
  font-size: clamp(0.98rem, 2.8vw, 1.12rem);
  font-weight: 700;
  color: #0F172A;
}}

.ss-w-portal-box {{
  margin: 16px 0;
  padding: 14px 16px;
  border-radius: 12px;
  background: #EFF6FF;
  border: 1px solid #DBEAFE;
  color: #334155;
  font-size: clamp(0.88rem, 2.4vw, 0.96rem);
  line-height: 1.55;
}}

.ss-w-portal-link {{
  display: inline-block;
  margin-top: 6px;
  color: #2563EB;
  font-weight: 800;
  font-size: clamp(0.95rem, 2.7vw, 1.05rem);
  text-decoration: underline;
  text-underline-offset: 3px;
  overflow-wrap: anywhere;
  border-radius: 6px;
  padding: 2px 6px;
  transition: color 0.18s ease, background-color 0.18s ease;
}}

.ss-w-portal-link:hover {{
  color: #1D4ED8;
  background-color: rgba(37, 99, 235, 0.08);
}}

.ss-w-portal-link:focus-visible {{
  outline: 3px solid #93C5FD;
  outline-offset: 2px;
}}

.ss-w-support-msg {{
  margin: 0 0 22px;
  color: #64748B;
  font-size: clamp(0.88rem, 2.4vw, 0.96rem);
  line-height: 1.6;
}}

.ss-w-continue-btn {{
  width: 100%;
  min-height: 52px;
  padding: 14px 24px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
  color: #FFFFFF;
  font-family: inherit;
  font-size: clamp(0.95rem, 2.6vw, 1.02rem);
  font-weight: 800;
  letter-spacing: 0.045em;
  text-transform: uppercase;
  cursor: pointer;
  box-shadow: 0 10px 24px rgba(37, 99, 235, 0.28);
  transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, background 0.18s ease;
  -webkit-tap-highlight-color: transparent;
}}

.ss-w-continue-btn:hover {{
  background: linear-gradient(135deg, #1D4ED8 0%, #0F172A 100%);
  transform: translateY(-2px);
  box-shadow: 0 14px 28px rgba(15, 23, 42, 0.24);
}}

.ss-w-continue-btn:active {{
  transform: translateY(0) scale(0.985);
  box-shadow: 0 6px 14px rgba(37, 99, 235, 0.24);
}}

.ss-w-continue-btn:focus-visible {{
  outline: 3px solid #93C5FD;
  outline-offset: 3px;
}}

/* ---------- Keyframes ---------- */
@keyframes ssOverlayIn {{
  0% {{ opacity: 0; }}
  100% {{ opacity: 1; }}
}}

/* 0.0-0.5s pop, 0.5-1.5s gentle bounce + glow, 1.5-2.5s scan hold, 2.5-3.0s settle */
@keyframes ssShieldSequence {{
  0% {{
    opacity: 0;
    transform: scale(0.68) translateY(10px);
    filter: drop-shadow(0 6px 12px rgba(15, 23, 42, 0.10));
  }}
  14% {{
    opacity: 1;
    transform: scale(1.05) translateY(0);
    filter: drop-shadow(0 14px 26px rgba(37, 99, 235, 0.24));
  }}
  17% {{
    opacity: 1;
    transform: scale(1.0) translateY(0);
  }}
  27% {{
    transform: scale(1.03) translateY(-10px);
    filter: drop-shadow(0 20px 34px rgba(37, 99, 235, 0.38));
  }}
  36% {{
    transform: scale(0.99) translateY(0);
    filter: drop-shadow(0 14px 28px rgba(37, 99, 235, 0.30));
  }}
  43% {{
    transform: scale(1.02) translateY(-5px);
    filter: drop-shadow(0 18px 32px rgba(37, 99, 235, 0.36));
  }}
  50% {{
    transform: scale(1.0) translateY(0);
    filter: drop-shadow(0 16px 30px rgba(37, 99, 235, 0.34));
  }}
  83% {{
    transform: scale(1.01) translateY(0);
    filter: drop-shadow(0 16px 32px rgba(37, 99, 235, 0.34));
  }}
  94% {{
    opacity: 1;
    transform: scale(1.0) translateY(0);
    filter: drop-shadow(0 12px 24px rgba(37, 99, 235, 0.22));
  }}
  100% {{
    opacity: 0.92;
    transform: scale(0.98) translateY(0);
    filter: drop-shadow(0 10px 20px rgba(37, 99, 235, 0.16));
  }}
}}

@keyframes ssBlueGlow {{
  0% {{ opacity: 0; transform: scale(0.72); }}
  17% {{ opacity: 0.72; transform: scale(0.96); }}
  36% {{ opacity: 1; transform: scale(1.12); }}
  50% {{ opacity: 0.88; transform: scale(1.02); }}
  70% {{ opacity: 1; transform: scale(1.08); }}
  100% {{ opacity: 0.78; transform: scale(1.0); }}
}}

@keyframes ssShieldScan {{
  0% {{ opacity: 0; transform: translateX(-80px); }}
  15% {{ opacity: 0.95; }}
  85% {{ opacity: 0.95; }}
  100% {{ opacity: 0; transform: translateX(92px); }}
}}

@keyframes ssCircularPulse {{
  0% {{ opacity: 0.65; transform: scale(0.76); }}
  100% {{ opacity: 0; transform: scale(1.42); }}
}}

@keyframes ssTextRise {{
  0% {{ opacity: 0; transform: translateY(8px); }}
  100% {{ opacity: 1; transform: translateY(0); }}
}}

@keyframes ssProgressBar {{
  0% {{ width: 0%; }}
  100% {{ width: 100%; }}
}}

@keyframes ssCardFadeIn {{
  0% {{ opacity: 0; transform: translateY(18px) scale(0.97); }}
  100% {{ opacity: 1; transform: translateY(0) scale(1); }}
}}

@keyframes ssNumberPulse {{
  0%, 100% {{
    transform: scale(1);
    text-shadow: 0 4px 18px rgba(220, 38, 38, 0.18);
  }}
  50% {{
    transform: scale(1.03);
    text-shadow: 0 6px 26px rgba(220, 38, 38, 0.34);
  }}
}}

@keyframes ssPhoneRing {{
  0%, 72%, 100% {{ transform: rotate(0deg) scale(1); }}
  78% {{ transform: rotate(-10deg) scale(1.04); }}
  84% {{ transform: rotate(10deg) scale(1.04); }}
  90% {{ transform: rotate(-6deg) scale(1.02); }}
  95% {{ transform: rotate(4deg) scale(1.01); }}
}}

/* ---------- Mobile fine-tuning ---------- */
@media (max-width: 480px) {{
  #{OVERLAY_ID} {{
    align-items: center;
    padding: 12px;
  }}
  .ss-w-alert-card {{
    border-radius: 16px;
    padding: 20px 16px;
  }}
  .ss-w-helpline-box {{
    margin: 14px 0 12px;
    padding: 14px 12px;
  }}
  .ss-w-support-msg {{
    margin-bottom: 18px;
  }}
}}

/* ---------- Reduced motion accessibility ---------- */
@media (prefers-reduced-motion: reduce) {{
  #{OVERLAY_ID},
  .ss-w-shield-wrap,
  .ss-w-glow,
  .ss-w-pulse,
  .ss-w-scan-beam,
  .ss-w-brand-title,
  .ss-w-brand-sub,
  .ss-w-alert-card,
  .ss-w-phone-icon,
  .ss-w-helpline-number,
  .ss-w-continue-btn {{
    animation: none !important;
    transition: opacity 0.15s ease !important;
    opacity: 1 !important;
    transform: none !important;
  }}
  .ss-w-pulse,
  .ss-w-scan-beam {{
    display: none !important;
  }}
  .ss-w-progress-fill {{
    animation: ssProgressBar 3s linear forwards !important;
  }}
}}
"""


def build_overlay_markup() -> str:
    return f"""
<div class="ss-w-stage ss-w-shield-stage" id="ss-w-shield-stage" aria-live="polite">
  <div class="ss-w-shield-scene" aria-hidden="true">
    <div class="ss-w-glow"></div>
    <div class="ss-w-pulse ss-w-pulse-1"></div>
    <div class="ss-w-pulse ss-w-pulse-2"></div>
    <div class="ss-w-shield-wrap">
      <svg class="ss-w-shield-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 132" role="img" aria-label="ScamShield Bharat Shield">
        <defs>
          <clipPath id="ss-shield-clip">
            <path d="M60 6 L108 22 V62 C108 92 88 111 60 122 C32 111 12 92 12 62 V22 Z"/>
          </clipPath>
          <linearGradient id="ss-scan-grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#60A5FA" stop-opacity="0"/>
            <stop offset="45%" stop-color="#93C5FD" stop-opacity="0.72"/>
            <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.95"/>
            <stop offset="55%" stop-color="#93C5FD" stop-opacity="0.72"/>
            <stop offset="100%" stop-color="#60A5FA" stop-opacity="0"/>
          </linearGradient>
        </defs>
        <path d="M60 6 L108 22 V62 C108 92 88 111 60 122 C32 111 12 92 12 62 V22 Z" fill="#0F172A"/>
        <path d="M60 18 L97 30 V62 C97 85 82 100 60 109 Z" fill="#2563EB"/>
        <path d="M60 18 L23 30 V62 C23 85 38 100 60 109 Z" fill="#1D4ED8" opacity="0.32"/>
        <path d="M38 64 L54 80 L84 48" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
        <g clip-path="url(#ss-shield-clip)">
          <rect class="ss-w-scan-beam" x="0" y="0" width="38" height="132" fill="url(#ss-scan-grad)"/>
        </g>
      </svg>
    </div>
  </div>
  <h1 class="ss-w-brand-title">SCAMSHIELD <span class="ss-w-brand-accent">BHARAT</span></h1>
  <p class="ss-w-brand-sub">Detect Early. Stay Safe. Stay Protected.</p>
  <div class="ss-w-progress" aria-hidden="true"><div class="ss-w-progress-fill"></div></div>
</div>

<div class="ss-w-alert-card" id="ss-w-alert-card" role="document" aria-labelledby="ss-w-alert-heading">
  <div class="ss-w-card-badge">
    <svg width="16" height="16" viewBox="0 0 60 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M30 4 L54 12 V32 C54 47 44 56 30 61 C16 56 6 47 6 32 V12 Z" fill="#0F172A"/>
      <path d="M30 11 L48 17 V32 C48 43 41 50 30 54 Z" fill="#2563EB"/>
      <path d="M19 32 L27 40 L42 24" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <span>ScamShield Bharat · Cyber Safety Alert</span>
  </div>

  <h2 class="ss-w-card-heading" id="ss-w-alert-heading">
    <span class="ss-w-card-heading-line">CYBER FRAUD?</span>
    <span class="ss-w-card-heading-line">ACT IMMEDIATELY!</span>
  </h2>

  <div class="ss-w-helpline-box">
    <div class="ss-w-helpline-row">
      <span class="ss-w-phone-icon" aria-hidden="true">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>
        </svg>
      </span>
      <span class="ss-w-helpline-number" aria-label="Helpline number {HELPLINE_NUMBER}">{HELPLINE_NUMBER}</span>
    </div>
    <div class="ss-w-helpline-label">National Cyber Crime Helpline</div>
  </div>

  <div class="ss-w-portal-box">
    <div>Report cybercrime online through the Government of India's official portal:</div>
    <a class="ss-w-portal-link" href="{OFFICIAL_PORTAL_URL}" target="_blank" rel="noopener noreferrer">{OFFICIAL_PORTAL_URL}</a>
  </div>

  <p class="ss-w-support-msg">
    Protect yourself and report financial cyber fraud immediately. Quick reporting can help authorities take timely action.
  </p>

  <button type="button" class="ss-w-continue-btn" id="ss-w-continue-btn" aria-label="Continue to ScamShield">
    CONTINUE TO SCAMSHIELD
  </button>
</div>
"""


def build_welcome_html() -> str:
    css_json = json.dumps(build_welcome_css())
    markup_json = json.dumps(build_overlay_markup())
    key_json = json.dumps(SESSION_STORAGE_KEY)
    overlay_id_json = json.dumps(OVERLAY_ID)
    style_id_json = json.dumps(STYLE_ID)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;overflow:hidden;">
<script>
(function () {{
  const SESSION_KEY = {key_json};
  const OVERLAY_ID = {overlay_id_json};
  const STYLE_ID = {style_id_json};
  const DURATION_MS = {ANIMATION_DURATION_MS};
  const DISMISS_MS = {DISMISS_DURATION_MS};

  function getHostWindow() {{
    try {{
      if (window.parent && window.parent.document) {{
        return window.parent;
      }}
    }} catch (_err) {{
      // Cross-origin parent fallback
    }}
    return window;
  }}

  const hostWin = getHostWindow();
  const hostDoc = hostWin.document;

  // Collapse the tiny Streamlit iframe container so it never adds whitespace to the app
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

  function isDismissed() {{
    if (hostWin.__scamshieldWelcomeDismissed === true) {{
      return true;
    }}
    try {{
      if (hostWin.sessionStorage && hostWin.sessionStorage.getItem(SESSION_KEY) === "1") {{
        return true;
      }}
    }} catch (_err) {{}}
    try {{
      if (window.sessionStorage && window.sessionStorage.getItem(SESSION_KEY) === "1") {{
        return true;
      }}
    }} catch (_err) {{}}
    return false;
  }}

  function markDismissed() {{
    hostWin.__scamshieldWelcomeDismissed = true;
    try {{
      if (hostWin.sessionStorage) {{
        hostWin.sessionStorage.setItem(SESSION_KEY, "1");
      }}
    }} catch (_err) {{}}
    try {{
      if (window.sessionStorage) {{
        window.sessionStorage.setItem(SESSION_KEY, "1");
      }}
    }} catch (_err) {{}}
  }}

  // Already dismissed during this browser session -> never show or restart
  if (isDismissed()) {{
    return;
  }}

  // Overlay already active on screen -> do NOT duplicate or restart animation on Streamlit reruns
  if (hostDoc.getElementById(OVERLAY_ID)) {{
    return;
  }}

  // Inject styles once into host document head
  if (!hostDoc.getElementById(STYLE_ID)) {{
    const styleEl = hostDoc.createElement("style");
    styleEl.id = STYLE_ID;
    styleEl.textContent = {css_json};
    (hostDoc.head || hostDoc.documentElement).appendChild(styleEl);
  }}

  // Create and attach full-screen welcome overlay directly on host document body
  const overlay = hostDoc.createElement("div");
  overlay.id = OVERLAY_ID;
  overlay.setAttribute("role", "dialog");
  overlay.setAttribute("aria-modal", "true");
  overlay.setAttribute("aria-label", "ScamShield Bharat Cyber Safety Welcome");
  overlay.innerHTML = {markup_json};

  const prevOverflow = hostDoc.documentElement.style.overflow;
  hostDoc.documentElement.style.overflow = "hidden";
  hostDoc.body.appendChild(overlay);

  const shieldStage = overlay.querySelector("#ss-w-shield-stage");
  const alertCard = overlay.querySelector("#ss-w-alert-card");
  const portalLink = overlay.querySelector(".ss-w-portal-link");
  const continueBtn = overlay.querySelector("#ss-w-continue-btn");

  function showAlertCard() {{
    if (!hostDoc.getElementById(OVERLAY_ID) || isDismissed()) {{
      return;
    }}
    if (shieldStage) {{
      shieldStage.classList.add("ss-stage-hidden");
    }}
    if (alertCard) {{
      alertCard.classList.add("ss-card-visible");
      overlay.setAttribute("aria-labelledby", "ss-w-alert-heading");
    }}
    if (continueBtn) {{
      try {{
        continueBtn.focus({{ preventScroll: true }});
      }} catch (_err) {{
        continueBtn.focus();
      }}
    }}
  }}

  function handleKeydown(ev) {{
    if (!hostDoc.getElementById(OVERLAY_ID) || !alertCard || !alertCard.classList.contains("ss-card-visible")) {{
      return;
    }}
    if (ev.key === "Tab" && portalLink && continueBtn) {{
      const active = hostDoc.activeElement;
      if (ev.shiftKey && active === portalLink) {{
        ev.preventDefault();
        continueBtn.focus();
      }} else if (!ev.shiftKey && active === continueBtn) {{
        ev.preventDefault();
        portalLink.focus();
      }}
    }}
  }}

  function dismissOverlay() {{
    if (hostWin.__scamshieldWelcomeTimer) {{
      hostWin.clearTimeout(hostWin.__scamshieldWelcomeTimer);
      hostWin.__scamshieldWelcomeTimer = null;
    }}
    hostDoc.removeEventListener("keydown", handleKeydown);
    markDismissed();
    overlay.classList.add("ss-w-closing");
    hostWin.setTimeout(function () {{
      if (overlay && overlay.parentNode) {{
        overlay.parentNode.removeChild(overlay);
      }}
      hostDoc.documentElement.style.overflow = prevOverflow || "";
    }}, DISMISS_MS);
  }}

  hostDoc.addEventListener("keydown", handleKeydown);
  if (continueBtn) {{
    continueBtn.addEventListener("click", dismissOverlay);
  }}

  // Schedule exact 3-second transition on hostWin so Streamlit reruns cannot cancel it
  if (hostWin.__scamshieldWelcomeTimer) {{
    hostWin.clearTimeout(hostWin.__scamshieldWelcomeTimer);
  }}
  hostWin.__scamshieldWelcomeTimer = hostWin.setTimeout(showAlertCard, DURATION_MS);
}})();
</script>
</body>
</html>
"""


def render_welcome_popup() -> None:
    """Mount the once-per-browser-session Cyber Safety Welcome overlay."""
    if os.environ.get("SCAMSHIELD_DISABLE_WELCOME") == "1":
        return
    if st.session_state.get("welcome_popup_dismissed", False):
        return
    st.session_state.setdefault("welcome_popup_mounted", False)
    html_doc = build_welcome_html()
    if hasattr(st, "iframe"):
        st.iframe(html_doc, height=1, width=1)
    else:
        components.html(html_doc, height=0, scrolling=False)
    st.session_state["welcome_popup_mounted"] = True
