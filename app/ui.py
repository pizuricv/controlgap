"""Shared state, styling and widgets for the ControlGap app.

The parameter store is a plain dict in session state, not the widget keys
themselves. Streamlit drops widget state for widgets that were not rendered in
the last run, and each chapter renders only the controls it teaches, so the
dict is what survives moving between chapters.
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from urllib.parse import quote

import controlgap as cg
from incidents import INCIDENTS

REPO = "https://github.com/pizuricv/controlgap"
PAPER = f"{REPO}/blob/main/paper/ai-drake-equation-v4.md"

# Validated for colour-blind safety; do not add new series hues.
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"
FIT = {"type": "fit", "contains": "padding"}
LAYERS = ("Detection", "Intervention", "Containment")
# Plain words on the page. The paper's symbols live in the glossary and the maths expanders.
NAMES = {
    "nu": "Usage", "C": "Capability", "A": "Access", "O": "Autonomy", "X": "Reach", "M": "Trigger",
    "V": "Slips past the defences", "p_I": "Cannot be undone", "e0": "Detection", "e1": "Intervention",
    "e2": "Containment", "rho": "Shared blind spot", "r_esc": "Speed of spread", "tau": "Recovery time",
}  # fmt: skip
GLOSSARY = [
    ("Risk", "hazard, λ", "How often things would go badly wrong, compared with a reference year. A rate, not a probability of doom."),
    ("Usage", "episodes, ν", "How many times AI systems are run in ways that matter for this scenario. The only term with no ceiling."),
    ("Capability", "C", "How much of what this scenario needs the AI can already do."),
    ("Access", "A", "How many people or systems can get hold of that capability."),
    ("Autonomy", "agency, O", "Whether it can act by itself: tools, permissions, long unsupervised runs."),
    ("Reach", "exposure, X", "What it is connected to: money, cloud systems, factories, labs."),
    ("Trigger", "M", "Whether the chain starts at all: someone tries, the system tries, or somebody acts on a confident mistake."),
    ("Layers", "e", "Detection, intervention and containment. Each stops some share of what reaches it."),
    ("Shared blind spot", "common-mode failure, ρ", "One weakness that defeats every layer at once."),
    ("Slips past the defences", "residual vulnerability, V", "The share of events that no layer stops."),
    ("Cannot be undone", "irreversibility, p_I", "The share of events that spread faster than we can fix them."),
    ("Coupling", "g", "How much a more capable AI helps itself to access, autonomy and reach, and wears down its own oversight."),
    ("Control gap", "Control Gap Index", "Whether the things that give AI real-world power are growing faster than our ability to control it."),
]
KEYS = ("C", "A", "O", "X", "M", "e0", "e1", "e2", "rho", "r_esc", "tau", "g")
GROWTH_KEYS = ("gnu", "gC", "gA", "gO", "gX", "gM", "de0", "de1", "de2", "drho", "dtau", "horizon")

# Every preset is illustrative. None of these values is a measurement.
PRESETS = {
    "The paper's example": dict(
        icon="📄", short="The paper's example", tagline="The numbers used throughout the paper.",
        about="A neutral starting point: someone always tries, and a smarter AI does not help itself to more power. Start here if you want the figures to match the paper.",
        C=0.20, A=0.70, O=0.50, X=0.60, M=1.00, e0=0.60, e1=0.50, e2=0.50, rho=0.10, r_esc=1.0, tau=1.0, g=0.0,
        gnu=10, gC=5, gA=2, gO=4, gX=3, gM=0, de0=1.5, de1=1.0, de2=0.0, drho=0.5, dtau=-3, horizon=10),
    "Autonomous cyber operations": dict(
        icon="💻", short="Autonomous cyber ops", tagline="The system is the one acting.",
        about="An AI running hacking operations by itself. Things move in hours, and the more capable it is, the better it gets at finding its own way in and dodging its own oversight.",
        C=0.45, A=0.60, O=0.70, X=0.70, M=0.15, e0=0.70, e1=0.50, e2=0.40, rho=0.15, r_esc=2.0, tau=0.5, g=0.40,
        gnu=18, gC=8, gA=3, gO=7, gX=5, gM=2, de0=2.0, de1=1.0, de2=0.5, drho=0.5, dtau=-5, horizon=10),
    "AI-enabled biological misuse": dict(
        icon="🧬", short="AI-enabled bio misuse", tagline="A human is the one acting.",
        about="Someone uses AI to help build a biological weapon. Very few people would try, but a release cannot be recalled, so recovery is slow and the damage is hard to undo.",
        C=0.30, A=0.50, O=0.20, X=0.30, M=0.05, e0=0.80, e1=0.60, e2=0.50, rho=0.05, r_esc=0.2, tau=10.0, g=0.0,
        gnu=8, gC=6, gA=4, gO=1, gX=2, gM=0, de0=1.0, de1=1.0, de2=0.5, drho=0.0, dtau=-2, horizon=10),
    "Cascading infrastructure failure": dict(
        icon="⚡", short="Cascading infra failure", tagline="Nobody has to intend it.",
        about="Automated systems that run power, finance or logistics knock each other over. No villain needed: one fault spreads, because tightly linked systems share the same weaknesses and things escalate fast.",
        C=0.60, A=0.90, O=0.80, X=0.50, M=0.40, e0=0.50, e1=0.40, e2=0.60, rho=0.25, r_esc=4.0, tau=2.0, g=0.0,
        gnu=14, gC=5, gA=2, gO=6, gX=4, gM=0, de0=1.0, de1=0.5, de2=0.0, drho=1.0, dtau=-2, horizon=10),
}  # fmt: skip

# Every precursor event is also a scenario, so the tour can be started from a real one.
FROM_INCIDENTS = {
    incident.scenario_name: dict(
        icon=incident.scenario_icon, short=incident.scenario_short,
        tagline="From a real event.", about=incident.scenario_why, incident=incident.key, **incident.preset,
    )
    for incident in INCIDENTS
}
BASE_PRESETS = dict(PRESETS)  # the four written for this app, without the ones derived from real events
PRESETS |= FROM_INCIDENTS
FIRST = next(iter(BASE_PRESETS))

CSS = """
<style>
/* Page frame */
[data-testid="stMainBlockContainer"] {padding-top: 3.6rem; max-width: 72rem;}
[data-testid="stMarkdownContainer"] > p, [data-testid="stMarkdownContainer"] > ul, [data-testid="stMarkdownContainer"] > ol {max-width: 44rem;}
[data-testid="stMetricValue"] {font-variant-numeric: tabular-nums;}
[data-testid="stMetricLabel"] p {white-space: normal; overflow: visible;}
[data-testid="stSliderThumbValue"] {color: inherit; font-weight: 600; font-variant-numeric: tabular-nums;}
[data-testid="stSidebarHeader"] {height: 2.75rem; min-height: 0; margin-bottom: 0;}
[data-testid="stButton"] button p {white-space: normal; line-height: 1.25;}
.katex-display {overflow-x: auto; overflow-y: hidden; padding-bottom: .35rem; scrollbar-width: thin; text-align: left;}
.katex-display > .katex {text-align: left; margin: 0;}

