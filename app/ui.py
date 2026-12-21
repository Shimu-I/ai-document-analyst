"""Shared look and small helpers for every page of the web app."""
from __future__ import annotations

import base64
import functools
import re
from pathlib import Path

import streamlit as st

import brand

from src.bgcache import BackgroundValue

CSS = """
<style>
/* palette: Cream #FCF4DB · Sage #9DB88B · Moss #5F7F5A · Deep green #1F4A35 · Peach #F6D9BD */
:root { --concrete:#1F4A35; --steel:#5F7F5A; --rose:#9DB88B; --peach:#F6D9BD; --dawn:#F8CCAA;
        --ink:#213A2D; --muted:#5E6F62; --line:rgba(31,74,53,.17); --card:#FFFBEE; --bg:#FCF4DB; --drop:#F6EFD2;
        --solid:#1F4A35; --on-solid:#FCF4DB; --solid-hover:#2B6347; --band:#1F4A35; --shadow:rgba(31,74,53,.13);
        --serif: "Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif; }
/* no sidebar anywhere: navigation is the top bar */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display:none !important; }
.block-container, [data-testid="stMainBlockContainer"] { max-width: min(94vw, 130rem) !important; width: 100%; margin-left: auto !important; margin-right: auto !important; padding-top: 1.2rem !important; padding-bottom: 3rem; }
/* Streamlit's own header, toolbar and top line are not used (navigation is the top bar) */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }
html, body, [class*="st-"] { -webkit-font-smoothing: antialiased; }
/* type scale (rem; 1rem = 16px on a 1280px screen): body 16px, page title 36px, section heading 30px, sub-heading 20px, hero 44px */
/* 16px up to 1280px wide, growing to 20px on large screens so the page fills the screen */
html { font-size: clamp(16px, calc(16px + (100vw - 1280px) * .01), 20px); }
.stApp, .stApp p, .stApp li, .stApp label, [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { font-size: 1rem; }
h1, h2 { font-family: var(--serif); }
h1 { font-size: 2.25rem !important; font-weight: 700 !important; color: var(--concrete); letter-spacing: -0.015em; line-height: 1.15 !important; padding: .3rem 0 .4rem !important; }
h2 { font-size: 1.85rem !important; font-weight: 680 !important; color: var(--concrete); line-height: 1.2 !important; }
h3 { font-size: 1.25rem !important; font-weight: 650 !important; color: var(--concrete); }
p, li { line-height: 1.65; }
[data-testid="stCaptionContainer"] { color: var(--muted); font-size: .94rem !important; }
[data-testid="stMetricValue"] { font-size: 1.8rem !important; font-weight: 680; color: var(--concrete); }
[data-testid="stMetricLabel"] p { font-size: .94rem !important; color: var(--muted); }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 12px; border-color: var(--line); background: var(--card); }
/* buttons: soft raised surface, lift on hover, pressed state, clear keyboard focus */
.stButton > button, .stDownloadButton > button, .stLinkButton > a, [data-testid="stFileUploaderDropzone"] button {
    border-radius: 12px; padding: .55rem 1.25rem; font-weight: 600; letter-spacing: .005em; color: var(--concrete);
    border: 1px solid var(--line); background: linear-gradient(180deg, #FFFEF8, #F7F0DA);
    box-shadow: inset 0 1px 0 #fff, 0 2px 6px var(--shadow); transition: translate .18s ease, box-shadow .22s ease, border-color .22s ease, background .22s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover, [data-testid="stFileUploaderDropzone"] button:hover {
    translate: 0 -2px; border-color: var(--solid); color: var(--concrete); box-shadow: inset 0 1px 0 #fff, 0 10px 20px var(--shadow); }
.stButton > button:active, .stDownloadButton > button:active { translate: 0 0; box-shadow: inset 0 2px 4px rgba(31,74,53,.18); }
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible { outline: 3px solid rgba(157,184,139,.65); outline-offset: 2px; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"], .stDownloadButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(180deg, #2E694B, #1F4A35); border-color: #1F4A35; color: var(--on-solid);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 1px 2px rgba(15,40,28,.3), 0 8px 18px rgba(31,74,53,.26); }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover, .stDownloadButton > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(180deg, #357A56, #24573E); border-color: #24573E; color: var(--on-solid);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.26), 0 2px 4px rgba(15,40,28,.3), 0 14px 26px rgba(31,74,53,.34); }
.stButton > button[kind="primary"] p, .stDownloadButton > button[kind="primary"] p { color: var(--on-solid) !important; }
/* the call-to-action under Convert: big, glowing, pulsing, with a shimmer sweep and a nudging arrow */
.st-key-viewbar { margin: 1.4rem 0 1rem; text-align: center; }
.st-key-view_results { margin: 0; }
.st-key-view_results button {
    position: relative; overflow: hidden; min-height: 4rem; border-radius: 999px !important; padding: 1rem 2.4rem !important;
    background: linear-gradient(135deg, #3A8A5F 0%, #1F4A35 55%, #2E694B 100%) !important; border: 1px solid #1F4A35 !important;
    box-shadow: 0 0 0 0 rgba(95,160,110,.55), inset 0 1px 0 rgba(255,255,255,.28), 0 10px 24px rgba(31,74,53,.35) !important;
    animation: vr-ring 2.2s ease-out infinite, vr-hop 3.6s ease-in-out infinite; }
.st-key-view_results button p { color: #FFFBEE !important; font-size: 1.2rem !important; font-weight: 700 !important; letter-spacing: .01em;
    position: relative; z-index: 1; }
.st-key-view_results button p::after { content: "  →"; display: inline-block; margin-left: .3rem; animation: vr-nudge 1.1s ease-in-out infinite; }
.st-key-view_results button::before { content: ""; position: absolute; top: 0; bottom: 0; left: -60%; width: 40%; pointer-events: none;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.42), transparent); transform: skewX(-20deg); animation: vr-shine 2.8s ease-in-out infinite; }
.st-key-view_results button:hover { animation: vr-ring 2.2s ease-out infinite; translate: 0 -3px; scale: 1.015;
    background: linear-gradient(135deg, #45A06F 0%, #24573E 55%, #357A56 100%) !important; }
@keyframes vr-ring { 0% { box-shadow: 0 0 0 0 rgba(95,160,110,.6), inset 0 1px 0 rgba(255,255,255,.28), 0 10px 24px rgba(31,74,53,.35); }
    75%, 100% { box-shadow: 0 0 0 18px rgba(95,160,110,0), inset 0 1px 0 rgba(255,255,255,.28), 0 10px 24px rgba(31,74,53,.35); } }
@keyframes vr-hop { 0%, 82%, 100% { translate: 0 0; } 88% { translate: 0 -7px; } 94% { translate: 0 0; } 97% { translate: 0 -3px; } }
@keyframes vr-nudge { 0%, 100% { transform: translateX(0); } 50% { transform: translateX(7px); } }
@keyframes vr-shine { 0% { left: -60%; } 55%, 100% { left: 130%; } }
@media (prefers-reduced-motion: reduce) { .st-key-view_results button, .st-key-view_results button::before, .st-key-view_results button p::after { animation: none !important; } }
/* Result page: file card, round-icon number tiles, panels with a dark title bar */
.filecard { display: flex; align-items: center; gap: 1rem; background: var(--card); border: 1px solid var(--line); border-radius: 18px;
    padding: 1rem 1.2rem; box-shadow: 0 6px 18px var(--shadow); margin: .2rem 0 .8rem; }
.fileicon { width: 62px; height: 62px; border-radius: 16px; background: linear-gradient(145deg, #C9DDBA, #A9C79A); color: #1F4A35;
    display: flex; align-items: center; justify-content: center; flex: none; }
.filename { font-family: var(--serif); font-size: 1.55rem; font-weight: 700; color: var(--concrete); line-height: 1.2; }
.filesub { color: var(--muted); font-size: .95rem; margin-top: .15rem; }
.stattiles { display: grid; grid-template-columns: repeat(5, 1fr); background: var(--card); border: 1px solid var(--line);
    border-radius: 18px; box-shadow: 0 6px 18px var(--shadow); margin-bottom: 1rem; }
.stattile { display: flex; align-items: center; gap: .75rem; padding: 1rem 1.1rem; border-left: 1px solid var(--line); min-width: 0; }
.stattile:first-child { border-left: 0; }
.stattile .ico { width: 46px; height: 46px; border-radius: 50%; background: #D7E6C9; color: #1F4A35; display: flex;
    align-items: center; justify-content: center; flex: none; }
.stattile .lab { color: var(--muted); font-size: .88rem; }
.stattile .val { font-size: 1.5rem; font-weight: 700; color: var(--concrete); line-height: 1.15; }
.stattile small { color: var(--muted); font-size: .72rem; }
@media (max-width: 900px) { .stattiles { grid-template-columns: repeat(2, 1fr); } .stattile { border-top: 1px solid var(--line); } }
.panelbar { display: flex; align-items: center; gap: .6rem; background: linear-gradient(180deg, #2A5F44, #1F4A35); color: #FFFBEE;
    padding: .8rem 1.2rem; font-family: var(--serif); font-size: 1.15rem; font-weight: 700; }
[class*="st-key-sumpanel_"], [class*="st-key-dlpanel_"] { background: var(--card); border: 1px solid var(--line); border-radius: 18px;
    box-shadow: 0 6px 18px var(--shadow); overflow: hidden; padding: 0 0 1rem !important; gap: .6rem !important; }
[class*="st-key-sumpanel_"] > div, [class*="st-key-dlpanel_"] > div { padding: 0 1.2rem; }
[class*="st-key-sumpanel_"] > div:first-child, [class*="st-key-dlpanel_"] > div:first-child { padding: 0; }
[class*="st-key-sumpanel_"] > div:nth-child(2), [class*="st-key-dlpanel_"] > div:nth-child(2) { margin-top: 1rem; }
.pagehead.ok { display: flex; align-items: center; gap: .9rem; }
.pagehead .tick { width: 54px; height: 54px; border-radius: 50%; background: #1F4A35; color: #FFFBEE; display: flex; align-items: center;
    justify-content: center; flex: none; box-shadow: 0 6px 14px rgba(31,74,53,.3); }
/* section chooser: dark label tab on top of a soft panel */
.st-key-viewnav { background: linear-gradient(180deg, rgba(255,251,238,.9), rgba(246,240,214,.7)); border: 1px solid var(--line);
    border-radius: 0 18px 18px 18px; padding: 0 1.1rem 1rem !important; margin-top: 1.4rem; position: relative; box-shadow: 0 6px 18px var(--shadow); }
.st-key-viewnav .sect { display: inline-block; background: var(--solid); color: var(--on-solid) !important; border: 0; border-radius: 14px 14px 0 0;
    padding: .55rem 1.1rem; margin: -2.2rem 0 .8rem -1.1rem; font-size: .82rem; letter-spacing: .09em; }
/* file tabs of the Result page: a visible rail, each tab a name button with its own cross, the open tab raised */
.tabrail-label { font-size: .78rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; color: var(--muted); margin: .4rem 0 .3rem; }
.tabrail-label span { text-transform: none; letter-spacing: 0; font-weight: 500; margin-left: .5rem; }
.st-key-filetabs { background: linear-gradient(180deg, rgba(31,74,53,.10), rgba(31,74,53,.04)); border: 1px solid var(--line); border-bottom: 3px solid var(--solid);
    border-radius: 16px 16px 0 0; padding: .55rem .7rem 0 !important; margin-bottom: .8rem; }
[class*="st-key-tabpair_"] [data-testid="stHorizontalBlock"] { gap: 0 !important; flex-wrap: nowrap !important; }
[class*="st-key-tabpair_"] button { border-radius: 0 !important; box-shadow: none !important; translate: 0 0 !important; animation: none !important; min-height: 2.3rem; padding-top: .3rem !important; padding-bottom: .3rem !important; }
[class*="st-key-tabpair_"] button p { font-size: .95rem !important; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
[class*="st-key-tabpair_"] [data-testid="stColumn"]:first-child button { border-radius: 12px 0 0 0 !important; justify-content: flex-start; }
[class*="st-key-tabpair_"] [data-testid="stColumn"]:last-child button { border-radius: 0 12px 0 0 !important; border-left: 0 !important; padding: .55rem .3rem !important; }
[class*="st-key-tabpair_off_"] button { background: rgba(255,251,238,.75) !important; border: 1px solid var(--line) !important; color: var(--muted) !important; }
[class*="st-key-tabpair_off_"] button p { color: var(--muted) !important; }
[class*="st-key-tabpair_on_"] button { background: var(--solid) !important; border: 1px solid var(--solid) !important; }
[class*="st-key-tabpair_on_"] button p { color: var(--on-solid) !important; font-weight: 700 !important; }
[class*="st-key-tabpair_"] [data-testid="stColumn"]:last-child button:hover { background: #B5483A !important; border-color: #B5483A !important; }
[class*="st-key-tabpair_"] [data-testid="stColumn"]:last-child button:hover p { color: #fff !important; }
/* radio pills: hide the round dot in any Streamlit version */
.st-key-viewnav [data-testid="stRadio"] label > div:not(:has(p)), .st-key-tourtask [data-testid="stRadio"] label > div:not(:has(p)) { display: none !important; }
/* Convert page: option cards with an icon title and a faint corner picture, tidy dropzone, green hint */
.pagehead.sub { border-left: 0; padding-left: 0; margin: 1.2rem 0 .6rem; }
.pagehead.sub h2 { font-family: var(--serif); font-size: 1.7rem; color: var(--concrete); margin: 0; }
.pagehead.sub p { color: var(--muted); margin: .1rem 0 0; }
.tick.tile { width: 76px; height: 76px; border-radius: 22px; background: linear-gradient(145deg, #2E694B, #1F4A35); }
.cardtitle { display: flex; align-items: center; gap: .7rem; font-family: var(--serif); font-size: 1.3rem; font-weight: 700; color: var(--concrete); margin-bottom: .6rem; }
.cardtitle .ci { width: 38px; height: 38px; border-radius: 12px; background: #D7E6C9; color: #1F4A35; display: flex; align-items: center; justify-content: center; flex: none; }
[class*="st-key-optcard_"] { position: relative; overflow: hidden; background: var(--card); border: 1px solid var(--line) !important; border-radius: 20px !important;
    box-shadow: 0 6px 18px var(--shadow); padding: 1.1rem 1.3rem 1.2rem !important; margin-bottom: .6rem; }
[class*="st-key-optcard_"] .deco { position: absolute !important; right: -14px; bottom: -22px; color: rgba(95,127,90,.16); pointer-events: none; z-index: 0; }
[class*="st-key-optcard_"] > div { position: relative; z-index: 1; }
[class*="st-key-optcard_"] .deco { z-index: 0; }
.herohead { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.herohead .herofig { height: 170px; width: auto; margin: -.6rem 6% -.6rem 0; filter: drop-shadow(0 12px 18px rgba(31,74,53,.22)); animation: herofloat 6s ease-in-out infinite; }
@keyframes herofloat { 0%, 100% { translate: 0 0; } 50% { translate: 0 -8px; } }
@media (max-width: 800px) { .herohead .herofig { display: none; } }
@media (prefers-reduced-motion: reduce) { .herohead .herofig { animation: none; } }
[class*="st-key-optcard_"] .deco.pic { right: 14px; bottom: auto; top: 50%; transform: translateY(-50%); opacity: 1; z-index: 0; }
[class*="st-key-optcard_"] .deco.pic img { width: 132px; height: auto; display: block; filter: drop-shadow(0 8px 12px rgba(31,74,53,.18)); }
.st-key-optcard_output, .st-key-optcard_part, .st-key-optcard_advanced { padding-right: 10rem !important; }
@media (max-width: 1100px) { [class*="st-key-optcard_"] .deco.pic { display: none; } .st-key-optcard_output, .st-key-optcard_part, .st-key-optcard_advanced { padding-right: 1.3rem !important; } }
[data-testid="stFileUploaderDropzoneInstructions"] small { display: none !important; }
[data-testid="stFileUploaderDropzoneInstructions"] span { font-weight: 600; color: var(--concrete); }
[data-testid="stFileUploaderDropzone"] { padding: 1.4rem 1.2rem; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]), [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: #E9F1DB !important; color: var(--concrete) !important; border-radius: 12px; }
[data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] p { color: var(--concrete) !important; }
/* page auto-play bar: a light card, a clear green Play button, a speed selector */
.st-key-autoplay { background: var(--card); border: 1px solid var(--line); border-left: 8px solid var(--solid); border-radius: 18px; padding: .9rem 1.3rem !important;
    margin: .6rem 0 1rem; box-shadow: 0 8px 22px var(--shadow); }
.st-key-autoplay [data-testid="stCaptionContainer"], .st-key-autoplay [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }
[class*="st-key-apgo_"] button, [class*="st-key-apstop_"] button { min-height: 3.4rem; border-radius: 14px !important; font-size: 1.1rem; }
[class*="st-key-apgo_"] button { background: linear-gradient(180deg, #2E694B, #1F4A35) !important; border: 1px solid #1F4A35 !important;
    box-shadow: 0 6px 16px rgba(31,74,53,.35), inset 0 1px 0 rgba(255,255,255,.25) !important; }
[class*="st-key-apgo_"] button p { color: #FFFFFF !important; font-weight: 800 !important; font-size: 1.15rem !important; }
[class*="st-key-apstop_"] button { background: linear-gradient(180deg, #E06B5C, #C5473A) !important; border: 1px solid #B5483A !important;
    box-shadow: 0 6px 16px rgba(181,72,58,.35) !important; }
[class*="st-key-apstop_"] button p { color: #FFFFFF !important; font-weight: 800 !important; font-size: 1.15rem !important; }
[class*="st-key-apgo_"] button:hover, [class*="st-key-apstop_"] button:hover { translate: 0 -2px; }
.st-key-view_results { max-width: 640px; margin: 0 auto; }
/* slide cards on the Preview: accent edge, serif title, open and close with the arrow */
.st-key-prevcards [data-testid="stExpander"] details { background: var(--card); border: 1px solid var(--line); border-left: 6px solid var(--rose);
    border-radius: 16px; box-shadow: 0 4px 14px var(--shadow); margin-bottom: .55rem; }
.st-key-prevcards [data-testid="stExpander"] summary { padding: .75rem 1rem; }
.st-key-prevcards [data-testid="stExpander"] summary p { font-family: var(--serif); font-size: 1.2rem; font-weight: 700; color: var(--concrete); }
.st-key-prevcards [data-testid="stExpander"] details[open] > summary { background: linear-gradient(90deg, rgba(157,184,139,.35), rgba(157,184,139,0)); border-radius: 12px 12px 0 0; }
.st-key-prevcards [data-testid="stImage"] img { border-radius: 12px; border: 1px solid var(--line); box-shadow: 0 6px 16px var(--shadow); }
.st-key-fx, .st-key-cmpfx, .st-key-apfx { height: 0 !important; margin: 0 !important; overflow: hidden; position: absolute; }
[data-testid="stFileUploaderDropzone"] { border-radius: 10px; background: var(--drop); border: 1.5px dashed var(--steel); }
[data-testid="stTabs"] button p { font-size: .98rem; }
/* no fading of the old page while the next one loads (Streamlit dims stale elements, which looks like a flicker) */
[data-stale="true"], [data-testid="stAppViewContainer"] [data-stale="true"] { opacity: 1 !important; transition: none !important; }
/* section buttons of the Result page (a radio shown as a row of buttons) */
.st-key-viewnav [data-testid="stRadio"] [role="radiogroup"], .st-key-tourtask [data-testid="stRadio"] [role="radiogroup"] { gap: .6rem; flex-wrap: wrap; }
.st-key-viewnav [data-testid="stRadio"] label, .st-key-tourtask [data-testid="stRadio"] label { border: 1.5px solid var(--line); background: var(--card); border-radius: 999px;
    padding: .55rem 1.3rem; margin: 0; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,.06); }
.st-key-viewnav [data-testid="stRadio"] label:hover, .st-key-tourtask [data-testid="stRadio"] label:hover { border-color: var(--solid); }
.st-key-viewnav [data-testid="stRadio"] label > div:first-child, .st-key-tourtask [data-testid="stRadio"] label > div:first-child { display: none; }
.st-key-viewnav [data-testid="stRadio"] label p, .st-key-tourtask [data-testid="stRadio"] label p { font-size: 1.02rem; font-weight: 600; }
.st-key-viewnav [data-testid="stRadio"] label:has(input:checked), .st-key-tourtask [data-testid="stRadio"] label:has(input:checked) { background: var(--solid); border-color: var(--solid); }
.st-key-viewnav [data-testid="stRadio"] label:has(input:checked) p, .st-key-tourtask [data-testid="stRadio"] label:has(input:checked) p { color: var(--on-solid) !important; }
/* side by side: one scrolling area, a header per page, a bar that shows the page being read */
.cmp-rowhead { display: flex; align-items: center; gap: .5rem; padding: .4rem .9rem; margin: .9rem 0 .2rem; border-radius: 10px; background: rgba(157,184,139,.30);
               color: var(--concrete); font-size: .98rem; border: 1px solid var(--line); }
.cmp-rowhead.weak { background: rgba(245,217,138,.55); }
.cmp-sticky { width: fit-content; margin-left: auto; padding: .3rem 1.1rem; border-radius: 999px; background: var(--solid); color: var(--on-solid);
              font-size: .92rem; box-shadow: 0 6px 16px var(--shadow); }
.cmp-sticky b { color: var(--on-solid); }
[data-testid="stElementContainer"]:has(.cmp-sticky) { position: sticky; top: .25rem; z-index: 6; }
.st-key-cmpscroll [data-testid="stImage"] img { border: 1px solid var(--line); border-radius: 6px; box-shadow: 0 6px 18px var(--shadow); }
.cmp-text { max-height: 640px; overflow: auto; }
/* open files as browser-style tabs on the Result page */
.st-key-filetabs [data-testid="stRadio"] [role="radiogroup"] { gap: .3rem; flex-wrap: nowrap; overflow-x: auto; align-items: flex-end; border-bottom: 2px solid var(--line); }
.st-key-filetabs [data-testid="stRadio"] label { background: var(--drop); border: 1px solid var(--line); border-bottom: none; border-radius: 12px 12px 0 0;
    padding: .55rem 1.2rem; margin: 0; cursor: pointer; max-width: 17rem; box-shadow: none; transition: background .2s ease; }
.st-key-filetabs [data-testid="stRadio"] label:hover { background: var(--card); }
.st-key-filetabs [data-testid="stRadio"] label > div:first-child { display: none; }
.st-key-filetabs [data-testid="stRadio"] label p { font-size: .96rem; font-weight: 600; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.st-key-filetabs [data-testid="stRadio"] label:has(input:checked) { background: var(--card); border-top: 3px solid var(--solid); margin-bottom: -2px; padding-bottom: .65rem; }
.st-key-filetabs [data-testid="stRadio"] label:has(input:checked) p { color: var(--concrete); }
.openbtn { display: inline-block; white-space: nowrap; background: var(--solid); color: var(--on-solid) !important; font-weight: 600;
    padding: .3rem .75rem; border-radius: 8px; text-decoration: none !important; }
.openbtn:hover { background: var(--solid-hover); }
.htable td.none { color: var(--muted); font-size: .85rem; }
/* result tabs: larger and easier to find */
[data-testid="stTabs"] button[data-baseweb="tab"] { font-size: 1.05rem; font-weight: 600; padding: .5rem 1.2rem; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"], [data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
[data-testid="stTabs"] [role="tablist"] { gap: .5rem; }
[data-testid="stTabs"] button[data-baseweb="tab"] { border: 1.5px solid var(--line); border-radius: 999px; background: var(--card); }
[data-testid="stTabs"] button[data-baseweb="tab"]:hover { border-color: var(--solid); }
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] { background: var(--solid); border-color: var(--solid); }
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] p { color: var(--on-solid) !important; }
.pane-title { font-size: 1.05rem; font-weight: 700; color: var(--concrete); margin: .6rem 0 .4rem; }
.cmp-text { font-size: .95rem; line-height: 1.65; overflow-wrap: anywhere; }
.chip { display: inline-block; border-radius: 6px; padding: .05rem .5rem; font-weight: 600; font-size: .85rem; }
.chip.miss { background: #F2B0B0; color: #3A1C1C; } .chip.add { background: #F5D98A; color: #3A2F12; }
.cmp-text mark.miss { background: #F2B0B0; color: #3A1C1C; border-radius: 3px; padding: 0 2px; }
.cmp-text mark.add { background: #F5D98A; color: #3A2F12; border-radius: 3px; padding: 0 2px; }
/* side-by-side check */
.cmp { max-height: 30rem; overflow: auto; border: 1px solid var(--line); border-radius: 10px; background: var(--card);
       padding: .7rem .9rem; font-size: .92rem; line-height: 1.6; overflow-wrap: anywhere; }
.cmp mark.miss { background: #F2B0B0; color: #3A1C1C; border-radius: 3px; padding: 0 2px; }
.cmp mark.add { background: #F5D98A; color: #3A2F12; border-radius: 3px; padding: 0 2px; }
/* page header and card sections */
.pagehead { border-left: 5px solid var(--rose); padding: .1rem 0 .1rem .9rem; margin: .2rem 0 1.1rem; }
.pagehead h1 { margin: 0; font-size: 2rem; font-weight: 700; color: var(--concrete); line-height: 1.2; }
.pagehead p { margin: .2rem 0 0; color: var(--muted); font-size: 1.02rem; }
.sect { font-size: .8rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--muted);
        margin: .9rem 0 .25rem; padding-bottom: .25rem; border-bottom: 1px solid var(--line); }
[data-testid="stVerticalBlockBorderWrapper"] h3 { margin-top: 0; }
/* dashboard: compact tiles and a wrapping history table */
.kpis { display: grid; grid-template-columns: repeat(2, 1fr); gap: .6rem; margin: .2rem 0 1rem; }
@media (min-width: 900px) { .kpis { grid-template-columns: repeat(5, 1fr); } }
.kpi { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: .55rem .8rem; }
.kpi span { display: block; font-size: .78rem; color: var(--muted); font-weight: 600; letter-spacing: .02em; }
.kpi b { display: block; font-size: 1.35rem; color: var(--concrete); line-height: 1.3; font-weight: 700; }
.htable-wrap { border: 1px solid var(--line); border-radius: 12px; background: var(--card); overflow: hidden; }
.htable { width: 100%; border-collapse: collapse; table-layout: fixed; font-size: .93rem; }
.htable th { text-align: left; font-size: .76rem; text-transform: uppercase; letter-spacing: .05em; color: var(--concrete);
             padding: .55rem .6rem; border-bottom: 1px solid var(--line); background: rgba(31,74,53,.12); }
.htable td { padding: .5rem .6rem; border-bottom: 1px solid var(--line); vertical-align: top; overflow-wrap: anywhere; word-break: break-word; }
.htable tr:last-child td { border-bottom: 0; }
.htable td.num, .htable th.num { text-align: right; }
.htable .err { display: block; color: #B04A4A; font-size: .84rem; margin-top: .15rem; }
.htable .ok { color: #3F7D58; font-weight: 600; } .htable .bad { color: #B04A4A; font-weight: 600; }
/* top bar */
.brand { font-size: 1.05rem; font-weight: 650; color: var(--concrete); }
.brand .mark { display: inline-flex; margin-right: .6rem; transition: rotate .3s ease, scale .3s ease; }
.brand .mark svg { width: 2.15rem; height: 2.15rem; filter: drop-shadow(0 4px 8px rgba(31,74,53,.3)); }
.brand:hover .mark { rotate: -6deg; scale: 1.06; }
[data-testid="stPageLink"] a { border-radius: 8px; padding: .35rem .6rem; font-size: 1rem; white-space: nowrap; color: var(--ink); justify-content: center; }
[data-testid="stPageLink"] a:hover { background: rgba(31,74,53,.08); }
[data-testid="stPageLink"] a[aria-current="page"] { background: rgba(157,184,139,.28); color: var(--concrete); font-weight: 650; }
.topline { border: 0; border-top: 1px solid var(--line); margin: .7rem 0 .4rem; }
/* home */
.hero { padding: 2.6rem 2rem 2.2rem; border-radius: 16px; background: linear-gradient(160deg, rgba(248,204,170,.55), rgba(157,184,139,.28)); }
.hero .eyebrow { font-size: .85rem; letter-spacing: .12em; text-transform: uppercase; color: var(--concrete); font-weight: 650; opacity:.8; }
.hero h1 { font-size: 2.75rem !important; line-height: 1.12; margin: .4rem 0 .7rem; padding: 0; }
.hero p { font-size: 1.15rem; max-width: 40rem; margin: 0; color: var(--ink); }
.palette { display:flex; height: 6px; border-radius: 6px; overflow:hidden; margin: 1.1rem 0 0; max-width: 16rem; }
.palette i { flex:1; }
.sec { margin-top: 2.6rem; }
.sec .kicker { font-size: .85rem; letter-spacing: .12em; text-transform: uppercase; color: var(--steel); font-weight: 650; }
.sec h2 { margin: .1rem 0 .3rem; padding: 0; }
.feat { font-size: 1rem; color: var(--ink); }
.feat b { color: var(--concrete); font-size: 1.1rem; }
.chip { display: inline-block; padding: .12rem .65rem; margin: .15rem .1rem; border-radius: 999px; background: rgba(157,184,139,.25);
        color: #2E5A3E; font-size: .9rem; }
.stat { font-size: 1.9rem; font-weight: 700; color: var(--concrete); line-height: 1.1; }
.stat small { display:block; font-size: .85rem; font-weight: 400; color: var(--muted); margin-top: .25rem; }
.step-no { display:inline-flex; width:1.7rem; height:1.7rem; border-radius:50%; align-items:center; justify-content:center;
           background: var(--peach); color: var(--concrete); font-weight: 700; font-size:.9rem; margin-bottom:.4rem; }
.stbadge { display:inline-block; padding:.18rem .7rem; border-radius:999px; font-size:.8rem; font-weight:600; white-space:nowrap;
           border:1px solid var(--line); color:var(--concrete); background:rgba(95,127,90,.16); }
.stbadge::before { content:""; display:inline-block; width:.5rem; height:.5rem; border-radius:50%; margin-right:.45rem; background:var(--steel); }
.stbadge.ok { background:rgba(110,160,120,.2); } .stbadge.ok::before { background:#5E9A6E; }
.stbadge.warn { background:rgba(224,170,90,.22); } .stbadge.warn::before { background:#D69A3C; }
.stbadge.bad { background:rgba(200,110,110,.2); } .stbadge.bad::before { background:#C25B5B; }
.foot { margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--line); color: var(--muted); font-size: .94rem; }
/* top bar: one row; items centred on one line; the last two items (app button, theme switch) sit at the right */
.st-key-topbar, .st-key-topbar * { overflow: visible !important; }
.st-key-topbar [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .25rem .3rem; align-items: center !important; }
@media (min-width: 1250px) { .st-key-topbar [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; } }
.st-key-topbar [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; align-self: center !important; padding: 0 !important; }
.st-key-topbar [data-testid="stVerticalBlock"], .st-key-topbar [data-testid="stElementContainer"], .st-key-topbar [data-testid="stMarkdownContainer"],
.st-key-topbar [data-testid="stPageLink"] { margin: 0 !important; gap: 0 !important; padding-top: 0 !important; padding-bottom: 0 !important; }
.st-key-topbar [data-testid="stMarkdownContainer"] p, .st-key-topbar a p { margin: 0 !important; line-height: 1.2 !important; }
.st-key-topbar .brand, .st-key-topbar .chipwrap { padding: 0; display: flex; align-items: center; min-height: 2.4rem; }
.st-key-topbar [data-testid="stColumn"] a { display: inline-flex !important; align-items: center; min-height: 2.4rem; padding: 0 .6rem !important; white-space: nowrap; }
.st-key-topbar [data-testid="stColumn"] button { min-height: 2.4rem; padding: 0 .7rem; white-space: nowrap; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) { margin-left: auto; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a { background: linear-gradient(180deg, #2E694B, #1F4A35); font-weight: 650; border-radius: 12px; padding: 0 1.2rem !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 8px 18px rgba(31,74,53,.28); transition: translate .18s ease, box-shadow .2s ease; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a:hover { translate: 0 -2px; box-shadow: inset 0 1px 0 rgba(255,255,255,.26), 0 12px 24px rgba(31,74,53,.36); }
.st-key-topbar [data-testid="stColumn"]:last-child button { width: 2.6rem; height: 2.6rem; min-height: 0; padding: 0 !important; border-radius: 50%; font-size: 1.1rem; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a, .st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a * { color: var(--on-solid) !important; }
.st-key-topbar [data-testid="stColumn"] a { transition: background .2s ease, color .2s ease; }
/* the bar is a panel of its own, with darker, bolder links and a clear current page */
.st-key-topbar { position: relative; z-index: 5; background: rgba(255,251,238,.88); backdrop-filter: blur(6px); border: 1px solid var(--line); border-radius: 22px; padding: .45rem 1.1rem !important; box-shadow: 0 6px 22px var(--shadow); }
.st-key-topbar .brand { font-family: var(--serif); }
.st-key-topbar [data-testid="stColumn"] a, .st-key-topbar .navlink { font-size: 1.05rem; font-weight: 600; color: var(--ink) !important; text-decoration: none !important; border-radius: 9px; }
.st-key-topbar [data-testid="stColumn"] a:hover, .st-key-topbar .navlink:hover { background: rgba(31,74,53,.12); }
.st-key-topbar [data-testid="stColumn"] a[aria-current="page"] { background: rgba(31,74,53,.14); color: var(--concrete) !important; font-weight: 700; box-shadow: inset 0 -3px 0 var(--rose); }
.st-key-topbar .brand { font-size: 1.15rem; font-weight: 700; }
/* Streamlit's page links wrap their text in extra elements with their own weight; make them match the other links */
.st-key-topbar [data-testid="stColumn"] a *, .st-key-topbar [data-testid="stPageLink"] a p { font-weight: inherit !important; font-size: inherit !important; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a:hover { background: var(--solid-hover); }
.topline { display: none; }
/* more room between the links as the screen gets wider (kept tight below 1500px so the bar stays on one row) */
@media (min-width: 1600px) { .st-key-topbar [data-testid="stColumn"] a, .st-key-topbar .navlink { padding: 0 .85rem !important; }
  .st-key-topbar [data-testid="stHorizontalBlock"] { gap: .25rem .55rem; } }
@media (min-width: 1850px) { .st-key-topbar [data-testid="stColumn"] a, .st-key-topbar .navlink { padding: 0 1.05rem !important; }
  .st-key-topbar [data-testid="stHorizontalBlock"] { gap: .25rem .8rem; } }
.navlink { display: inline-flex; align-items: center; min-height: 2.4rem; padding: 0 .6rem; border-radius: 8px; color: var(--ink) !important; text-decoration: none !important;
           font-size: 1rem; white-space: nowrap; }
.navlink:hover { background: rgba(31,74,53,.08); }
/* tablet and phone */
@media (max-width: 900px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  h1 { font-size: 1.9rem !important; } h2 { font-size: 1.55rem !important; }
  .hero { padding: 1.8rem 1.2rem; } .hero h1 { font-size: 2.1rem !important; }
}
@media (max-width: 560px) {
  h1 { font-size: 1.65rem !important; } h2 { font-size: 1.4rem !important; }
  .hero h1 { font-size: 1.8rem !important; } .hero p { font-size: 1.05rem; }
  .stat { font-size: 1.6rem; }
}
.doc-group { font-size: .85rem; font-weight: 650; letter-spacing: .1em; text-transform: uppercase; color: var(--steel); margin: 1rem 0 .3rem; }
.anchor { position: relative; top: -70px; visibility: hidden; height: 0; }
</style>
"""


