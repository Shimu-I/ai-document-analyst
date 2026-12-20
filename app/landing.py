"""HTML for the landing sections of the Home page: hero, feature strip, about, features, steps with numbers, footer.

Written as flat strings without blank lines or indentation, so Streamlit's Markdown renderer keeps them as HTML.
The background art (app/assets/*.webp) is embedded as data URIs, so the page needs no extra files or network access.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

import brand

ASSETS = Path(__file__).with_name("assets")


@lru_cache(maxsize=None)
def _uri(name: str) -> str:
    return "data:image/webp;base64," + base64.b64encode((ASSETS / name).read_bytes()).decode()


_CSS = """
<style>
.lp { --pad: min(94vw, 130rem); }
.lp a { text-decoration: none !important; }
[data-testid="stMainBlockContainer"], .block-container { padding-bottom: 0 !important; }
.lp h1, .lp h2, .lp h3 { font-family: var(--serif); color: var(--concrete); }
.lp-bleed { width: 100vw; margin-left: calc(50% - 50vw); position: relative; }
.lp-inner { width: var(--pad); margin: 0 auto; }
/* hero: art starts at the very top of the page, behind the top bar */
.lp-top { margin-top: -6.4rem; padding-top: 7.6rem; z-index: 0; background: url(@HERO_WIDE@) top center / 100% auto no-repeat; }
.lp-hero { display: grid; grid-template-columns: 1.05fr 1fr; gap: 3rem; align-items: center; padding: 2.2rem 0 1.6rem; }
.lp-badge { display: inline-flex; align-items: center; gap: .45rem; font-size: .92rem; font-weight: 600; color: var(--concrete); background: rgba(157,184,139,.34);
            padding: .3rem .9rem; border-radius: 999px; margin-bottom: 1.3rem; }