/* Progress: the five parts of the tour by name, and where you are in them */
.cg-steps {display: flex; align-items: flex-end; justify-content: space-between; gap: .6rem 1.5rem; flex-wrap: wrap; margin: 0 0 1.1rem;
           padding-bottom: .7rem; border-bottom: 1px solid rgba(128,128,128,.2);}
.cg-steps .track {display: flex; gap: 1.1rem; flex-wrap: wrap;}
.cg-steps .gl {font-size: .66rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; opacity: .45; margin-bottom: .3rem;}
.cg-steps .g.here .gl {opacity: 1; color: #2a78d6;}
.cg-steps .gs {display: flex; gap: .25rem;}
.cg-steps .d {width: 1.7rem; height: .4rem; border-radius: 1rem; background: rgba(128,128,128,.25);}
.cg-steps .d.done {background: #1baf7a;}
.cg-steps .d.now {background: #2a78d6; box-shadow: 0 0 0 3px rgba(42,120,214,.22);}
.cg-steps .lab {font-size: .85rem; display: flex; align-items: center; gap: .3rem; flex-wrap: wrap;}
.cg-share {display: inline-flex; gap: .35rem; margin-left: .6rem;}
.cg-share a {display: inline-flex; align-items: center; justify-content: center; width: 1.9rem; height: 1.9rem; border-radius: 50%; border: 1px solid rgba(128,128,128,.35); color: inherit !important; transition: background .15s, color .15s, transform .15s;}
.cg-share a:hover {background: #1f66c1; border-color: #1f66c1; color: #fff !important; transform: translateY(-1px);}

/* In plain words */
.cg-plain {border-left: 3px solid #1baf7a; padding: .15rem 0 .15rem 1.1rem; margin: .5rem 0 1.3rem; max-width: 46rem;}
.cg-plain .tx {font-size: 1.05rem; line-height: 1.6; font-style: italic; opacity: .92;}
.cg-plain .tag {font-size: .72rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; opacity: .65; margin-bottom: .2rem; font-style: normal;}

/* Guess first */
[class*="st-key-quiz_"] {border: 1px solid rgba(128,128,128,.3); border-radius: .6rem; padding: .9rem 1.2rem .7rem; margin-bottom: 1.2rem; max-width: 46rem;
                         background: rgba(128,128,128,.05);}
[class*="st-key-quiz_"] .cg-q {font-weight: 600; font-size: 1.02rem; line-height: 1.45;}
.cg-right, .cg-wrong {border-radius: .4rem; padding: .6rem .9rem; font-size: .96rem; line-height: 1.5; border-left: 3px solid;}
.cg-right {background: rgba(27,175,122,.10); border-color: #1baf7a;}
.cg-wrong {background: rgba(235,104,52,.09); border-color: #eb6834;}

/* The two sides, on the first page */
.cg-side-card {border-radius: .6rem; padding: 1rem 1.3rem; height: 100%; border: 1px solid rgba(128,128,128,.25);}
.cg-side-card h4 {margin: 0 0 .5rem; padding: 0; font-size: .8rem; letter-spacing: .08em; text-transform: uppercase; font-weight: 700;}
.cg-side-card .row {padding: .3rem 0; font-size: 1rem; line-height: 1.4; border-top: 1px solid rgba(128,128,128,.15);}
.cg-push {border-top: 3px solid #eb6834;} .cg-push h4 {color: #c9531f;}
.cg-hold {border-top: 3px solid #2a78d6;} .cg-hold h4 {color: #2a78d6;}

/* Drake, pointed the other way */
.cg-drake {display: flex; flex-wrap: wrap; gap: 1.2rem 2.4rem; align-items: flex-start; margin: .4rem 0 1.4rem;}
.cg-drake .story {flex: 1 1 18rem; max-width: 24rem;}
.cg-drake .story p {font-size: 1rem; line-height: 1.6; margin: .45rem 0 0;}
.cg-drake .eqs {flex: 2 1 30rem; min-width: 0;}
.cg-drake .who {font-size: .72rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; margin: .2rem 0 .45rem;}
.cg-drake .who span {font-weight: 400; letter-spacing: 0; text-transform: none; font-style: italic; opacity: .7; font-size: .85rem;}
.cg-eq {display: flex; flex-wrap: wrap; align-items: stretch; gap: .3rem; margin-bottom: 1.1rem;}
.cg-eq .t {flex: 1 1 4.6rem; max-width: 7rem; border-radius: .5rem; padding: .5rem .45rem .45rem; text-align: center; border: 1px solid rgba(128,128,128,.28); background: rgba(128,128,128,.05);}
.cg-eq .s {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-size: 1.35rem; font-weight: 700; line-height: 1.1; font-style: italic;}
.cg-eq.ours .s {font-size: .98rem; font-style: normal; line-height: 1.35;}
.cg-eq .c {font-size: .7rem; line-height: 1.25; opacity: .75; margin-top: .25rem;}
.cg-eq .op {align-self: center; font-size: 1rem; opacity: .45; padding: 0 .05rem;}
.cg-eq .t.out {background: #14253f; color: #f3f1ec; border-color: #14253f;}
.cg-eq .t.p {border-top: 3px solid #eb6834;} .cg-eq .t.d {border-top: 3px solid #2a78d6;}
.cg-drake .hope {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-style: italic; font-size: 1.12rem; margin-top: -.2rem;}

/* The game: world cards and the verdict */
.cg-cardtag {display: block; font-size: .68rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; opacity: .65; margin-bottom: .2rem;}
.cg-verdict {border-radius: .9rem; padding: 1.3rem 1.5rem 1.1rem; margin: .4rem 0 1.2rem; background: #101d33; color: #f3f1ec; border-top: 4px solid #8a94a6; animation: cg-rise .5s ease both;}
.cg-verdict.m-gold {border-top-color: #e8b84a;} .cg-verdict.m-silver {border-top-color: #c3cad6;} .cg-verdict.m-bronze {border-top-color: #c98352;}
.cg-verdict .top {display: flex; justify-content: space-between; gap: 1.5rem; flex-wrap: wrap; align-items: flex-start;}
.cg-verdict .cg-kicker {color: #9fb2cf;}
.cg-verdict .title {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-size: 2.3rem; font-weight: 700; line-height: 1.1; margin: .1rem 0 .4rem; color: #fff;}
.cg-verdict .line {max-width: 34rem; opacity: .9; line-height: 1.5;}
.cg-verdict .medal {text-align: right; font-size: .8rem; opacity: .85;}
.cg-verdict .medal span {display: block; font-size: 1.5rem; font-weight: 700; color: #fff;}
.cg-verdict.m-gold .medal span {color: #f2cc6b;} .cg-verdict.m-bronze .medal span {color: #e0a27a;}
.cg-verdict .bars {margin: 1.1rem 0 .9rem;}
.cg-verdict .r {display: flex; align-items: center; gap: .7rem; margin: .35rem 0; font-size: .9rem;}
.cg-verdict .r span {width: 4.2rem; opacity: .8;} .cg-verdict .r b {width: 3.2rem; text-align: right; font-variant-numeric: tabular-nums;}
.cg-verdict .bar {flex: 1; height: .7rem; border-radius: 1rem; background: rgba(255,255,255,.12); overflow: hidden;}
.cg-verdict .bar i {display: block; height: 100%; border-radius: 1rem; background: #8a94a6; animation: cg-grow .9s cubic-bezier(.2,.7,.2,1) both; transform-origin: left;}
.cg-verdict .bar i.you {background: #4c9bff;}
.cg-verdict table {width: 100%; border-collapse: collapse; font-size: .82rem; font-variant-numeric: tabular-nums;}
.cg-verdict th {text-align: right; font-weight: 600; opacity: .6; font-size: .7rem; letter-spacing: .05em; text-transform: uppercase; padding: .2rem .4rem;}
.cg-verdict table, .cg-verdict th, .cg-verdict td {border: none !important; background: none !important; color: inherit !important;}
.cg-verdict td {text-align: right; padding: .25rem .4rem; border-top: 1px solid rgba(255,255,255,.12) !important;}
.cg-verdict th:first-child, .cg-verdict td:first-child {text-align: left; padding-left: 0;}
.cg-verdict .share {display: flex; align-items: center; gap: .4rem; margin-top: 1rem; font-size: .85rem;}
.cg-verdict .share > span {opacity: .8;}
.cg-verdict .cg-share a {border-color: rgba(255,255,255,.4); color: #fff !important;}

/* Start the tour */
.st-key-cta {border-radius: .9rem; padding: 1.1rem 1.4rem; background: linear-gradient(100deg, rgba(42,120,214,.13), rgba(27,175,122,.10)); border: 1px solid rgba(42,120,214,.3);}
.st-key-cta .cg-cta {font-size: 1.05rem; line-height: 1.5;}
.st-key-cta button {padding-top: .75rem; padding-bottom: .75rem; font-size: 1.08rem; font-weight: 700; box-shadow: 0 10px 22px -12px rgba(31,102,193,.9); transition: transform .15s ease;}
.st-key-cta button:hover {transform: translateY(-2px);}

/* Engine against brakes */
.cg-tug {margin-top: .7rem; font-size: .9rem;}
.cg-tug .bar {display: flex; align-items: center; gap: .6rem; margin: .25rem 0;}
.cg-tug .bar .nm {width: 6.2rem;}
.cg-tug .bar .tr {flex: 1; height: .8rem; border-radius: 1rem; background: rgba(128,128,128,.18); overflow: hidden;}
.cg-tug .bar .fl {height: 100%; border-radius: 1rem; animation: cg-grow .9s cubic-bezier(.2,.7,.2,1) both; transform-origin: left;}
@keyframes cg-grow {from {transform: scaleX(0);} to {transform: scaleX(1);}}
.cg-take, .cg-plain {animation: cg-rise .45s ease both;}
@keyframes cg-rise {from {opacity: 0; transform: translateY(6px);} to {opacity: 1; transform: none;}}
@media (prefers-reduced-motion: reduce) {.cg-tug .bar .fl, .cg-take, .cg-plain {animation: none;}}
.cg-tug .bar b {width: 4.2rem; text-align: right; font-variant-numeric: tabular-nums;}

/* Chapter opener */
.cg-kicker {font-size: .75rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; opacity: .78;}
.cg-h {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-size: 2.5rem; font-weight: 700; line-height: 1.1; margin: .15rem 0 .55rem; letter-spacing: -.015em;}
h4 {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-size: 1.4rem !important; letter-spacing: -.01em;}
.cg-lede {font-size: 1.14rem; line-height: 1.6; opacity: .92; max-width: 46rem; margin-bottom: .6rem;}

/* The takeaway of a chapter */
.cg-take {border-left: 5px solid #2a78d6; background: rgba(42,120,214,.07); border-radius: .7rem;
          padding: .9rem 1.2rem; margin: .5rem 0 .3rem; font-size: 1rem; line-height: 1.55; max-width: 60rem;}
.cg-take b {font-weight: 700;}
.cg-warn {border-left-color: #eb6834; background: rgba(235,104,52,.09);}

/* The one number to watch */
.cg-hero {border: 1px solid rgba(128,128,128,.25); border-left: 6px solid #2a78d6; border-radius: 14px;
          padding: .8rem 1.3rem; margin: .2rem 0 .8rem; display: flex; flex-wrap: wrap; gap: .8rem 2.5rem;
          align-items: center; background: rgba(42,120,214,.06);}
.cg-hero .cg-big {font-size: 2.6rem; font-weight: 700; line-height: 1.05; font-variant-numeric: tabular-nums;}
.cg-hero .cg-big small {font-size: 1rem; font-weight: 600; opacity: .8;}
.cg-hero .cg-verdict {font-size: 1.05rem; font-weight: 600;}
.cg-hero .cg-pace {font-size: .92rem; opacity: .85;}
.cg-hero .cg-side {flex: 1 1 320px; font-size: .9rem; line-height: 1.5;}
.cg-hero .cg-note {opacity: .75; font-size: .84rem; margin-top: .3rem;}

/* Sidebar readout */
.cg-read {font-size: .85rem; line-height: 1.7;}
.cg-read .r {display: flex; justify-content: space-between; gap: 1rem;}
.cg-read b {font-variant-numeric: tabular-nums;}

/* Sticky result strip */
[data-testid="stLayoutWrapper"]:has(> .st-key-sticky) {position: sticky; top: 3.6rem; z-index: 90;}
.st-key-sticky {background: __BG__; border: 1px solid rgba(128,128,128,.28); border-left: 4px solid #2a78d6;
                border-radius: .5rem; padding: .55rem 1rem .6rem; margin-bottom: .9rem; box-shadow: 0 6px 16px -10px rgba(0,0,0,.5);}
.cg-strip {display: flex; flex-wrap: wrap; align-items: center; gap: .25rem 1.5rem;}
.cg-strip-num {font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums;}
.cg-chip {font-size: .85rem; font-weight: 600; padding: .1rem .6rem; border-radius: 1rem; background: rgba(128,128,128,.16);}
.cg-strip-note {font-size: .85rem; opacity: .8;}

/* Scenario cards: equal height, and the button pinned to the bottom of each */
[class*="st-key-card_"] {border: 1px solid rgba(128,128,128,.25); border-radius: .8rem; padding: 1.1rem 1.15rem 1rem;
                         height: 100%; display: flex; flex-direction: column; background: rgba(128,128,128,.035);
                         transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease;}
[class*="st-key-card_"]:hover {transform: translateY(-3px); box-shadow: 0 10px 24px -14px rgba(0,0,0,.45); border-color: rgba(42,120,214,.55);}
/* the column stretches, but its wrappers need telling to pass that height down to the card */
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] {height: 100%;}
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-card_"]) {height: 100%;}
[class*="st-key-card_"] > [data-testid="stElementContainer"]:first-child {flex: 1 1 auto;}
[class*="st-key-card_"] .cg-card-tag {font-size: .68rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; color: #2a78d6; min-height: 2.1em; line-height: 1.3;}
[class*="st-key-card_"] .cg-card-name {font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif; font-weight: 700; font-size: 1.22rem; margin-top: .25rem; line-height: 1.22; min-height: 2.5em;}
[class*="st-key-card_"] .cg-card-when {font-size: .8rem; opacity: .6; margin-top: .1rem;}
[class*="st-key-card_"] .cg-card-body {font-size: .9rem; opacity: .85; line-height: 1.5; margin: .45rem 0 .7rem;}
[class*="st-key-card_"] .cg-card-links {font-size: .8rem; margin-bottom: .6rem;}
.cg-odds {display: flex; align-items: flex-end; gap: 4px; height: 38px; margin-top: .2rem; padding-top: .5rem; border-top: 1px solid rgba(128,128,128,.2);}
.cg-odds i {flex: 1; border-radius: 2px 2px 0 0; display: block;}
.cg-odds i.p {background: #eb6834;} .cg-odds i.d {background: #2a78d6;} .cg-odds i.sep {flex: 0 0 8px; background: none;}
.cg-odds-key {display: flex; justify-content: space-between; font-size: .66rem; letter-spacing: .06em; text-transform: uppercase; opacity: .55; margin: .25rem 0 .7rem;}
.st-key-card_active {border-color: #2a78d6; box-shadow: 0 0 0 2px #2a78d6 inset; background: rgba(42,120,214,.07);}
/* four abreast gets cramped below ~1150px, so wrap to 2x2 and keep the titles on two lines */
@media (max-width: 1150px) {
  [data-testid="stHorizontalBlock"]:has([class*="st-key-card_"]) {flex-wrap: wrap;}
  [data-testid="stColumn"]:has([class*="st-key-card_"]) {flex: 1 1 42%; min-width: 260px;}
}

/* Quiet "try this" callout */
[class*="st-key-try_"] {background: rgba(128,128,128,.09); border-radius: .5rem; padding: .8rem 1rem .6rem;}
[class*="st-key-try_"] [data-testid="stMarkdownContainer"] {font-size: .9rem; line-height: 1.5;}

/* Focus metric */
[class*="st-key-focus_"] {border-left: 4px solid #2a78d6; padding: .1rem 0 .1rem 1rem;}
[class*="st-key-focus_"] [data-testid="stMetricValue"] {font-size: 2.1rem; font-weight: 700;}

/* Captions bound to their own slider */
.st-key-levers [data-testid="stCaptionContainer"] {margin-top: -.85rem; margin-bottom: .55rem;}

@media (max-width: 640px) {
  .cg-h {font-size: 1.7rem;}
  .cg-hero .cg-big {font-size: 2.1rem;}
  .cg-hero .cg-note {display: none;}
  [data-testid="stLayoutWrapper"]:has(> .st-key-sticky) {position: static;}
}
</style>
"""

SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def num(x, decimals: int = 3) -> str:
    """Fixed decimals for ordinary values, scientific notation once they would round to zero."""
    x = float(x)
    if x == 0 or abs(x) >= 10.0 ** -(decimals - 2):
        return f"{x:.{decimals}f}"
    mantissa, exponent = f"{x:.1e}".split("e")
    return f"{mantissa} × 10{str(int(exponent)).translate(SUPERSCRIPT)}"


def tex(x, decimals: int = 2) -> str:
    x = float(x)
    if x == 0 or abs(x) >= 10.0**-decimals:
        return f"{x:.{decimals}f}"
    mantissa, exponent = f"{x:.1e}".split("e")
    return rf"{mantissa}\!\times\!10^{{{int(exponent)}}}"


def ratio_words(ratio: float) -> str:
    if 0.95 <= ratio <= 1.05:
        return "about the same as"
    if ratio >= 1:
        return f"{ratio:,.1f}× higher than" if ratio < 100 else f"{ratio:,.0f}× higher than"
    inverse = 1 / ratio
    return f"{inverse:,.1f}× lower than" if inverse < 100 else (f"{inverse:,.0f}× lower than" if inverse < 1e6 else f"{num(ratio, 3)} of")


# ---------------------------------------------------------------- state
def defaults(name: str) -> dict:
    return {k: v for k, v in PRESETS[name].items() if k in KEYS + GROWTH_KEYS}


CHAPTER_COUNT = 11
MINUTES_EACH = 1.4
_SHARE_URL = "https%3A%2F%2Fcontrolgap.streamlit.app"
_SHARE_TEXT = "Is%20AI%20getting%20powerful%20faster%20than%20we%20are%20getting%20good%20at%20controlling%20it%3F%20An%20interactive%20tour%20of%20the%20AI%20Drake%20Equation%3A"
SHARE_LINKS = (
    '<span class="cg-share">'
    f'<a href="https://x.com/intent/post?text={_SHARE_TEXT}&url={_SHARE_URL}" target="_blank" rel="noopener" title="Share on X" aria-label="Share on X">'
    '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg></a>'
    f'<a href="https://www.linkedin.com/sharing/share-offsite/?url={_SHARE_URL}" target="_blank" rel="noopener" title="Share on LinkedIn" aria-label="Share on LinkedIn">'
    '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13M7.12 20.45H3.56V9h3.56zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0"/></svg></a>'
    "</span>"
)
def share_buttons(text: str) -> str:
    """X and LinkedIn links that carry this text and the app's address."""
    from urllib.parse import quote

    x = SHARE_LINKS.split('href="')[1].split('"')[0]
    return SHARE_LINKS.replace(x, f"https://x.com/intent/post?text={quote(text)}&url={_SHARE_URL}")


TOUR_PARTS = {"Understand": (1, 5), "Evidence": (6, 6), "Act": (7, 8), "Measure": (9, 10), "Play": (11, 11)}
CHAPTER_TITLES = ("Start here", "The chain", "The missing number", "The layers", "The race", "What nearly happened",
                  "Where effort pays", "What if", "The control gap", "How much we know", "Your turn")  # fmt: skip
CHAPTER_KEYS = ("start", "chain", "lambda0", "layers", "race", "precursors", "levers", "whatif", "gap", "uncertainty", "challenge")


def share_link() -> str:
    """The current scenario, packed into a URL, so a configured tour can be sent to someone."""
    import base64
    import json

    preset = PRESETS[st.session_state.preset]
    changed = {k: v for k, v in P().items() if k in preset and v != preset[k]}
    token = base64.urlsafe_b64encode(json.dumps(changed, separators=(",", ":")).encode()).decode().rstrip("=")
    url = (getattr(st.context, "url", None) or "https://controlgap.streamlit.app").split("?")[0]
    parts = url.split("/")
    base = "/".join(parts[:3]) if len(parts) > 3 else url  # the root, not whichever chapter you are on
    return f"{base}?scenario={quote(st.session_state.preset)}" + (f"&tweak={token}" if changed else "")


def _restore_from_link():
    """A ?scenario=...&tweak=... link sets the tour up the way it was sent."""
    import base64
    import json

    params = st.query_params
    name = params.get("scenario")
    stamp = f"{name}{params.get('tweak', '')}"
    if not name or name not in PRESETS or st.session_state.get("link_loaded") == stamp:
        return
    load_preset(name)
    token = params.get("tweak")
    if token:
        try:
            padded = token + "=" * (-len(token) % 4)
            for key, value in json.loads(base64.urlsafe_b64decode(padded)).items():
                if key in KEYS + GROWTH_KEYS:
                    st.session_state.P[key] = value
        except Exception:  # a mangled link should never break the app
            pass
    st.session_state["link_loaded"] = stamp


def init():
    st.session_state.setdefault("preset", FIRST)
    if st.session_state.preset not in PRESETS:  # a link or an older session
        st.session_state.preset = FIRST
    base = defaults(st.session_state.preset)
    store = st.session_state.setdefault("P", dict(base))
    for key, value in base.items():  # top up anything a stale session is missing
        store.setdefault(key, value)
    _restore_from_link()
    st.session_state.setdefault("seen_intro", False)
    st.session_state.setdefault("gated", False)
    st.session_state.setdefault("C0", 0.5)
    st.session_state.setdefault("k", 15.0)


def load_preset(name: str):
    st.session_state.preset = name
    st.session_state.P = defaults(name)
    for key in list(st.session_state):  # let every slider re-seed from the store
        if key.startswith("w_"):
            del st.session_state[key]


def P() -> dict:
    return st.session_state.P


def slider(key: str, label: str, lo, hi, step, where=None, **kw):
    """A slider backed by the parameter store rather than by its own widget key."""
    store = P()
    value = where.slider(label, lo, hi, store[key], step, key=f"w_{key}", **kw) if where else st.slider(label, lo, hi, store[key], step, key=f"w_{key}", **kw)
    store[key] = value
    return value


def scenario(**override) -> cg.Scenario:
    """The current scenario. Any field can be overridden, by a number or a time series."""
    v = {**P(), **override}
    g = v.get("g", 0.0)
    return cg.Scenario(
        "current", C=v["C"], A=v["A"], O=v["O"], X=v["X"], M=v["M"], effectiveness=(v["e0"], v["e1"], v["e2"]),
        rho=v["rho"], p_I=cg.irreversibility(v["r_esc"], tau_rec=v["tau"]), nu=v.get("nu", 1.0),
        coupling=cg.Coupling(A=g, O=g, X=g, e=g, rho=g),
        gates={"C": cg.Gate(st.session_state.C0, st.session_state.k)} if st.session_state.gated else None,
    )  # fmt: skip


def rate(sc: cg.Scenario) -> float:
    """Hazard up to the unknown constant: episode volume times the combined factor."""
    return float(sc.nu * sc.factor)


def flat() -> dict:
    """The level parameters as a plain dict, for controlgap.levers."""
    return {k: P()[k] for k in KEYS if k != "g"} | {"g": P()["g"], "nu": 1.0}


def paths(horizon: int | None = None):
    """Every scenario term as a time series over the horizon, before capability coupling."""
    store = P()
    horizon = int(horizon if horizon is not None else store["horizon"])
    t = np.arange(horizon + 1)
    series = {k: np.minimum(store[k] * (1 + store[f"g{k}"] / 100) ** t, 1.0) for k in "CAOXM"}
    series["nu"] = (1 + store["gnu"] / 100) ** t
    series |= {f"e{i}": np.clip(store[f"e{i}"] + store[f"de{i}"] / 100 * t, 0.0, 0.99) for i in range(3)}
    series["rho"] = np.clip(store["rho"] + store["drho"] / 100 * t, 0.0, 1.0)
    series["tau"] = store["tau"] * (1 + store["dtau"] / 100) ** t
    return t, series


def layer_paths(horizon: int | None = None) -> list[tuple[np.ndarray, np.ndarray]]:
    """Each layer's path as set by its slider, and as it stands once capability has eroded it (§6.7).

    The first is what a test against a fixed challenger would measure. The
    second is what the hazard uses.
    """
    _, series = paths(horizon)
    sc = scenario(**series)
    return list(zip(sc.effectiveness, sc.effective_layers))


def trend(horizon: int | None = None):
    """The scenario's path over the horizon, its CGI, the slope and the growth of K and Γ."""
    t, series = paths(horizon)
    horizon = len(t) - 1
    parts = cg.cgi_contributions(scenario(**series))
    total = sum(parts.values())
    K = sum(parts[k] for k in ("nu", "C", "A", "O", "X", "M"))
    gamma = -(parts["V"] + parts["p_I"])
    slope = cg.cgi_slope(t, total)
    return t, parts, total, slope, float(np.expm1(K[-1] / horizon)), float(np.expm1(gamma[-1] / horizon))


# ---------------------------------------------------------------- pieces
def live(name: str, cfg: dict, height: int, **swap):
    """A three.js scene from app/<name>.html, running on the numbers it is given.

    The scenes are not decoration: each one draws with exactly the probabilities
    the page's sliders set, so what moves is the same arithmetic the charts show.
    """
    import json
    from pathlib import Path

    import streamlit.components.v1 as components

    html = (Path(__file__).parent / f"{name}.html").read_text().replace("__CFG__", json.dumps(cfg))
    for key, value in swap.items():
        html = html.replace(f"__{key}__", str(value))
    components.html(html, height=height)


def cover(height: int = 560):
    """The first page's cover: every dot is one use, passing the five links and then the three layers."""
    s = scenario()
    eff, layers = s.effective, [float(v) for v in s.effective_layers]
    cfg = {
        "power": [{"name": n, "v": float(eff[k])} for k, n in zip("CAOXM", ("Capable", "Access", "Autonomy", "Reach", "Trigger"))],
        "layers": [{"name": n, "v": v} for n, v in zip(("Notice", "Step in", "Contain"), layers)],
        "rho": float(s.effective_rho),
        "pI": float(s.p_I),
        "rate": 70,
        "story": PRESETS[st.session_state.preset]["short"],
    }
    live("cover", cfg, height, LOOK="0.36")


def opener(kicker: str, heading: str, lede: str, section: str = "", plain: tuple[str, str] | None = None, bare: bool = False):
    st.session_state["current_chapter"] = f"{kicker} — {heading}"
    number = kicker.split(" of ")[0].replace("Chapter", "").strip()
    st.session_state["chapter_number"] = int(number) if number.isdigit() else 0
    if number.isdigit():
        st.session_state.setdefault("visited", set()).add(int(number))
    st.session_state["chapter_section"] = section
    steps = ""
    if number.isdigit():
        n, seen = int(number), st.session_state.get("visited", set())
        groups = []
        for name, (lo, hi) in TOUR_PARTS.items():
            segs = "".join(
                f'<span class="d {"now" if i == n else "done" if i in seen else ""}" title="Step {i}: {CHAPTER_TITLES[i - 1]}"></span>' for i in range(lo, hi + 1)
            )
            groups.append(f'<div class="g{" here" if lo <= n <= hi else ""}"><div class="gl">{name}</div><div class="gs">{segs}</div></div>')
        left = max(1, round((CHAPTER_COUNT - n) * MINUTES_EACH))
        where = f"<b>Step {n} of {CHAPTER_COUNT}</b> · {CHAPTER_TITLES[n - 1]}" + (f" · about {left} min left" if n < CHAPTER_COUNT else " · the last one")
        steps = f'<div class="cg-steps"><div class="track">{"".join(groups)}</div><div class="lab">{where}{SHARE_LINKS}</div></div>'
    if bare:  # the first page brings its own cover
        st.markdown(steps, unsafe_allow_html=True)
        return
    part = kicker.split("·")[-1].strip() if "·" in kicker else ""
    st.markdown(
        f'{steps}<div class="cg-kicker">{part}</div><div class="cg-h">{heading}</div><div class="cg-lede">{lede}</div>',
        unsafe_allow_html=True,
    )
    if plain:
        st.markdown(
            f'<div class="cg-plain"><div class="tag">In plain words</div><div class="tx">{plain[1]}</div></div>',
            unsafe_allow_html=True,
        )


def quiz(key: str, question: str, options: list[str], answer: int, explain: str):
    """Guess before you look. Committing to an answer first is what makes the result land."""
    box = st.container(key=f"quiz_{key}")
    box.markdown(f'<div class="cg-kicker">Before you look · a quick guess</div><div class="cg-q">{question}</div>', unsafe_allow_html=True)
    picked = box.radio(question, options, index=None, key=f"q_{key}", horizontal=True, label_visibility="collapsed")
    if picked is None:
        box.caption("Pick one to see the answer.")
        return
    right = options.index(picked) == answer
    st.session_state.setdefault("guesses", {})[key] = right
    box.markdown(
        f'<div class="{"cg-right" if right else "cg-wrong"}"><b>{"Right." if right else f"Not quite. It is: {options[answer].lower()}."}</b> {explain}</div>',
        unsafe_allow_html=True,
    )


def maths(label: str = "Show the maths"):
    """Where formulas and paper references go, so the page reads without them."""
    section = st.session_state.get("chapter_section", "")
    box = st.expander(label)
    if section:
        box.caption(f"In the paper: {section}")
    return box


def takeaway(text: str, warn: bool = False):
    st.markdown(f'<div class="cg-take{" cg-warn" if warn else ""}">{text}</div>', unsafe_allow_html=True)


def try_this(section: str, items: list[str], where=None):
    box = (where or st).container(key=f"try_{abs(hash(section)) % 10**8}")
    box.markdown("**Try this**\n" + "\n".join(f"- {t}" for t in items))


def focus(name: str, where=None):
    box = (where or st).container(key=f"focus_{name}")
    box.markdown('<div class="cg-kicker">Number to watch</div>', unsafe_allow_html=True)
    return box


def verdict_of(slope: float) -> tuple[str, str]:
    """The verdict always names the thing it depends on: these growth rates, which the reader set."""
    if slope > 0.005:
        return "▲ On these growth rates, AI's power is outrunning control", f"At this pace the risk would double about every {np.log(2) / slope:.0f} years."
    if slope < -0.005:
        return "▼ On these growth rates, control is catching up", f"At this pace the risk would halve about every {np.log(2) / -slope:.0f} years."
    return "■ On these growth rates, the two sides are in balance", ""


def hero(slope: float, k_growth: float, gamma_growth: float, horizon: int):
    growth = cg.hazard_growth(slope)
    verdict, pace = verdict_of(slope)
    level = rate(scenario()) / rate(shipped())
    if level < 0.01 and slope > 0.005:
        verdict += ", from a very low base"
    top = max(abs(k_growth), abs(gamma_growth), 0.01)
    width = lambda g: max(3, round(abs(g) / top * 100))  # noqa: E731
    st.markdown(
        f"""<div class="cg-hero">
<div><div class="cg-kicker">The number to watch · is risk rising or falling?</div>
<div class="cg-big">{growth:+.0%} <small>a year · change in risk since 2026</small></div>
<div class="cg-verdict">{verdict}</div><div class="cg-pace">{pace}</div></div>
<div class="cg-side"><b>Engine against brakes</b>, over {horizon} years from 2026.
<div class="cg-tug">
<div class="bar"><span class="nm">AI's power</span><span class="tr"><span class="fl" style="display:block;width:{width(k_growth)}%;background:#eb6834"></span></span><b>{k_growth:+.0%}/yr</b></div>
<div class="bar"><span class="nm">Our control</span><span class="tr"><span class="fl" style="display:block;width:{width(gamma_growth)}%;background:#2a78d6"></span></span><b>{gamma_growth:+.0%}/yr</b></div>
</div>
<div class="cg-note">A rate of change, not a probability and not a forecast. Your settings put the risk today <b>{ratio_words(level)}</b>
this scenario as it ships. A tiny risk can grow fast, and a large one can shrink.</div></div>
</div>""",
        unsafe_allow_html=True,
    )


def shipped() -> cg.Scenario:
    """The current preset at its shipped values, as a reference point for the level."""
    preset = PRESETS[st.session_state.preset]
    return scenario(**{k: preset[k] for k in KEYS})


def strip(number: str, label: str, chip: str, note: str, where=None):
    (where or st).markdown(
        f'<div class="cg-strip"><div><div class="cg-kicker">Number to watch</div><div>{label}</div></div>'
        f'<div class="cg-strip-num">{number}</div><div class="cg-chip">{chip}</div><div class="cg-strip-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def next_chapter(label: str, page):
    st.write("")
    st.divider()
    back, _, right = st.columns([2, 3, 3])
    n = st.session_state.get("chapter_number", 0)
    if n >= 2 and back.button("←  Back", key="back_chapter", width="stretch"):
        st.switch_page(st.session_state["pages"][CHAPTER_KEYS[n - 2]])
    if right.button(f"Next: {label.split('·')[-1].strip()}  →", type="primary", width="stretch", key="next_chapter"):
        st.switch_page(page)


def legend(domain, range_):
    return alt.Color("k:N", scale=alt.Scale(domain=domain, range=range_), legend=alt.Legend(orient="top", title=None, labelLimit=0))


def label_colour() -> str:
    return "#e7e5e0" if getattr(getattr(st.context, "theme", None), "type", "light") == "dark" else "#1f2328"


def bars(df: pd.DataFrame, x: str, y: str, colour: str, domain, range_, fmt: str = "+.1f", step: int = 28):
    return (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=4, height=16)
        .encode(
            x=alt.X(f"{x}:Q"),
            y=alt.Y(f"{y}:N", sort="-x", title=None, axis=alt.Axis(labelLimit=280)),
            color=alt.Color(f"{colour}:N", scale=alt.Scale(domain=domain, range=range_), legend=alt.Legend(orient="top", title=None, labelLimit=0)),
            tooltip=[y, colour, alt.Tooltip(f"{x}:Q", format=fmt)],
        )
        .properties(height=alt.Step(step))
    )


# ---------------------------------------------------------------- feedback
def issue_url(title: str, body: str, labels: str = "feedback") -> str:
    """A pre-filled 'new issue' link.

    Deliberately not an API call: a public app must never carry a write token,
    and a link means the visitor files under their own account, with their own
    rate limits and their own name on it.
    """
    from urllib.parse import quote

    return f"{REPO}/issues/new?title={quote(title)}&body={quote(body)}&labels={quote(labels)}"


INCIDENT_BODY = """**The event**

<!-- one paragraph, in your own words -->

**Source** (required: a published report, not a social-media post)

<!-- URL -->

**Where it sits on the precursor ladder (paper 9.1)**

- [ ] 1 - a dangerous capability shown in the lab
- [ ] 2 - a safeguard bypassed in testing
- [ ] 3 - an incident in deployment
- [ ] 4 - a near-miss stopped by a late layer

**Which layers did it get past, and what stopped it?**

<!-- detection / intervention / containment -->

**Which part of the model is it evidence about?**

<!-- e.g. the common-mode rate, the trigger, the recovery clock -->
"""


def state_block() -> str:
    """The current settings, as a fenced block, so a report is reproducible."""
    store = P()
    values = "\n".join(f"{k} = {store[k]}" for k in KEYS + GROWTH_KEYS if k in store)
    return f"Scenario: {st.session_state.preset}\n\n```\n{values}\n```"


INCIDENT_ISSUE = ""  # set below, once issue_url is defined


def feedback_links(where=None) -> None:
    w = where or st
    page = getattr(st.context, "url", "") or ""
    body = (
        "**What I was looking at**\n\n"
        f"Chapter: {st.session_state.get('current_chapter', 'unknown')}\n\n"
        f"{state_block()}\n\n"
        "**What I think is wrong, missing or unclear**\n\n<!-- over to you -->\n"
    )
    w.link_button("Report a problem", issue_url("[app] ", body, "feedback,app"), width="stretch", icon=":material/bug_report:")
    w.link_button("Argue with the model", issue_url("[model] ", f"**Which assumption, and why it is wrong**\n\n<!-- over to you -->\n\n{state_block()}", "feedback,model"), width="stretch", icon=":material/forum:")


# ---------------------------------------------------------------- sidebar
def sidebar_readout() -> None:
    sb = st.sidebar
    sb.divider()
    preset = PRESETS[st.session_state.preset]
    sb.markdown(f"**{preset['icon']} {st.session_state.preset}**")
    if st.session_state.get("chapter_number") == 1:  # not a prefix test: "Chapter 11" starts with "Chapter 1"
        sb.caption(preset["about"])
        sb.caption("Your running numbers appear here from chapter 2 onwards, and follow you through the tour.")
    else:
        s = scenario()
        level = rate(s) / rate(shipped())
        rows = [
            f'<div class="r"><span>Risk vs. where you started</span><b>{ratio_words(level).replace(" than", "").replace("about the same as", "same")}</b></div>',
            f'<div class="r" title="The chain multiplied by what slips past the defences and cannot be undone. Not a probability."><span style="opacity:.7">Chain \u00d7 defences</span><b style="opacity:.7">{num(s.factor, 5)}</b></div>',
        ]
        # the trend depends on growth rates the reader has not seen yet, so it waits for chapter 9
        met_the_trend = 9 in st.session_state.get("visited", set())
        if met_the_trend:
            _, _, _, slope, _, _ = trend()
            rows.append(f'<div class="r"><span>Risk trend</span><b>{cg.hazard_growth(slope):+.0%}/yr</b></div>')
        sb.markdown(f'<div class="cg-read">{"".join(rows)}</div>', unsafe_allow_html=True)
        if met_the_trend:
            sb.caption(verdict_of(slope)[0])

    changed = [NAMES.get(k, k) for k in KEYS + GROWTH_KEYS if k in preset and P().get(k) != preset[k]]
    if changed:
        sb.caption("Changed from the scenario: " + ", ".join(changed) + ". These follow you into every chapter.")
    label = f"Reset {len(changed)} change{'' if len(changed) == 1 else 's'}" if changed else "Reset this scenario"
    # a stable key: without one the changing label changes the widget id, and clicks are lost
    if sb.button(label, key="reset_scenario", width="stretch", icon=":material/restart_alt:"):
        load_preset(st.session_state.preset)
        st.rerun()
    with sb.expander("Switch scenario"):
        for name, item in PRESETS.items():
            st.button(
                f"{item['icon']}  {name}",
                key=f"sw_{name}",
                width="stretch",
                disabled=name == st.session_state.preset,
                on_click=load_preset,
                args=(name,),
            )
    read = len(st.session_state.get("visited", set()))
    sb.divider()
    guesses = st.session_state.get("guesses", {})
    if guesses:
        sb.caption(f"Guesses so far: {sum(guesses.values())} of {len(guesses)} right")
    with sb.popover("What the words mean", width="stretch", icon=":material/menu_book:"):
        st.caption("Plain word first, then what the paper calls it.")
        for word, paper, meaning in GLOSSARY:
            st.markdown(f"**{word}** · *{paper}*  \n{meaning}")
    sb.markdown(f"**{read} of {CHAPTER_COUNT} chapters read**")
    sb.progress(read / CHAPTER_COUNT)
    if read < CHAPTER_COUNT:
        sb.caption(f"About {max(1, round((CHAPTER_COUNT - read) * MINUTES_EACH))} minutes left.")
    with sb.popover("Share this scenario", width="stretch", icon=":material/link:"):
        st.caption("Opens with your scenario, and any changes you have made already applied.")
        st.code(share_link(), language=None, wrap_lines=True)

    sb.divider()
    with sb.expander("Tell us we're wrong"):
        st.caption("Opens a pre-filled issue on GitHub under your own account. Your current settings travel with it.")
        feedback_links()
    sb.caption(f"[Paper]({PAPER}) · [Code]({REPO}) · Code MIT, paper CC BY 4.0. All values illustrative.")


INCIDENT_ISSUE = issue_url("[precursor] ", INCIDENT_BODY, "precursor,data")