# Dim mode: darker surfaces for low light, same palette. Streamlit's own widgets get their colours from the theme
# file, so the main surfaces and widgets are overridden here.
DIM_CSS = """
<style>
:root { --concrete:#E9DDB4; --steel:#A9C79A; --rose:#6F9468; --ink:#EDE6D0; --muted:#A9B8A8; --line:rgba(233,221,180,.20);
        --card:#1D3327; --bg:#12241B; --drop:#193026; --shadow:rgba(0,0,0,.35);
        --solid:#A9C79A; --on-solid:#12241B; --solid-hover:#C2DCB4; --band:#1D3327; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background: var(--bg) !important; color: var(--ink); }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp small, .stApp td, .stApp th,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] { color: var(--ink); }
h1, h2, h3, h4 { color: #F3E3BF !important; }
[data-baseweb="input"] > div, [data-baseweb="select"] > div, [data-baseweb="textarea"], textarea, input
  { background: #17301F !important; color: var(--ink) !important; border-color: var(--line) !important; }
[data-testid="stExpander"] details, [data-testid="stTable"], [data-testid="stDataFrame"] { background: var(--card); border-color: var(--line); }
.stButton > button, .stDownloadButton > button, .stLinkButton > a, [data-testid="stFileUploaderDropzone"] button { background: linear-gradient(180deg, #22402F, #1B3326); color: var(--ink); border-color: var(--line); box-shadow: inset 0 1px 0 rgba(255,255,255,.06), 0 2px 8px rgba(0,0,0,.3); }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"], .stDownloadButton > button[data-testid="stBaseButton-primary"] { background: linear-gradient(180deg, #B7D3A8, #9DBD8D); color: #12241B; border-color: #9DBD8D; }
.stButton > button[kind="primary"] p, .stDownloadButton > button[kind="primary"] p { color: #12241B !important; }
.stattile .ico, .fileicon { background: rgba(169,199,154,.25); color: #C4DDB6; }
.panelbar { background: linear-gradient(180deg, #2F5F46, #244A36); }
.st-key-view_results button { background: linear-gradient(135deg, #C4DDB6, #9DBD8D 60%, #B7D3A8) !important; border-color: #B7D3A8 !important; }
.st-key-view_results button p { color: #12241B !important; }
.st-key-view_results button:hover { background: linear-gradient(135deg, #D2E8C5, #A9C79A 60%, #C4DDB6) !important; }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a { background: linear-gradient(180deg, #B7D3A8, #9DBD8D); }
.st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a, .st-key-topbar [data-testid="stColumn"]:nth-last-child(2) a * { color: #12241B !important; }
.hero { background: linear-gradient(160deg, rgba(157,184,139,.28), rgba(95,127,90,.25)); }
.hero p, .feat, .stat { color: var(--ink); } .feat b, .stat { color: #F3E3BF; }
.chip { background: rgba(157,184,139,.22); color: #E9DDB4; }
.st-key-topbar { background: rgba(29,51,39,.9); }
.stApp { background: radial-gradient(60rem 40rem at 100% 0, rgba(111,148,104,.25), transparent 70%), var(--bg) !important; }
.lp-top { background-image: none !important; }
.pg-art { display: none; }
.pg-foot { background: #0E2218 !important; min-height: 4rem; } .pg-foot span { padding-bottom: 1.3rem; }
.lp-foot { background: #0E2218 !important; }
.ficon { filter: brightness(.92); }
.btn.ghost { background: transparent; border-color: var(--solid); color: #EDE6D0 !important; } .btn.ghost:hover { background: rgba(169,199,154,.16); }
.lp-foot { min-height: 6rem !important; margin-top: 2rem; }
.fitem { background: rgba(29,51,39,.8); } .win { background: rgba(29,51,39,.96); } .win .pane + .pane { background: rgba(0,0,0,.18); }
.st-key-topbar [data-testid="stColumn"] a, .st-key-topbar .navlink { color: #EDE6D0 !important; }
.st-key-topbar [data-testid="stColumn"] a:hover, .st-key-topbar .navlink:hover { background: rgba(169,199,154,.14); }
.st-key-topbar [data-testid="stColumn"] a[aria-current="page"] { background: rgba(169,199,154,.18); color: #F3E3BF !important; }
.lp-badge, .win .tags span { color: #F3E3BF !important; }
.step-no { background: var(--solid); color: var(--on-solid); }
[data-testid="stPageLink"] a { color: var(--ink); } [data-testid="stPageLink"] a:hover { background: rgba(169,199,154,.12); }
[data-testid="stPageLink"] a[aria-current="page"] { background: rgba(157,184,139,.30); color:#F3E3BF; }
[data-testid="stTabs"] button p { color: var(--ink); }
[data-testid="stMetricValue"] { color:#F3E3BF; }
code { background: rgba(0,0,0,.25) !important; color:#E9DDB4 !important; }
.htable th { background: rgba(169,199,154,.10); }
.htable .err, .htable .bad { color: #F0A0A0; } .htable .ok { color: #8FD3A8; }
</style>
"""


