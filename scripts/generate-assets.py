#!/usr/bin/env python3
"""Generate theme-aware (dark & light) vector SVG assets for @Dastgir-Siddiq's profile README.

IMPORTANT:
  This script intentionally NEVER modifies assets/header-dark.svg or assets/header-light.svg
  (the animated Solar System banner containing photo, name, and handle).
  To update the embedded avatar in those files, run `python3 embed-avatar.py`.
"""

from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PROTECTED_FILES = {"header-dark.svg", "header-light.svg"}

FONT_SANS = "'SF Pro Display','Segoe UI Variable Display','Segoe UI','Inter',Arial,system-ui,sans-serif"
FONT_MONO = "'JetBrains Mono','SF Mono','Cascadia Code','Liberation Mono',ui-monospace,monospace"

THEMES = {
    "dark": {
        "card_bg1": "#0B1026",
        "card_bg2": "#070B1A",
        "panel_bg": "#0F1733",
        "border": "#1E2A4A",
        "title": "#E6EDF3",
        "body": "#94A3B8",
        "muted": "#94A3B8",
        "pill_bg": "#111A33",
        "pill_text": "#CBD5E1",
        "star": "#E2E8F0",
        "grid": "#38BDF8",
        "glow_opacity": "0.20",
        "glow_opacity_soft": "0.10",
        "badge_bg_opacity": "0.14",
        "line_opacity": "0.28",
        "deck_bg1": "#0B1026",
        "deck_bg2": "#060A18",
        "chip_bg": "#0F172F",
        "footer_text": "#94A3B8",
        "footer_stops": ("#FCD34D", "#F472B6", "#A78BFA"),
        "sec_projects_stops": ("#FCD34D", "#F472B6", "#A78BFA"),
        "sec_recoveries_stops": ("#FDE047", "#F97316", "#FB7185"),
        "sec_stack_stops": ("#38BDF8", "#A78BFA", "#F472B6"),
        "net_hub_bg": "#0D1530",
        "net_node_bg": "#111C3D",
        "net_line": "#38BDF8",
        "net_pulse": "#67E8F9",
    },
    "light": {
        "card_bg1": "#FFFFFF",
        "card_bg2": "#F8FAFC",
        "panel_bg": "#F1F5F9",
        "border": "#CBD5E1",
        "title": "#0F172A",
        "body": "#475569",
        "muted": "#475569",
        "pill_bg": "#F1F5F9",
        "pill_text": "#334155",
        "star": "#6366F1",
        "grid": "#0284C7",
        "glow_opacity": "0.14",
        "glow_opacity_soft": "0.08",
        "badge_bg_opacity": "0.11",
        "line_opacity": "0.30",
        "deck_bg1": "#FFFFFF",
        "deck_bg2": "#F8FAFC",
        "chip_bg": "#F8FAFC",
        "footer_text": "#475569",
        "footer_stops": ("#B45309", "#BE185D", "#6D28D9"),
        "sec_projects_stops": ("#B45309", "#BE185D", "#6D28D9"),
        "sec_recoveries_stops": ("#B45309", "#C2410C", "#BE123C"),
        "sec_stack_stops": ("#0E7490", "#6D28D9", "#BE185D"),
        "net_hub_bg": "#F0F9FF",
        "net_node_bg": "#FFFFFF",
        "net_line": "#0284C7",
        "net_pulse": "#0891B2",
    },
}