.lp-badge svg { width: .95rem; height: .95rem; }
.lp-hero h1 { font-size: clamp(2.6rem, 1.2vw + 2rem, 4rem) !important; line-height: 1.07 !important; letter-spacing: -.02em; margin: 0 0 1.2rem !important; padding: 0 !important; font-weight: 700 !important; }
.lp-hero h1 .ul { background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 8' preserveAspectRatio='none'><path d='M1 5 C 20 1, 40 8, 60 4 S 90 3, 99 5' fill='none' stroke='%239DB88B' stroke-width='3' stroke-linecap='round'/></svg>") left bottom / 100% .35em no-repeat; padding-bottom: .22em; }
.lp-hero p.lead { font-size: 1.22rem; line-height: 1.65; color: var(--ink); margin: 0 0 1.7rem; max-width: 36rem; }
.lp-cta { display: flex; flex-wrap: wrap; gap: .9rem; margin-bottom: 1.3rem; }
.btn { display: inline-flex; align-items: center; gap: .55rem; padding: .9rem 1.7rem; border-radius: 14px; font-weight: 650; font-size: 1.05rem; letter-spacing: .005em;
        transition: translate .2s ease, box-shadow .25s ease, background .25s ease, border-color .25s ease; position: relative; overflow: hidden; }
.btn svg { width: 1.1rem; height: 1.1rem; transition: translate .2s ease; }
.btn:hover { translate: 0 -2px; } .btn:hover svg { translate: 4px 0; } .btn:active { translate: 0 0; }
.btn:focus-visible { outline: 3px solid rgba(157,184,139,.65); outline-offset: 3px; }
.btn.primary { background: linear-gradient(180deg, #2E694B 0%, #1F4A35 100%); color: #FCF4DB !important;
               box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 1px 2px rgba(15,40,28,.3), 0 10px 22px rgba(31,74,53,.30); }
.btn.primary::after { content: ""; position: absolute; inset: 0; background: linear-gradient(110deg, transparent 30%, rgba(255,255,255,.22) 50%, transparent 70%); translate: -120% 0; transition: translate .6s ease; }
.btn.primary:hover { box-shadow: inset 0 1px 0 rgba(255,255,255,.26), 0 2px 4px rgba(15,40,28,.3), 0 16px 30px rgba(31,74,53,.36); } .btn.primary:hover::after { translate: 120% 0; }
.btn.ghost { border: 1.5px solid rgba(31,74,53,.35); color: var(--concrete) !important; background: linear-gradient(180deg, rgba(255,253,244,.9), rgba(250,244,225,.75));
             backdrop-filter: blur(6px); box-shadow: inset 0 1px 0 #fff, 0 4px 12px var(--shadow); }
.btn.ghost:hover { border-color: var(--solid); background: #FFFDF4; box-shadow: inset 0 1px 0 #fff, 0 12px 24px var(--shadow); }
.lp-note { display: flex; align-items: center; gap: .5rem; font-size: .95rem; color: var(--muted); }
.lp-note svg { width: 1.05rem; height: 1.05rem; color: var(--steel); }
/* right side of the hero: floating file icons above a window */
@keyframes rise { from { opacity: 0; transform: translateY(54px) scale(.95); } to { opacity: 1; transform: none; } }
@keyframes drop { 0% { opacity: 0; transform: translateY(-46px) scale(.5); } 62% { opacity: 1; transform: translateY(9px) scale(1.06); } 100% { opacity: 1; transform: none; } }
@keyframes bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }
@keyframes fadeup { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
@keyframes sweep { 0% { translate: -130% 0; } 55%, 100% { translate: 230% 0; } }
@keyframes line { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: none; } }
@keyframes pop { 0% { opacity: 0; transform: scale(.6); } 70% { transform: scale(1.08); } 100% { opacity: 1; transform: none; } }
@keyframes twinkle { 0%, 100% { opacity: .25; transform: scale(.7) rotate(0); } 50% { opacity: 1; transform: scale(1.15) rotate(25deg); } }
@keyframes glowmove { 0%, 100% { translate: 0 0; } 50% { translate: 2% 4%; } }
.lp-hero > div:first-child > * { animation: fadeup .75s cubic-bezier(.2,.8,.2,1) both; animation-delay: calc(var(--k, 0) * .09s + .05s); }
.lp-show { position: relative; padding-top: 4.4rem; --mx: 0; --my: 0; }
.lp-show .glow { position: absolute; inset: 8% -6% -8% 2%; border-radius: 50%; background: radial-gradient(closest-side, rgba(157,184,139,.55), transparent 75%); filter: blur(18px); animation: glowmove 9s ease-in-out infinite; z-index: 0; }
.lp-show .star { position: absolute; width: 1.1rem; height: 1.1rem; color: var(--concrete); animation: twinkle 3.6s ease-in-out infinite; z-index: 1; }
.lp-show .star.a { top: 14%; left: -3%; } .lp-show .star.b { bottom: 10%; right: -2%; animation-delay: 1.4s; } .lp-show .star.c { top: 3%; left: 42%; animation-delay: .7s; width: .8rem; height: .8rem; }
.ficons { position: absolute; top: 0; left: 6%; right: 4%; display: flex; justify-content: space-between; z-index: 3; }
.ficon { --d: 10; width: 4.9rem; height: 4.9rem; border-radius: 20px; background: linear-gradient(160deg, #FFFFFA, #F7F0DA); border: 1px solid rgba(31,74,53,.14);
         box-shadow: inset 0 1px 0 #fff, 0 14px 28px var(--shadow); display: flex; align-items: center; justify-content: center; cursor: pointer;
         translate: calc(var(--mx) * var(--d) * -1px) calc(var(--my) * var(--d) * -1px); transition: translate .25s ease-out, scale .25s ease, box-shadow .25s ease;
         animation: drop .85s cubic-bezier(.3,1.2,.5,1) both; animation-delay: calc(.55s + var(--i) * .13s); }
.ficon .fi { display: flex; animation: bob calc(3.4s + var(--i) * .55s) ease-in-out infinite; animation-delay: calc(1.6s + var(--i) * .2s); }
.ficon:hover { scale: 1.14; box-shadow: inset 0 1px 0 #fff, 0 22px 38px rgba(31,74,53,.28); }
.ficon svg { width: 2.8rem; height: 2.8rem; }
.ficon:nth-child(1) { rotate: -9deg; --i: 0; --d: 14; margin-top: .8rem; } .ficon:nth-child(2) { rotate: -3deg; --i: 1; --d: 8; margin-top: -.5rem; }
.ficon:nth-child(3) { rotate: 5deg; --i: 2; --d: 12; margin-top: .1rem; } .ficon:nth-child(4) { rotate: 11deg; --i: 3; --d: 16; margin-top: 1rem; }
.winwrap { position: relative; z-index: 2; animation: rise 1s cubic-bezier(.2,.8,.2,1) .3s both; }
.win { position: relative; border: 1px solid rgba(31,74,53,.16); border-radius: 20px; background: linear-gradient(180deg, rgba(255,253,244,.98), rgba(251,245,226,.96)); overflow: hidden;
       box-shadow: inset 0 1px 0 #fff, 0 2px 4px rgba(31,74,53,.06), 0 30px 60px rgba(31,74,53,.22);
       transform: perspective(1500px) rotateX(calc(5deg + var(--my) * -3deg)) rotateY(calc(-10deg + var(--mx) * 5deg)) rotateZ(-1.8deg);
       transform-origin: 60% 50%; transition: transform .3s ease-out, box-shadow .4s ease; }
.lp-show:hover .win { box-shadow: inset 0 1px 0 #fff, 0 2px 4px rgba(31,74,53,.06), 0 42px 80px rgba(31,74,53,.28); }
.win .done { position: absolute; left: 1rem; bottom: .9rem; z-index: 2; display: inline-flex; align-items: center; gap: .4rem; font-size: .82rem; font-weight: 650; color: #1F4A35;
             background: rgba(255,253,244,.95); border: 1px solid rgba(31,74,53,.18); padding: .3rem .75rem; border-radius: 999px; box-shadow: 0 8px 18px var(--shadow);
             animation: pop .6s cubic-bezier(.3,1.4,.5,1) 2.3s both; }
.win .done svg { width: .9rem; height: .9rem; color: #2E8B57; }
.win .bar { display: flex; align-items: center; gap: .45rem; padding: .75rem 1rem; border-bottom: 1px solid var(--line); }
.win .bar i { width: .7rem; height: .7rem; border-radius: 50%; }
.win .bar i:nth-child(1) { background: #EC6A5E; } .win .bar i:nth-child(2) { background: #F4BF4F; } .win .bar i:nth-child(3) { background: #61C554; }
.win .bar span { margin-left: .7rem; font-size: .9rem; color: var(--ink); }
.win .panes { display: grid; grid-template-columns: 1fr 1fr; }
.win .pane { padding: 1.1rem 1.2rem 1.3rem; min-height: 15.5rem; }
.win .pane + .pane { border-left: 1px solid var(--line); background: rgba(252,244,219,.5); }
.win .cap { font-size: .75rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin-bottom: .8rem; }
.slide::after { content: ""; position: absolute; top: 0; bottom: 0; width: 38%; background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); animation: sweep 4.5s ease-in-out 1.2s infinite; z-index: 2; }
.slide { position: relative; height: 9.5rem; border-radius: 10px; overflow: hidden; padding: 1rem 1.1rem; background: linear-gradient(135deg, #1F4A35, #3F7A55 70%, #6F9468); box-shadow: 0 6px 14px var(--shadow); }
.stApp .slide .t { font-family: var(--serif); font-weight: 700; font-size: 1.3rem; line-height: 1.2; color: #FCF4DB !important; position: relative; z-index: 1; }
.slide .b { display: block; width: 2.6rem; height: 3px; background: #CFE0B8; margin-top: .6rem; position: relative; z-index: 1; }
.slide svg { position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 55%; }
.win .mdtxt { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: .86rem; line-height: 1.8; color: var(--ink); }
.win .mdtxt span { display: block; animation: line .5s ease both; animation-delay: calc(1.5s + var(--l) * .18s); }
.win .tags { display: flex; flex-wrap: wrap; gap: .4rem; margin-top: .9rem; }
.win .tags span { font-size: .76rem; padding: .2rem .7rem; border-radius: 999px; background: rgba(157,184,139,.3); color: var(--concrete); animation: pop .5s ease both; animation-delay: calc(2.5s + var(--l) * .12s); }
/* feature strip under the hero */
.lp-strip { display: grid; grid-template-columns: repeat(4, 1fr); padding: 1.3rem 0 3.4rem; }
.lp-strip div { display: flex; align-items: center; gap: .9rem; justify-content: center; padding: .2rem 1rem; }
.lp-strip div + div { border-left: 1px solid var(--line); }
.lp-strip svg { width: 2rem; height: 2rem; flex: none; color: var(--concrete); }
.lp-strip b { display: block; font-size: 1.06rem; color: var(--concrete); }
.lp-strip small { font-size: .92rem; color: var(--muted); }
.lp-sec { padding: 2.6rem 0 0; }
.lp-sec .kick { font-size: .85rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--steel); }
.lp-sec h2 { font-size: clamp(2rem, .6vw + 1.7rem, 2.6rem) !important; margin: .3rem 0 .7rem !important; padding: 0 !important; }
.lp-sec .sub { font-size: 1.1rem; color: var(--ink); max-width: 40rem; margin-bottom: 1.5rem; line-height: 1.65; }
.rule { width: 2.6rem; height: 3px; background: var(--concrete); border-radius: 3px; margin-top: 1.2rem; }
/* about */
.about { display: grid; grid-template-columns: 1fr 1fr; gap: 3rem; align-items: center; }
.about .art { position: relative; min-height: 15rem; display: flex; align-items: center; justify-content: center; gap: 1.6rem;
              background: radial-gradient(60% 70% at 50% 50%, rgba(157,184,139,.45), transparent 72%); }
.about .art svg { width: 8rem; height: 10rem; filter: drop-shadow(0 10px 16px rgba(31,74,53,.18)); }
.about .art .go { width: 3.2rem; height: 3.2rem; border-radius: 50%; background: var(--solid); color: var(--on-solid); display: flex; align-items: center; justify-content: center; }
.about .art .go svg { width: 1.4rem; height: 1.4rem; filter: none; }
/* feature cards */
.fgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }
.fitem { transition: translate .25s ease, box-shadow .25s ease, border-color .25s ease; background: rgba(255,251,238,.78); border: 1px solid var(--line); border-radius: 16px; padding: 1.2rem 1.3rem 1.3rem; box-shadow: 0 4px 14px rgba(31,74,53,.06); }
.fitem:hover { translate: 0 -5px; box-shadow: 0 16px 32px var(--shadow); border-color: rgba(31,74,53,.32); }
.fitem:hover .ic { rotate: -7deg; scale: 1.1; }
.fitem .ic { transition: rotate .25s ease, scale .25s ease; width: 2.5rem; height: 2.5rem; border-radius: 11px; display: flex; align-items: center; justify-content: center; font-weight: 700;
             color: #7A3F1B; background: var(--peach); margin-bottom: .9rem; }
.fitem h3 { font-size: 1.2rem !important; margin: 0 0 .35rem !important; padding: 0 !important; }
.fitem p { margin: 0; font-size: 1rem; color: var(--ink); line-height: 1.55; }
/* steps and numbers */
.lp-two { display: grid; grid-template-columns: 1.45fr 1fr; gap: 2.4rem; align-items: center; }
.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.6rem; counter-reset: s; margin-top: 1.2rem; }
.step { position: relative; padding-top: 3.4rem; }
.step::before { counter-increment: s; content: counter(s); position: absolute; top: 0; left: 0; width: 2.5rem; height: 2.5rem; border-radius: 50%;
                background: var(--solid); color: var(--on-solid); display: flex; align-items: center; justify-content: center; font-weight: 700; box-shadow: 0 4px 10px var(--shadow); }
.step::after { content: ""; position: absolute; top: 1.25rem; left: 3.2rem; right: -.8rem; border-top: 2px dashed rgba(31,74,53,.3); }
.step:last-child::after { display: none; }
.step h3 { font-size: 1.15rem !important; margin: 0 0 .3rem !important; padding: 0 !important; }
.step p { margin: 0; font-size: .98rem; line-height: 1.5; }
.band { position: relative; background: var(--band); border-radius: 20px; padding: 1.8rem 1.6rem; display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; box-shadow: 0 14px 30px var(--shadow); }
.band > div + div { border-left: 1px solid rgba(252,244,219,.22); padding-left: 1rem; }
.band .n { font-family: var(--serif); font-size: 2.3rem; font-weight: 700; color: #F6D9BD; line-height: 1.1; }
.band .l { font-size: .9rem; color: #E7E3C8; margin-top: .4rem; line-height: 1.4; }
.band .sp { position: absolute; right: 1rem; top: -1rem; width: 2rem; height: 2rem; color: var(--concrete); }
.band-note { font-size: .88rem; color: var(--muted); margin-top: .8rem; }
@supports (animation-timeline: view()) {
  .lp-strip > div, .about > *, .fitem, .step, .band, .endcta { animation: fadeup linear both; animation-timeline: view(); animation-range: entry 0% entry 55%; }
}
.band > div { transition: translate .25s ease; } .band > div:hover { translate: 0 -3px; }
/* call to action card (right of the manual) */
.endcta { text-align: center; padding: 2.6rem 1.2rem; border-radius: 20px; background: linear-gradient(160deg, #FADFC5, #F6D3B3); border: 1px solid rgba(122,63,27,.12); box-shadow: 0 8px 22px var(--shadow); }
.endcta h2 { font-size: 1.9rem !important; margin: 0 0 .5rem !important; padding: 0 !important; color: #1F4A35 !important; }
.stApp .endcta p { font-size: 1.05rem; margin: 0 0 1.4rem; color: #3A2A1E !important; }
.endcta .btn.primary { background: #1F4A35; color: #FCF4DB !important; } .endcta .btn.primary:hover { background: #2B6347; }
.stApp .endcta h2 { color: #1F4A35 !important; }
.endcta svg.sp { width: 2.2rem; height: 2.2rem; color: #1F4A35; margin-bottom: .4rem; }
/* footer: dark wave from the supplied art */
.lp-foot { margin-top: 1rem; min-height: max(12rem, 21vw); background: url(@FOOTER@) bottom center / 100% 100% no-repeat; display: flex; align-items: flex-end; z-index: 0; }
.lp-foot .lp-inner { padding-bottom: 1.5rem; }
.foot-meta { margin-top: 2.4rem; color: var(--muted); font-size: .94rem; text-align: center; }
.foot-meta a { color: var(--concrete) !important; font-weight: 600; text-decoration: underline !important; }
.lp-foot .row { display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; flex-wrap: wrap; color: #FCF4DB; }
.lp-foot .logo { font-family: var(--serif); font-size: 1.45rem; font-weight: 700; display: flex; align-items: center; gap: .6rem; color: #FCF4DB; }
.lp-foot .logo svg { width: 2.1rem; height: 2.1rem; }
.lp-foot nav { display: flex; gap: 1.8rem; flex-wrap: wrap; }
.lp-foot nav a { color: #FCF4DB !important; font-size: 1rem; }
.lp-foot nav a:hover { text-decoration: underline !important; }
.lp-foot .tag { font-size: .95rem; display: flex; align-items: center; gap: .5rem; } .lp-foot .tag svg { width: 1rem; height: 1rem; }
@media (prefers-reduced-motion: reduce) { .lp *, .lp *::before, .lp *::after { animation: none !important; transition: none !important; } .lp-show .star { opacity: .7; } }
@media (max-width: 1000px) {
  .lp-top { background-image: url(@HERO_TALL@); }
  .lp-hero, .about, .lp-two { grid-template-columns: 1fr; gap: 2rem; }
  .lp-strip { grid-template-columns: 1fr 1fr; row-gap: 1.2rem; } .lp-strip div:nth-child(3) { border-left: 0; }
  .fgrid { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 560px) {
  .lp-top { background-image: url(@HERO_PHONE@); background-size: 100% auto; }
  .lp-hero h1 { font-size: 2.3rem !important; } .lp-hero p.lead { font-size: 1.08rem; }
  .ficon { width: 3.6rem; height: 3.6rem; border-radius: 14px; } .ficon svg { width: 2.1rem; height: 2.1rem; }
  .win { transform: none; } .win .panes { grid-template-columns: 1fr; } .win .pane + .pane { border-left: 0; border-top: 1px solid var(--line); }
  .lp-strip { grid-template-columns: 1fr; } .lp-strip div + div { border-left: 0; } .lp-strip div { justify-content: flex-start; }
  .fgrid { grid-template-columns: 1fr; }
  .steps { grid-template-columns: 1fr; } .step::after { display: none; }
  .band { grid-template-columns: 1fr; } .band > div + div { border-left: 0; padding-left: 0; border-top: 1px solid rgba(252,244,219,.22); padding-top: 1rem; }
  .lp-foot .row { flex-direction: column; align-items: flex-start; }
}
</style>
"""


def css() -> str:
    return (_CSS.replace("@HERO_WIDE@", _uri("hero_wide.webp")).replace("@HERO_TALL@", _uri("hero_tall.webp"))
            .replace("@HERO_PHONE@", _uri("hero_phone.webp")).replace("@FOOTER@", _uri("footer.webp")))


def _svg(inner: str, view: str = "0 0 24 24", extra: str = "") -> str:
    return (f'<svg viewBox="{view}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" {extra}>{inner}</svg>')


BOLT = _svg('<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>')
SHIELD = _svg('<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6z"/><path d="m9 12 2 2 4-4"/>')
CHIP = _svg('<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>')
LOCK = _svg('<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>')
ARROW = _svg('<path d="M5 12h14M13 6l6 6-6 6"/>')
BOOK = _svg('<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M9 7h6"/>')
SPARK = ('<svg class="sp" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
         '<path d="M12 0c1 7 5 11 12 12-7 1-11 5-12 12-1-7-5-11-12-12 7-1 11-5 12-12z"/></svg>')

_FILES = [
    '<svg viewBox="0 0 64 64"><path d="M16 6h22l12 12v36a4 4 0 0 1-4 4H16a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z" fill="#E5493A"/>'
    '<path d="M38 6l12 12h-8a4 4 0 0 1-4-4z" fill="#F4A79D"/>'
    '<text x="31" y="46" font-size="13" font-weight="800" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif">PDF</text></svg>',
    '<svg viewBox="0 0 64 64"><rect x="6" y="10" width="52" height="44" rx="9" fill="#2B6CD9"/>'
    '<text x="32" y="43" font-size="28" font-weight="800" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif">W</text></svg>',
    '<svg viewBox="0 0 64 64"><rect x="6" y="10" width="52" height="44" rx="9" fill="#1E8E4E"/>'
    '<text x="32" y="43" font-size="28" font-weight="800" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif">X</text></svg>',
    '<svg viewBox="0 0 64 64"><rect x="8" y="10" width="48" height="44" rx="8" fill="#D8D3C3"/><circle cx="22" cy="24" r="5" fill="#F7F2E3"/>'
    '<path d="M8 46l16-14 12 10 8-6 12 10v2a6 6 0 0 1-6 6H14a6 6 0 0 1-6-6z" fill="#9AA58F"/></svg>',
]

CHECK = _svg('<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>')
_S = '<svg class="star %s" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0c1 7 5 11 12 12-7 1-11 5-12 12-1-7-5-11-12-12 7-1 11-5 12-12z"/></svg>'
STAR_A, STAR_B, STAR_C = _S % "a", _S % "b", _S % "c"

FX_JS = """<script>
(function () {
  try {
    var w = window.parent, d = w.document;
    if (w.__lpFx) { d.removeEventListener("mousemove", w.__lpFx.move); if (w.__lpFx.io) w.__lpFx.io.disconnect(); }
    var state = { seen: false };
    state.move = function (e) {
      var s = d.querySelector(".lp-show"); if (!s) return;
      s.style.setProperty("--mx", ((e.clientX / w.innerWidth - 0.5) * 2).toFixed(3));
      s.style.setProperty("--my", ((e.clientY / w.innerHeight - 0.5) * 2).toFixed(3));
    };
    d.addEventListener("mousemove", state.move);
    var top = d.querySelector(".lp-top");
    if (top && "IntersectionObserver" in w) {
      state.io = new w.IntersectionObserver(function (en) {
        en.forEach(function (x) {
          if (x.isIntersecting && state.seen) {
            top.querySelectorAll(".lp-hero > div:first-child > *, .ficon, .winwrap, .done, .mdtxt span, .tags span").forEach(function (el) {
              el.style.animation = "none"; void el.offsetWidth; el.style.animation = "";
            });
          }
          if (!x.isIntersecting) state.seen = true;
        });
      }, { threshold: 0.4 });
      state.io.observe(top);
    }
    w.__lpFx = state;
  } catch (err) { /* the page works without the extras */ }
})();
</script>"""

MOUNTAINS = ('<svg viewBox="0 0 200 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80V55l30-22 24 18 34-34 36 36 26-20 50 30v17z" fill="#173D2B" opacity=".75"/>'
             '<path d="M0 80V66l40-16 30 14 40-22 48 24 42-12v26z" fill="#102E20" opacity=".8"/></svg>')


def hero() -> str:
    icons = "".join(f'<div class="ficon"><div class="fi">{f}</div></div>' for f in _FILES)
    return (
        '<div class="lp"><div class="lp-bleed lp-top"><div class="lp-inner"><div class="lp-hero"><div>'
        f'<span class="lp-badge" style="--k:0">{BOLT}Free · runs on this computer</span>'
        '<h1 style="--k:1">Turn any document into <span class="ul">clean</span> Markdown for AI chats</h1>'
        '<p class="lead" style="--k:2">Drop in a PDF, slide deck, spreadsheet, scan or screenshot. Get back the text with its tables, '
        'equations and layout kept, in far fewer tokens than the original file.</p>'
        f'<div class="lp-cta" style="--k:3"><a class="btn primary" target="_self" href="/convert">Open the app{ARROW}</a>'
        f'<a class="btn ghost" target="_self" href="/how-to-use">{BOOK}Open the interactive guide</a></div>'
        f'<div class="lp-note" style="--k:4">{SHIELD}No account, no upload to other services, no API key.</div></div>'
        f'<div class="lp-show"><div class="glow"></div>{STAR_A}{STAR_B}{STAR_C}<div class="ficons">{icons}</div>'
        '<div class="winwrap"><div class="win"><div class="bar"><i></i><i></i><i></i><span>slides.pptx → slides.md</span></div>'
        '<div class="panes"><div class="pane"><div class="cap">Slide (a picture)</div>'
        f'<div class="slide"><div class="t">Development<br>Methodologies</div><span class="b"></span>{MOUNTAINS}</div></div>'
        '<div class="pane"><div class="cap">Markdown</div>'
        '<div class="mdtxt"><span style="--l:0">- Development Methodologies</span><span style="--l:1">- Agile Development</span><span style="--l:2">- Extreme Programming (XP)</span>'
        '<span style="--l:3">&nbsp;&nbsp;- How It Works for Me?</span><span style="--l:4">- Develop Your Own Methodology</span></div>'
        '<div class="tags"><span style="--l:0">Text from the picture</span><span style="--l:1">Bullets kept</span><span style="--l:2">Nesting kept</span></div></div>'
        f'</div><div class="done">{CHECK}Converted on this computer</div></div></div></div></div>'
        '<div class="lp-strip">'
        f'<div>{BOLT}<span><b>Fast</b><small>Most files convert in seconds</small></span></div>'
        f'<div>{SHIELD}<span><b>Formatting kept</b><small>Tables, equations &amp; layout</small></span></div>'
        f'<div>{CHIP}<span><b>Many formats</b><small>PDF, Word, Excel, more</small></span></div>'
        f'<div>{LOCK}<span><b>Private</b><small>All on this computer</small></span></div>'
        '</div></div></div></div>')


FEATURES = [
    ("T", "Tables stay tables", "Tables in PDFs, Word, PowerPoint and spreadsheets become Markdown tables."),
    ("∑", "Equations kept", "Word equations become LaTeX. PDF equations are saved as images with their text."),
    ("▦", "Diagrams and figures", "Charts and diagrams are saved as image files and linked, with their labels as text."),
    ("Aa", "Slides that are pictures", "Text inside pictures is read with OCR and keeps its bullets and indentation."),
    ("−", "Fewer tokens", "Compact mode trims padding, and long files can be split into parts of a chosen size."),
    ("✓", "Honest summary", "A document type and short summary built only from sentences already in the file."),
]
STEPS = [("Add files", "Drop one or more files on the Convert page."),
         ("Choose options", "Keep images, compact mode, optional split size. The defaults suit most files."),
         ("Download", "Take the .md file, or a .zip with images, and paste it into a chat.")]

_DOC = ('<svg viewBox="0 0 80 100" aria-hidden="true"><path d="M10 6h42l20 20v62a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6V12a6 6 0 0 1 6-6z" fill="#F7EFD2" stroke="#C9D4B3"/>'
        '<path d="M52 6l20 20H58a6 6 0 0 1-6-6z" fill="#E4E8C9"/>{body}</svg>')
_LINES = '<rect x="14" y="40" width="44" height="6" rx="3" fill="#CBD6B4"/><rect x="14" y="54" width="52" height="6" rx="3" fill="#D9E0C6"/><rect x="14" y="68" width="38" height="6" rx="3" fill="#D9E0C6"/>'
_MD = ('<rect x="12" y="44" width="56" height="34" rx="7" fill="none" stroke="#1F4A35" stroke-width="4"/>'
       '<path d="M20 70V52l7 8 7-8v18M52 52v14m-6-6 6 7 6-7" fill="none" stroke="#1F4A35" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')


def about() -> str:
    return ('<div class="lp"><div class="lp-sec"><div id="about" class="anchor"></div><div class="about"><div>'
            '<div class="kick">About</div><h2>Why this exists</h2><div class="sub" style="margin-bottom:0">AI chats count and limit tokens. Documents waste many of them on repeated page headers, '
            'layout noise and padded tables, and asking a chatbot to convert a file spends more tokens and sends the file to a third party. '
            'This tool converts once, on this computer, keeps the text, tables, equations and diagrams, and lists everything it could not carry over.</div>'
            '<div class="rule"></div></div>'
            f'<div class="art">{_DOC.format(body=_LINES)}<div class="go">{ARROW}</div>{_DOC.format(body=_MD)}</div>'
            '</div></div></div>')


def features() -> str:
    items = "".join(f'<div class="fitem"><div class="ic">{ic}</div><h3>{h}</h3><p>{p}</p></div>' for ic, h, p in FEATURES)
    return ('<div class="lp"><div class="lp-sec"><div id="features" class="anchor"></div><div class="kick">Features</div>'
            '<h2>What it does</h2><div class="sub">Built to keep what matters in a document and drop what only costs tokens.</div>'
            f'<div class="fgrid">{items}</div></div></div>')


def steps_and_numbers() -> str:
    items = "".join(f'<div class="step"><h3>{h}</h3><p>{p}</p></div>' for h, p in STEPS)
    cells = [("100%", "reading order on 3 sample PDFs (comparison tool: 52% to 93%)"),
             ("−49%", "estimated tokens for a 40-record JSON file against minified JSON"),
             ("99%", "word recall on a clean scanned sample page")]
    inner = "".join(f'<div><div class="n">{n}</div><div class="l">{l}</div></div>' for n, l in cells)
    return ('<div class="lp"><div class="lp-sec"><div id="how" class="anchor"></div><div class="lp-two"><div>'
            f'<div class="kick">How it works</div><h2>Three steps</h2><div class="steps">{items}</div></div>'
            f'<div><div class="band">{SPARK}{inner}</div>'
            '<div class="band-note">Measured on small generated sample files. Real documents vary; the Technical information section lists the method and limits.</div></div>'
            '</div></div></div>')


def manual_heading() -> str:
    return '<div class="lp"><div class="lp-sec"><div class="kick">Manual</div><h2>Using the app</h2></div></div>'


def end_cta() -> str:
    return ('<div class="lp"><div class="endcta">' + SPARK + '<h2>Ready to try it?</h2><p>Convert a file now. It takes a few seconds for most documents.</p>'
            '<a class="btn primary" target="_self" href="/convert">Open the app</a></div></div>')


def footer(extra: str = "") -> str:
    logo = brand.LOGO_SVG
    return (f'<div class="lp"><div class="foot-meta">{extra}</div><div class="lp-bleed lp-foot"><div class="lp-inner">'
            f'<div class="row"><div class="logo">{logo}Document Analyst</div>'
            '<nav><a target="_self" href="/">Home</a><a target="_self" href="/#features">Features</a><a target="_self" href="/#about">About</a>'
            '<a target="_self" href="/how-to-use">User guide</a><a target="_self" href="/docs">Docs</a></nav>'
            '<div class="tag">Turn documents into usable knowledge.' + SPARK.replace('class="sp"', '') + '</div></div>'
            '</div></div></div>')