def dim() -> bool:
    return st.session_state.get("dim", st.query_params.get("theme") == "dim")


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    # backgrounds: soft instead of bright white
    st.markdown("<style>.stApp, [data-testid='stAppViewContainer'], [data-testid='stHeader'] { background: var(--bg); }"
                "[data-testid='stMain'], section.main { overflow-x: hidden; }"
                ".stApp { background: radial-gradient(60rem 40rem at 100% 0, rgba(157,184,139,.28), transparent 70%),"
                " radial-gradient(50rem 36rem at 0 100%, rgba(157,184,139,.22), transparent 70%), var(--bg); }</style>",
                unsafe_allow_html=True)
    if dim():
        st.markdown(DIM_CSS, unsafe_allow_html=True)


def _model_status() -> dict:
    from src.model_status import model_status
    return model_status()


_STATUS = BackgroundValue(_model_status, ttl=120, default={"label": "AI model · checking", "level": "none",
                                                           "detail": "checking whether a model is running"})


def _status() -> dict:
    """Answered at once from the last check; the network check runs in a background thread."""
    return _STATUS.get()


def _repo_status() -> dict:
    from src.project_status import repo_status
    return repo_status()


_REPO = BackgroundValue(_repo_status, ttl=900, default={"label": "", "detail": ""}, first_wait=0.3)