def write_svg(filename: str, content: str) -> None:
    if filename in PROTECTED_FILES:
        raise RuntimeError(f"Refusing to modify protected header file: {filename}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    target = ASSETS / filename
    target.write_text(content.strip() + "\n", encoding="utf-8")


def pill_width(label: str) -> float:
    return round(max(46.0, len(label) * 6.7 + 20.0), 1)


def render_pills(pills: list[str], x: float, y: float, accent: str, t: dict, gap: float = 8.0) -> str:
    parts = []
    cx = x
    for label in pills:
        w = pill_width(label)
        esc = escape(label)
        parts.append(
            f'    <rect x="{cx}" y="{y}" width="{w}" height="23" rx="11.5" '
            f'fill="{t["pill_bg"]}" stroke="{accent}" stroke-opacity="0.34" stroke-width="1"/>'
        )
        parts.append(
            f'    <text x="{round(cx + w / 2, 2)}" y="{y + 15.2}" font-size="11" font-weight="600" '
            f'fill="{t["pill_text"]}" font-family="{FONT_SANS}" text-anchor="middle">{esc}</text>'
        )
        cx = round(cx + w + gap, 1)
    return "\n".join(parts)


def render_stars(coords: list[tuple[float, float, float, float]], color: str) -> str:
    return "\n".join(
        f'    <circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity="{op}"/>'
        for x, y, r, op in coords
    )


def render_badge(label: str, right_x: float, y: float, accent: str, t: dict, text_accent: str | None = None) -> str:
    fg = text_accent or accent
    w = round(max(52.0, len(label) * 6.5 + 28.0), 1)
    x = round(right_x - w, 1)
    esc = escape(label)
    return "\n".join([
        f'    <rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{accent}" '
        f'fill-opacity="{t["badge_bg_opacity"]}" stroke="{accent}" stroke-opacity="0.42" stroke-width="1"/>',
        f'    <circle class="dot" cx="{round(x + 11, 1)}" cy="{y + 11}" r="3" fill="{fg}"/>',
        f'    <text x="{round(x + 19 + (w - 23) / 2, 2)}" y="{y + 14.8}" font-size="10.2" font-weight="700" '
        f'letter-spacing="0.2" fill="{fg}" font-family="{FONT_MONO}" text-anchor="middle">{esc}</text>',
    ])


def render_section_header(slug: str, title: str, stops_key: str, mode: str) -> None:
    t = THEMES[mode]
    c1, c2, c3 = t[stops_key]
    esc = escape(title)
    # Center gap expands smoothly based on title length so ECG lines stay balanced
    half_gap = round(max(78.0, len(title) * 7.6 + 28.0), 1)
    left_end = round(440.0 - half_gap, 1)
    # Build crisp symmetric waveform from x=16 to left_end
    pulse_start = round(left_end - 122.0, 1)
    d = (
        f"M16 27H{pulse_start}q6 -9 12 0h12l4 6l7 -30l7 38l4 -14h12q8 -11 16 0H{left_end}"
    )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 54" width="880" height="54" role="img" aria-label="{esc}">
  <title>{esc}</title>
  <defs>
    <linearGradient id="secG" gradientUnits="userSpaceOnUse" x1="16" y1="0" x2="{left_end}" y2="0">
      <stop offset="0" stop-color="{c1}"/>
      <stop offset="0.55" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <filter id="secGlow" x="-10%" y="-80%" width="120%" height="260%">
      <feGaussianBlur stdDeviation="2.2"/>
    </filter>
  </defs>
  <style>
    .h{{font-family:{FONT_SANS};font-weight:800;font-size:24px;letter-spacing:0.3px;fill:{t['title']};text-anchor:middle}}
    .run{{animation:run 4.2s ease-in-out infinite}}
    .spark{{transform-box:fill-box;transform-origin:center;animation:tw 3.4s ease-in-out infinite}}
    .spark2{{animation-delay:-1.7s}}
    @keyframes run{{0%,100%{{stroke-dashoffset:210}}50%{{stroke-dashoffset:-790}}}}
    @keyframes tw{{0%,100%{{opacity:0.35;transform:scale(0.85)}}50%{{opacity:1;transform:scale(1.12)}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <g fill="none" stroke="url(#secG)" stroke-linecap="round" stroke-linejoin="round">
    <g>
      <path d="{d}" pathLength="1000" stroke-opacity="{t['line_opacity']}" stroke-width="1.8"/>
      <path class="run" d="{d}" pathLength="1000" stroke-width="4.2" stroke-dasharray="210 790" stroke-dashoffset="210" opacity="0.38" filter="url(#secGlow)"/>
      <path class="run" d="{d}" pathLength="1000" stroke-width="2.2" stroke-dasharray="210 790" stroke-dashoffset="210"/>
    </g>
    <g transform="translate(880 0) scale(-1 1)">
      <path d="{d}" pathLength="1000" stroke-opacity="{t['line_opacity']}" stroke-width="1.8"/>
      <path class="run" d="{d}" pathLength="1000" stroke-width="4.2" stroke-dasharray="210 790" stroke-dashoffset="210" opacity="0.38" filter="url(#secGlow)"/>
      <path class="run" d="{d}" pathLength="1000" stroke-width="2.2" stroke-dasharray="210 790" stroke-dashoffset="210"/>
    </g>
  </g>
  <path class="spark" d="M{round(left_end + 14, 1)} 21l1.8 4.2l4.2 1.8l-4.2 1.8l-1.8 4.2l-1.8 -4.2l-4.2 -1.8l4.2 -1.8z" fill="{c2}"/>
  <path class="spark spark2" d="M{round(880 - left_end - 14, 1)} 21l1.8 4.2l4.2 1.8l-4.2 1.8l-1.8 4.2l-1.8 -4.2l-4.2 -1.8l4.2 -1.8z" fill="{c3}"/>
  <text class="h" x="440" y="35">{esc}</text>
</svg>
"""
    write_svg(f"section-{slug}-{mode}.svg", svg)


def render_app_card(
    slug: str,
    title: str,
    subtitle: str,
    desc_lines: list[str],
    pills: list[str],
    badge: str,
    accent_dark: str,
    accent_light: str,
    text_dark: str,
    text_light: str,
    icon_paths: str,
    delay: str,
    mode: str,
) -> None:
    t = THEMES[mode]
    accent = accent_dark if mode == "dark" else accent_light
    text_accent = text_dark if mode == "dark" else text_light
    aria = escape(f"{title}: {' '.join(desc_lines)}")
    stars = [
        (366, 28, 1.0, 0.36), (392, 46, 0.8, 0.28), (344, 62, 0.7, 0.22),
        (386, 134, 1.1, 0.30), (318, 22, 0.65, 0.20),
    ]
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 178" width="432" height="178" role="img" aria-label="{aria}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['card_bg1']}"/>
      <stop offset="1" stop-color="{t['card_bg2']}"/>
    </linearGradient>
    <radialGradient id="gl" cx="0.96" cy="0.04" r="0.95">
      <stop offset="0" stop-color="{accent}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="0.65" stop-color="{accent}" stop-opacity="{t['glow_opacity_soft']}"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="0.35" stop-color="{accent}" stop-opacity="0.75"/>
      <stop offset="0.65" stop-color="{accent}" stop-opacity="0.75"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="c"><rect width="432" height="178" rx="18"/></clipPath>
  </defs>
  <style>
    .t{{font-family:{FONT_SANS};font-weight:700;font-size:20.5px;fill:{t['title']};letter-spacing:-0.2px}}
    .sub{{font-family:{FONT_MONO};font-weight:500;font-size:11px;fill:{text_accent};opacity:0.96}}
    .d{{font-family:{FONT_SANS};font-size:13.2px;fill:{t['body']}}}
    .halo{{fill:none;stroke:{accent};stroke-width:1.4;opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 3.8s ease-out {delay} infinite}}
    .dot{{animation:pulse 2.4s ease-in-out {delay} infinite}}
    @keyframes halo{{0%{{transform:scale(1);opacity:0.52}}100%{{transform:scale(1.88);opacity:0}}}}
    @keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.35}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <g clip-path="url(#c)">
    <rect width="432" height="178" fill="url(#bg)"/>
    <rect width="432" height="178" fill="url(#gl)"/>
    <rect x="32" y="0" width="368" height="2" fill="url(#topLine)"/>
{render_stars(stars, t['star'])}
    <circle class="halo" cx="48" cy="46" r="24"/>
    <rect x="24" y="22" width="48" height="48" rx="14" fill="{accent}" fill-opacity="0.12" stroke="{accent}" stroke-opacity="0.42" stroke-width="1.4"/>
    <g transform="translate(36 34)" fill="none" stroke="{accent}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
      {icon_paths}
    </g>
    <text class="t" x="86" y="45">{escape(title)}</text>
    <text class="sub" x="86" y="63">{escape(subtitle)}</text>
{render_badge(badge, 408, 22, accent, t, text_accent=text_accent)}
    <text class="d" x="24" y="99">{escape(desc_lines[0])}</text>
    <text class="d" x="24" y="118">{escape(desc_lines[1])}</text>
{render_pills(pills, 24, 136, accent, t)}
  </g>
  <rect x="0.75" y="0.75" width="430.5" height="176.5" rx="17.25" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""
    write_svg(f"card-{slug}-{mode}.svg", svg)


def render_personalcloud_wide(mode: str) -> None:
    t = THEMES[mode]
    accent = "#06B6D4" if mode == "dark" else "#0E7490"
    accent2 = "#A78BFA" if mode == "dark" else "#6D28D9"
    accent3 = "#34D399" if mode == "dark" else "#047857"
    aria = (
        "Personal Cloud: High-speed Android local Wi-Fi file server with direct TCP/OkHttp "
        "streaming, PIN-paired auth, up to 3 simultaneous servers, thumbnails, and chunked uploads."
    )
    stars = [
        (518, 24, 0.9, 0.35), (840, 26, 1.0, 0.42), (610, 128, 0.75, 0.25),
        (792, 134, 0.9, 0.32), (694, 18, 0.7, 0.25), (468, 138, 0.7, 0.22),
    ]
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 158" width="880" height="158" role="img" aria-label="{escape(aria)}">
  <title>Personal Cloud</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['card_bg1']}"/>
      <stop offset="1" stop-color="{t['card_bg2']}"/>
    </linearGradient>
    <radialGradient id="gl" cx="0.88" cy="0.5" r="0.52">
      <stop offset="0" stop-color="{accent}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="0.65" stop-color="{accent2}" stop-opacity="{t['glow_opacity_soft']}"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="0.3" stop-color="{accent}" stop-opacity="0.78"/>
      <stop offset="0.7" stop-color="{accent2}" stop-opacity="0.65"/>
      <stop offset="1" stop-color="{accent2}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="c"><rect width="880" height="158" rx="18"/></clipPath>
  </defs>
  <style>
    .t{{font-family:{FONT_SANS};font-weight:700;font-size:21px;fill:{t['title']};letter-spacing:-0.2px}}
    .sub{{font-family:{FONT_MONO};font-weight:500;font-size:11px;fill:{accent};opacity:0.92}}
    .d{{font-family:{FONT_SANS};font-size:13.4px;fill:{t['body']}}}
    .lbl{{font-family:{FONT_MONO};font-size:9.5px;font-weight:600;fill:{t['muted']};text-anchor:middle}}
    .halo{{fill:none;stroke:{accent};stroke-width:1.4;opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 3.8s ease-out -0.9s infinite}}
    .hubRing{{fill:none;stroke:{accent};stroke-width:1.2;opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 3.2s ease-out infinite}}
    .flow{{stroke-dasharray:5 6;animation:dash 2.2s linear infinite}}
    .flow2{{stroke-dasharray:5 6;animation:dash 2.6s linear infinite reverse}}
    .dot{{animation:pulse 2.4s ease-in-out -0.6s infinite}}
    @keyframes halo{{0%{{transform:scale(1);opacity:0.50}}100%{{transform:scale(1.85);opacity:0}}}}
    @keyframes dash{{to{{stroke-dashoffset:-22}}}}
    @keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.35}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <g clip-path="url(#c)">
    <rect width="880" height="158" fill="url(#bg)"/>
    <rect width="880" height="158" fill="url(#gl)"/>
    <rect x="64" y="0" width="752" height="2" fill="url(#topLine)"/>
{render_stars(stars, t['star'])}

    <!-- Left Content -->
    <circle class="halo" cx="48" cy="44" r="24"/>
    <rect x="24" y="20" width="48" height="48" rx="14" fill="{accent}" fill-opacity="0.12" stroke="{accent}" stroke-opacity="0.42" stroke-width="1.4"/>
    <g transform="translate(36 32)" fill="none" stroke="{accent}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
      <path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>
      <polyline points="8 13 12 9 16 13"/>
      <line x1="12" y1="9" x2="12" y2="17"/>
    </g>
    <text class="t" x="86" y="42">Personal Cloud</text>
    <text class="sub" x="86" y="60">Local Wi-Fi File Server &amp; Media Streaming</text>
{render_badge("100+ MB/s", 548, 22, accent, t)}
    <text class="d" x="24" y="88">High-speed direct TCP / OkHttp file server between Android devices — zero internet</text>
    <text class="d" x="24" y="106">or third-party cloud needed. PIN pairing, thumbnails &amp; chunked GB uploads.</text>
{render_pills(["Kotlin", "OkHttp / TCP", "Local Wi-Fi", "PIN Auth", "Video Stream"], 24, 120, accent, t)}

    <!-- Right Visual: "My Network" 3-Server Orbital Hub -->
    <rect x="564" y="16" width="292" height="126" rx="14" fill="{t['net_hub_bg']}" fill-opacity="0.72" stroke="{t['border']}" stroke-width="1"/>
    <text class="lbl" x="710" y="33">MY NETWORK · 3 SERVERS</text>
    <g stroke-width="1.6" stroke-linecap="round" fill="none">
      <line class="flow" x1="710" y1="74" x2="620" y2="55.5" stroke="{accent}"/>
      <line class="flow2" x1="710" y1="74" x2="800" y2="55.5" stroke="{accent2}"/>
      <line class="flow" x1="710" y1="74" x2="710" y2="112" stroke="{accent3}"/>
    </g>
    <!-- Hub Node -->
    <circle class="hubRing" cx="710" cy="74" r="19"/>
    <circle cx="710" cy="74" r="19" fill="{t['net_node_bg']}" stroke="{accent}" stroke-width="1.6"/>
    <g transform="translate(701 65)" fill="none" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="1" width="12" height="16" rx="2.5"/>
      <line x1="8" y1="13.5" x2="10" y2="13.5"/>
    </g>
    <!-- Server 1 -->
    <rect x="576" y="42" width="84" height="27" rx="9" fill="{t['net_node_bg']}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.2"/>
    <circle cx="588" cy="55.5" r="3" fill="{accent}"/>
    <text x="623.5" y="59" font-size="9.8" font-weight="600" fill="{t['pill_text']}" font-family="{FONT_MONO}" text-anchor="middle">Server 1</text>
    <!-- Server 2 -->
    <rect x="760" y="42" width="84" height="27" rx="9" fill="{t['net_node_bg']}" stroke="{accent2}" stroke-opacity="0.55" stroke-width="1.2"/>
    <circle cx="772" cy="55.5" r="3" fill="{accent2}"/>
    <text x="807.5" y="59" font-size="9.8" font-weight="600" fill="{t['pill_text']}" font-family="{FONT_MONO}" text-anchor="middle">Server 2</text>
    <!-- Server 3 -->
    <rect x="668" y="105" width="84" height="26" rx="9" fill="{t['net_node_bg']}" stroke="{accent3}" stroke-opacity="0.55" stroke-width="1.2"/>
    <circle cx="680" cy="118" r="3" fill="{accent3}"/>
    <text x="715.5" y="121.5" font-size="9.8" font-weight="600" fill="{t['pill_text']}" font-family="{FONT_MONO}" text-anchor="middle">Server 3</text>
  </g>
  <rect x="0.75" y="0.75" width="878.5" height="156.5" rx="17.25" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""
    write_svg(f"card-personalcloud-{mode}.svg", svg)


def render_recovery_card(
    slug: str,
    device: str,
    codename: str,
    badge: str,
    desc_lines: list[str],
    pills: list[str],
    accent_dark: str,
    accent_light: str,
    text_dark: str,
    text_light: str,
    delay: str,
    mode: str,
) -> None:
    t = THEMES[mode]
    accent = accent_dark if mode == "dark" else accent_light
    text_accent = text_dark if mode == "dark" else text_light
    aria = escape(f"OrangeFox Recovery for {device} ({codename}): {' '.join(desc_lines)}")
    stars = [
        (252, 24, 0.85, 0.34), (266, 54, 0.7, 0.25), (242, 134, 0.9, 0.28),
    ]
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 284 166" width="284" height="166" role="img" aria-label="{aria}">
  <title>{escape(device)} — OrangeFox Recovery</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['card_bg1']}"/>
      <stop offset="1" stop-color="{t['card_bg2']}"/>
    </linearGradient>
    <radialGradient id="gl" cx="0.95" cy="0.05" r="0.95">
      <stop offset="0" stop-color="{accent}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{accent}" stop-opacity="0.72"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="c"><rect width="284" height="166" rx="16"/></clipPath>
  </defs>
  <style>
    .t{{font-family:{FONT_SANS};font-weight:700;font-size:17.5px;fill:{t['title']};letter-spacing:-0.2px}}
    .sub{{font-family:{FONT_MONO};font-weight:500;font-size:10.5px;fill:{text_accent};opacity:0.96}}
    .d{{font-family:{FONT_SANS};font-size:12.2px;fill:{t['body']}}}
    .halo{{fill:none;stroke:{accent};stroke-width:1.3;opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 3.9s ease-out {delay} infinite}}
    .dot{{animation:pulse 2.4s ease-in-out {delay} infinite}}
    @keyframes halo{{0%{{transform:scale(1);opacity:0.48}}100%{{transform:scale(1.85);opacity:0}}}}
    @keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.35}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <g clip-path="url(#c)">
    <rect width="284" height="166" fill="url(#bg)"/>
    <rect width="284" height="166" fill="url(#gl)"/>
    <rect x="24" y="0" width="236" height="2" fill="url(#topLine)"/>
{render_stars(stars, t['star'])}
    <circle class="halo" cx="38" cy="38" r="19"/>
    <rect x="19" y="19" width="38" height="38" rx="11" fill="{accent}" fill-opacity="0.12" stroke="{accent}" stroke-opacity="0.42" stroke-width="1.3"/>
    <g transform="translate(27.5 27.5) scale(0.88)" fill="none" stroke="{accent}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 3 21 8 12 13 3 8Z"/>
      <path d="M3 12l9 5 9-5"/>
      <path d="M3 16l9 5 9-5"/>
    </g>
{render_badge(badge, 265, 22, accent, t, text_accent=text_accent)}
    <text class="t" x="19" y="79">{escape(device)}</text>
    <text class="sub" x="19" y="96">{escape(codename)}</text>
    <text class="d" x="19" y="116">{escape(desc_lines[0])}</text>
{render_pills(pills, 19, 128, accent, t, gap=7.0)}
  </g>
  <rect x="0.75" y="0.75" width="282.5" height="164.5" rx="15.25" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""
    write_svg(f"card-recovery-{slug}-{mode}.svg", svg)


TECH_ITEMS = [
    (
        "Android", "OS &amp; ROMs", "#3DDC84", "#15803D",
        # Simplified Android bot head
        '<path d="M5 13a7 7 0 0 1 14 0v1H5z"/><line x1="8.2" y1="6.8" x2="6.6" y2="4.2"/>'
        '<line x1="15.8" y1="6.8" x2="17.4" y2="4.2"/><circle cx="9.2" cy="10.2" r="0.8" fill="currentColor"/>'
        '<circle cx="14.8" cy="10.2" r="0.8" fill="currentColor"/><rect x="5" y="16" width="14" height="3" rx="1.5"/>',
    ),
    (
        "Kotlin", "Compose", "#A78BFA", "#6D28D9",
        # Kotlin geometric K emblem
        '<path d="M5 5h14l-7 7l7 7H5z"/>',
    ),
    (
        "Smali", "DEX / Mod", "#F472B6", "#BE185D",
        # Bytecode / assembly brackets
        '<polyline points="8 7 3 12 8 17"/><polyline points="16 7 21 12 16 17"/>'
        '<line x1="13.5" y1="6" x2="10.5" y2="18"/>',
    ),
    (
        "Java", "Android", "#FBBF24", "#B45309",
        # Cup & steam
        '<path d="M6 10h9v5a4 4 0 0 1-4 4h-1a4 4 0 0 1-4-4z"/><path d="M15 11h2a2 2 0 0 1 0 4h-2"/>'
        '<path d="M8.5 6.5c0-1.5 1.5-1.5 1.5-3"/><path d="M12.5 6.5c0-1.5 1.5-1.5 1.5-3"/>',
    ),
    (
        "Python", "Tooling", "#38BDF8", "#0284C7",
        # Interlocked dual bars / glyph
        '<rect x="6" y="4" width="12" height="7" rx="3"/><rect x="6" y="13" width="12" height="7" rx="3"/>'
        '<circle cx="9.2" cy="7.5" r="0.8" fill="currentColor"/><circle cx="14.8" cy="16.5" r="0.8" fill="currentColor"/>',
    ),
    (
        "Shell", "Bash &amp; Bat", "#4ADE80", "#16A34A",
        # Terminal prompt
        '<rect x="3" y="5" width="18" height="14" rx="2.5"/><polyline points="7 9.5 10 12 7 14.5"/>'
        '<line x1="12" y1="14.5" x2="16.5" y2="14.5"/>',
    ),
    (
        "Linux", "Recovery", "#FB923C", "#C2410C",
        # Kernel layers / chip
        '<rect x="7" y="7" width="10" height="10" rx="2"/>'
        '<path d="M9.5 4v3M14.5 4v3M9.5 17v3M14.5 17v3M4 9.5h3M4 14.5h3M17 9.5h3M17 14.5h3"/>',
    ),
    (
        "Git", "Releases", "#FB7185", "#BE123C",
        # Git branch graph
        '<circle cx="7" cy="6.5" r="2.2"/><circle cx="7" cy="17.5" r="2.2"/><circle cx="17" cy="9" r="2.2"/>'
        '<line x1="7" y1="8.7" x2="7" y2="15.3"/><path d="M17 11.2c0 3.8-4 4.2-10 4.2"/>',
    ),
]


def render_tech_stack(mode: str) -> None:
    t = THEMES[mode]
    c1, c2, c3 = t["sec_stack_stops"]
    chip_w = 97.0
    gap = 10.3
    start_x = 16.0
    chips = []
    delay_rules = []
    for idx, (name, sub, dark_col, light_col, icon) in enumerate(TECH_ITEMS):
        x = round(start_x + idx * (chip_w + gap), 1)
        col = dark_col if mode == "dark" else light_col
        delay = f"{round(idx * 0.28, 2)}s"
        delay_rules.append(f"    .d{idx}{{animation-delay:{delay}}}")
        icon_colored = icon.replace("currentColor", col)
        chips.append(
            f"""    <g transform="translate({x}, 22)">
      <rect width="{chip_w}" height="86" rx="14" fill="{t['chip_bg']}" stroke="{col}" stroke-opacity="0.34" stroke-width="1.2"/>
      <rect class="glowBar d{idx}" x="22" y="1" width="53" height="2.2" rx="1.1" fill="{col}"/>
      <rect x="33.5" y="13" width="30" height="30" rx="9" fill="{col}" fill-opacity="0.13"/>
      <g transform="translate(38.5 18) scale(0.833)" fill="none" stroke="{col}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round">{icon_colored}</g>
      <text x="{chip_w / 2}" y="58.5" font-size="12.5" font-weight="700" fill="{t['title']}" font-family="{FONT_SANS}" text-anchor="middle">{name}</text>
      <text x="{chip_w / 2}" y="74.5" font-size="10" font-weight="600" fill="{t['body']}" font-family="{FONT_MONO}" text-anchor="middle">{sub}</text>
    </g>"""
        )

    stars = [
        (46, 12, 0.9, 0.3), (210, 118, 0.8, 0.25), (440, 10, 1.0, 0.32),
        (660, 119, 0.8, 0.28), (835, 13, 0.9, 0.34),
    ]
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 130" width="880" height="130" role="img" aria-label="Tech Stack: Android, Kotlin, Smali, Java, Python, Shell, Linux, Git">
  <title>Tech Stack</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['deck_bg1']}"/>
      <stop offset="1" stop-color="{t['deck_bg2']}"/>
    </linearGradient>
    <linearGradient id="orbit" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c1}" stop-opacity="0.1"/>
      <stop offset="0.5" stop-color="{c2}" stop-opacity="0.38"/>
      <stop offset="1" stop-color="{c3}" stop-opacity="0.1"/>
    </linearGradient>
    <clipPath id="c"><rect width="880" height="130" rx="20"/></clipPath>
  </defs>
  <style>
    .glowBar{{animation:shimmer 3.8s ease-in-out infinite}}
{chr(10).join(delay_rules)}
    @keyframes shimmer{{0%,100%{{opacity:0.25}}50%{{opacity:0.95}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <g clip-path="url(#c)">
    <rect width="880" height="130" fill="url(#bg)"/>
{render_stars(stars, t['star'])}
    <line x1="12" y1="65" x2="868" y2="65" stroke="url(#orbit)" stroke-width="1.2" stroke-dasharray="3 6"/>
{chr(10).join(chips)}
  </g>
  <rect x="0.75" y="0.75" width="878.5" height="128.5" rx="19.25" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""
    write_svg(f"tech-stack-{mode}.svg", svg)


def render_footer(mode: str) -> None:
    t = THEMES[mode]
    c1, c2, c3 = t["footer_stops"]
    d = (
        "M0 58H250q8 -12 16 0h18l6 8l10 -52l10 66l6 -22h20q14 -18 28 0"
        "H640q8 -12 16 0h18l6 8l10 -52l10 66l6 -22h20q14 -18 28 0H1000"
    )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 116" width="1000" height="116" role="img" aria-label="Animated heartbeat pulse line: thanks for stopping by @Dastgir-Siddiq">
  <title>Thanks for stopping by</title>
  <defs>
    <linearGradient id="fg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1000" y2="0">
      <stop offset="0" stop-color="{c1}"/>
      <stop offset="0.5" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <filter id="fblur" x="-10%" y="-60%" width="120%" height="220%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>
  </defs>
  <style>
    .ft{{font-family:{FONT_MONO};font-size:13px;letter-spacing:2.6px;fill:{t['footer_text']};text-anchor:middle}}
    .run{{animation:run 4.2s ease-in-out infinite}}
    @keyframes run{{0%,100%{{stroke-dashoffset:175}}50%{{stroke-dashoffset:-825}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <path d="{d}" pathLength="1000" fill="none" stroke="url(#fg)" stroke-opacity="0.26" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="run" d="{d}" pathLength="1000" fill="none" stroke="url(#fg)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="175 825" stroke-dashoffset="175" filter="url(#fblur)" opacity="0.6"/>
  <path class="run" d="{d}" pathLength="1000" fill="none" stroke="url(#fg)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="175 825" stroke-dashoffset="175"/>
  <text class="ft" x="500" y="102">thanks for stopping by ✦ @Dastgir-Siddiq</text>
</svg>
"""
    write_svg(f"footer-{mode}.svg", svg)


def main() -> int:
    for mode in ("dark", "light"):
        render_section_header("projects", "Projects", "sec_projects_stops", mode)
        render_section_header("recoveries", "Custom Recoveries", "sec_recoveries_stops", mode)
        render_section_header("stack", "Tech Stack", "sec_stack_stops", mode)

        # Row 1: Media ecosystem pair (MediaOrganizer feeds DS Player)
        render_app_card(
            slug="mediaorganizer",
            title="Media Organizer",
            subtitle="Kotlin · Jetpack Compose · Material 3",
            desc_lines=[
                "Sorts movies, TV series & subtitles with IMDb ratings,",
                "poster/metadata embedding, 7 languages & undo.",
            ],
            pills=["Kotlin", "Compose", "Room", "IMDb"],
            badge="v1.2.0",
            accent_dark="#A855F7",
            accent_light="#7C3AED",
            text_dark="#C084FC",
            text_light="#6D28D9",
            icon_paths=(
                '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2Z"/>'
                '<polygon points="10 11 15 14 10 17 10 11"/>'
            ),
            delay="0s",
            mode=mode,
        )

        render_app_card(
            slug="dsplayer",
            title="DS Player",
            subtitle="Smali · Java · Android Media Player",
            desc_lines=[
                "Built-in audio/video codecs & online subtitles. Displays",
                "rich metadata & posters from Media Organizer.",
            ],
            pills=["Smali", "Java", "Codecs", "Subtitles"],
            badge="v1.0.0",
            accent_dark="#10B981",
            accent_light="#059669",
            text_dark="#34D399",
            text_light="#047857",
            icon_paths=(
                '<circle cx="12" cy="12" r="9.5"/>'
                '<polygon points="10 8.5 16 12 10 15.5 10 8.5"/>'
            ),
            delay="-1.2s",
            mode=mode,
        )

        # Row 2: Wide Personal Cloud showcase
        render_personalcloud_wide(mode)

        # Row 3: 3 OrangeFox Custom Recovery builds
        render_recovery_card(
            slug="onepluspad2",
            device="OnePlus Pad 2",
            codename="caihong · OPD2403",
            badge="R12.0",
            desc_lines=["Unofficial · Magisk 31.1 bundled"],
            pills=["OrangeFox", "Fastboot", "Magisk"],
            accent_dark="#F97316",
            accent_light="#C2410C",
            text_dark="#FB923C",
            text_light="#9A3412",
            delay="0s",
            mode=mode,
        )
        render_recovery_card(
            slug="realme12proplus",
            device="Realme 12 Pro+ 5G",
            codename="ferrarri · AOSP-eng",
            badge="R12.1",
            desc_lines=["Verified · Checksums & scripts"],
            pills=["OrangeFox", "Fastboot", "Verified"],
            accent_dark="#F59E0B",
            accent_light="#B45309",
            text_dark="#FBBF24",
            text_light="#92400E",
            delay="-1.3s",
            mode=mode,
        )
        render_recovery_card(
            slug="galaxytaba7",
            device="Galaxy Tab A7 Wi-Fi",
            codename="gta4lwifi · SM-T500",
            badge="R12.0_3",
            desc_lines=["Unofficial · Recovery + vbmeta"],
            pills=["OrangeFox", "Odin", "vbmeta"],
            accent_dark="#FB7185",
            accent_light="#BE123C",
            text_dark="#FDA4AF",
            text_light="#9F1239",
            delay="-2.6s",
            mode=mode,
        )

        render_tech_stack(mode)
        render_footer(mode)

    print("Generated all non-header SVG assets successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