def repo_activity() -> dict:
    """GitHub activity, answered at once from the last check (never waits on the network)."""
    return _REPO.get()


def status_chip() -> str:
    s = _status()
    return f'<span class="stbadge {s["level"]}" title="{s["detail"]}">{s["label"]}</span>'


_ART = """
<style>
.block-container, [data-testid="stMainBlockContainer"] { position: relative; z-index: 0; }
.pg-art { position: absolute; z-index: -1; top: -1.2rem; left: 50%; translate: -50% 0; width: 100vw; height: 46vw; max-height: 640px; pointer-events: none;
          background: url(@WIDE@) top center / 100% auto no-repeat; opacity: .8; }
.pg-foot { position: relative; margin: 3.5rem 0 0; width: 100vw; margin-left: calc(50% - 50vw); min-height: max(7rem, 21vw); background: url(@FOOT@) bottom center / 100% 100% no-repeat;
           display: flex; align-items: flex-end; justify-content: center; }
.pg-foot span { color: #FCF4DB; font-size: .95rem; padding-bottom: 1.1rem; }
[data-testid="stMainBlockContainer"], .block-container { padding-bottom: 0 !important; }
@media (max-width: 1000px) { .pg-art { background-image: url(@TALL@); height: 70vw; } }
@media (max-width: 560px) { .pg-art { background-image: url(@PHONE@); height: 120vw; } }
@media print { .pg-art, .pg-foot { display: none; } }
</style>
"""


def page_art() -> None:
    """Soft background art behind the top of every page except Home (which has its own)."""
    import landing
    css = (_ART.replace("@WIDE@", landing._uri("hero_wide.webp")).replace("@FOOT@", landing._uri("footer.webp"))
           .replace("@TALL@", landing._uri("hero_tall.webp")).replace("@PHONE@", landing._uri("hero_phone.webp")))
    st.markdown(css + '<div class="pg-art"></div>', unsafe_allow_html=True)


def page_foot() -> None:
    st.markdown('<div class="pg-foot"><span>Document Analyst · runs on this computer</span></div>', unsafe_allow_html=True)


def topbar(current: str) -> None:
    """Brand, status chip and page links on one wrapping row; the app button and theme switch at the right.
    ``st.page_link`` needs the pages registered first (``st.navigation`` runs before this). Features, How it
    works and About are in-page links on the Home page."""
    home = current == "Home"
    pre = "" if home else "/"
    with st.container(key="topbar"):
        c = st.columns(11)
        c[0].markdown('<div class="brand"><span class="mark">' + brand.LOGO_SVG + '</span>Document Analyst</div>', unsafe_allow_html=True)
        c[1].markdown('<div class="chipwrap">' + status_chip() + '</div>', unsafe_allow_html=True)
        c[2].page_link("views/home.py", label="Home")
        for col, (anchor, label) in zip(c[3:6], [("features", "Features"), ("how", "How it works"), ("about", "About")]):
            col.markdown(f'<a class="navlink" target="_self" href="{pre}#{anchor}">{label}</a>', unsafe_allow_html=True)
        c[6].page_link("views/tour.py", label="User guide")
        c[7].page_link("views/dashboard.py", label="Dashboard")
        c[8].page_link("views/docs.py", label="Docs")
        c[9].page_link("views/convert.py", label="Open the app")
        if c[10].button("☀" if dim() else "☾", key="theme_toggle", help="Switch between soft light and dim mode (currently " + ("dim" if dim() else "light") + ")"):
            st.session_state["dim"] = not dim()
            st.rerun()
    st.markdown('<hr class="topline">', unsafe_allow_html=True)


_ICON = {
    "image": '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><circle cx="9" cy="10" r="1.7"/><path d="M4 17l5-4.5 3.5 3 3-3L20 17"/>',
    "part": '<path d="M6 3.5h8l4 4V20.5H6z"/><path d="M14 3.5v4h4M9 12h6M9 15.5h6"/>',
    "toggle": '<rect x="3" y="7.5" width="18" height="9" rx="4.5"/><circle cx="16" cy="12" r="2.6" fill="currentColor"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8v.4"/>',
    "files": '<path d="M3.5 7.5a2 2 0 0 1 2-2H10l2 2.2h6.5a2 2 0 0 1 2 2V17.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>',
    "convert": '<path d="M7 3.5h7l4 4V13M7 3.5v17h4"/><path d="M13 18a4 4 0 0 1 6.5-3M19.5 12.5v2.5h-2.5M19 20a4 4 0 0 1-6.5 0" />',
}


def icon_svg(name: str, size: int = 22) -> str:
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICON[name]}</svg>')


def card_title(name: str, title: str) -> None:
    """A card heading: a round icon and the title."""
    st.markdown(f'<div class="cardtitle"><span class="ci">{icon_svg(name, 20)}</span><span>{title}</span></div>', unsafe_allow_html=True)


@functools.lru_cache(maxsize=None)
def asset_uri(name: str) -> str:
    """A picture of app/assets as a data URI (the pictures are small WebP files), or '' when it is missing."""
    path = Path(__file__).with_name("assets") / name
    try:
        return "data:image/webp;base64," + base64.b64encode(path.read_bytes()).decode()
    except OSError:
        return ""


_DECO_PICTURE = {"image": "icon_output.webp", "part": "icon_tokens.webp", "toggle": "icon_advanced.webp"}


def card_deco(name: str) -> None:
    """The picture in the corner of a card (decoration only); a faint icon when the picture file is missing."""
    uri = asset_uri(_DECO_PICTURE.get(name, ""))
    if uri:
        st.markdown(f'<div class="deco pic"><img src="{uri}" alt=""></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="deco">{icon_svg(name, 120)}</div>', unsafe_allow_html=True)


def page_title(title: str, subtitle: str = "", tick: bool = False, icon: str = "", hero: str = "") -> None:
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    if tick:      # a check mark in a round badge beside the title (Result page)
        mark = ('<span class="tick"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" '
                'stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></span>')
        st.markdown(f'<div class="pagehead ok">{mark}<div><h1>{title}</h1>{sub}</div></div>', unsafe_allow_html=True)
        return
    if hero and asset_uri(hero):      # a large picture at the right end of the title row (Convert page)
        st.markdown(f'<div class="pagehead herohead"><div><h1>{title}</h1>{sub}</div><img class="herofig" src="{asset_uri(hero)}" alt=""></div>',
                    unsafe_allow_html=True)
        return
    if icon:      # a rounded icon tile beside the title (Convert page)
        tile = f'<span class="tick tile">{icon_svg(icon, 34)}</span>'
        st.markdown(f'<div class="pagehead ok">{tile}<div><h1>{title}</h1>{sub}</div></div>', unsafe_allow_html=True)
        return
    st.markdown(f'<div class="pagehead"><h1>{title}</h1>{sub}</div>', unsafe_allow_html=True)


def chips(items) -> None:
    st.markdown("".join(f'<span class="chip">{i}</span>' for i in items), unsafe_allow_html=True)


def render_markdown(md: str, assets: dict[str, bytes], limit: int = 200_000, show_original: bool = False) -> None:
    """Rendered preview. A picture that has text read from it is shown as that text only; with
    ``show_original`` the picture appears beside its text. Pictures with no text of their own (diagrams,
    equations) are always shown. Images come from memory, because a plain link to ``assets/...`` would not
    resolve in the browser."""
    from src.preview import split_blocks
    for blk in split_blocks(md[:limit], assets):
        if blk[0] == "md":
            st.markdown(blk[1])
            continue
        _, alt, name, text = blk
        if not text:
            st.image(assets[name], caption=alt)
        elif show_original:
            left, right = st.columns(2)
            left.image(assets[name], caption="Original")
            right.markdown(text)
        else:
            st.markdown(text)


def human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def human_time(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f} s"
    m, s = divmod(int(round(seconds)), 60)
    return f"{m} min {s:02d} s" if m < 60 else f"{m // 60} h {m % 60:02d} min"
