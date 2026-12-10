"""The chapters of the ControlGap app. Each one teaches a single idea and carries its own controls."""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import controlgap as cg
from controlgap import precursors as cg_precursors
from controlgap.levers import GROUPS, LEVERS, apply_levers
from controlgap.mc import MCConfig, beta_params, simulate, spread_decomposition
from incidents import BY_KEY, INCIDENTS, RUNGS
from ui import (
    BASE_PRESETS,
    FIT,
    INCIDENT_ISSUE,
    KEYS,
    LAYERS,
    NAMES,
    PAPER,
    PRESETS,
    REPO,
    S1,
    S2,
    S3,
    bars,
    cover,
    flat,
    focus,
    hero,
    label_colour,
    load_preset,
    next_chapter,
    num,
    opener,
    P,
    layer_paths,
    live,
    maths,
    quiz,
    rate,
    ratio_words,
    scenario,
    slider,
    strip,
    takeaway,
    tex,
    trend,
    try_this,
)

# What a unit of effort costs on each lever. App framing, not part of the model.
COST = {
    "Frontier capability jump": 0, "Agentic deployment boom": 0, "Alignment progress": 45, "AI-powered defence": 25,
    "Compute governance and export controls": 40, "Mandatory evaluations and incident reporting": 20,
    "Critical-infrastructure integration rules": 30, "Know-your-customer and liability": 20, "Incident response capacity": 15,
    "Open weights: proliferation": 0, "Open weights: defensive ecosystem": 15,
}  # fmt: skip
BUDGET = 100
# Chapter 8 arrives with something already on: a blank form teaches nothing, and these two
# pull in opposite directions, which is the chapter's whole point.
OPENING_MIX = {"Mandatory evaluations and incident reporting": 50, "Open weights: proliferation": 50}


def go(name: str):
    return st.session_state["pages"][name]



def _pick_incident(key: str):
    st.session_state["incident"] = key


def _start_from_incident(key: str):
    """Selecting an event sets it as your scenario, exactly like the scenario cards."""
    _pick_incident(key)
    load_preset(BY_KEY[key].scenario_name)


def incident_cards(on_start: bool = False):
    """The precursor events as cards, in the same language as the scenario cards."""
    selected = st.session_state.get("incident", INCIDENTS[0].key)
    for col, incident in zip(st.columns(len(INCIDENTS), gap="medium"), INCIDENTS):
        active = incident.key == selected and not on_start
        with col.container(key=f"card_{'active' if active else incident.key}"):
            teaser = incident.summary.split(". ")[0] + "."
            links = " \u00b7 ".join(f'<a href="{url}" target="_blank">{name}</a>' for name, url in incident.sources)  # kept out of the f-string: 3.10 forbids backslashes there
            st.markdown(
                f'<div class="cg-card-tag">{RUNGS[incident.rung]}</div>'
                f'<div class="cg-card-name">{incident.title}</div>'
                f'<div class="cg-card-when">{incident.when}</div>'
                f'<div class="cg-card-body">{teaser}</div><div class="cg-card-links">{links}</div>',
                unsafe_allow_html=True,
            )
            if on_start:
                chosen = st.session_state.preset == incident.scenario_name
                st.button(
                    "Following" if chosen else "Follow this one",
                    key=f"start_{incident.key}",
                    width="stretch",
                    type="primary" if chosen else "secondary",
                    disabled=chosen,
                    on_click=_start_from_incident,
                    args=(incident.key,),
                )
            else:
                st.button(
                    "Showing" if active else "Examine",
                    key=f"pick_inc_{incident.key}",
                    width="stretch",
                    type="primary" if active else "secondary",
                    disabled=active,
                    on_click=_pick_incident,
                    args=(incident.key,),
                )


# ================================================================ 1. Start here
def start():
    opener("Chapter 1 of 11", "Start here", "", bare=True)
    cover()
    st.write("")
    st.markdown("#### Pick a story. The animation above follows it")
    st.caption("Each story sets different odds at every ring, and the starting numbers for the rest of the tour. You can change your mind at any time. All values are illustrative, not measurements.")
    for col, (name, preset) in zip(st.columns(len(BASE_PRESETS), gap="medium"), BASE_PRESETS.items()):
        active = name == st.session_state.preset
        with col.container(key=f"card_active" if active else f"card_{abs(hash(name)) % 10**6}"):
            odds = "".join(f'<i class="p" style="height:{max(6, preset[k] * 100):.0f}%"></i>' for k in "CAOXM")
            odds += '<i class="sep"></i>' + "".join(f'<i class="d" style="height:{max(6, preset[k] * 100):.0f}%"></i>' for k in ("e0", "e1", "e2"))
            st.markdown(
                f'<div class="cg-card-tag">{preset["tagline"]}</div><div class="cg-card-name">{preset["short"]}</div>'
                f'<div class="cg-card-body">{preset["about"]}</div>'
                f'<div class="cg-odds" title="How open each of the five rings is, and how much each of the three defences stops">{odds}</div>'
                f'<div class="cg-odds-key"><span>five rings</span><span>three defences</span></div>',
                unsafe_allow_html=True,
            )
            st.button(
                "Following" if active else "Follow this story",
                key=f"pick_{name}",
                width="stretch",
                type="primary" if active else "secondary",
                disabled=active,
                on_click=load_preset,
                args=(name,),
            )
    st.write("")
    with st.container(key="cta"):
        left, right = st.columns([3, 2], gap="large", vertical_alignment="center")
        left.markdown(
            f'<div class="cg-cta"><b>You are following: {PRESETS[st.session_state.preset]["short"]}.</b> '
            "Eleven short steps, about fifteen minutes. Every step asks you to guess first, then lets you move things and watch.</div>",
            unsafe_allow_html=True,
        )
        if right.button("Start the tour  →", type="primary", width="stretch", key="start_tour"):
            st.switch_page(go("chain"))
    st.write("")
    st.markdown('<div class="cg-kicker" style="margin-top:1.2rem">Want the idea first? It takes a minute</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown(
        """<div class="cg-drake"><div class="story"><div class="cg-kicker">Why “Drake”?</div>
<p>In 1961 the astronomer Frank Drake wanted to know how many alien civilisations we might hear from. Nobody could count them,
so he broke the question into smaller ones and multiplied the answers. Astronomers have spent sixty years hoping the result is a big number.</p>
<p><b>This is his equation pointed the other way.</b> The same chain of smaller questions, about a different intelligence,
and this time everyone is hoping the result is small. Drake was listening for a mind that is not ours. We are building one.</p></div>
<div class="eqs"><div class="who">Drake, 1961 <span>· he hoped the answer was large</span></div><div class="cg-eq drake"><div class="t out"><div class="s">N</div><div class="c">civilisations we could hear from</div></div><div class="op">=</div><div class="t "><div class="s">R<sub>*</sub></div><div class="c">stars born each year</div></div><div class="op">×</div><div class="t "><div class="s">f<sub>p</sub></div><div class="c">that have planets</div></div><div class="op">×</div><div class="t "><div class="s">n<sub>e</sub></div><div class="c">planets fit for life</div></div><div class="op">×</div><div class="t "><div class="s">f<sub>l</sub></div><div class="c">where life starts</div></div><div class="op">×</div><div class="t "><div class="s">f<sub>i</sub></div><div class="c">where it turns intelligent</div></div><div class="op">×</div><div class="t "><div class="s">f<sub>c</sub></div><div class="c">that send a signal</div></div><div class="op">×</div><div class="t "><div class="s">L</div><div class="c">years they keep sending</div></div></div><div class="who">This tour <span>· we hope the answer is small</span></div><div class="cg-eq ours"><div class="t out"><div class="s">Risk</div><div class="c">of something we cannot undo</div></div><div class="op">=</div><div class="t p"><div class="s">Usage</div><div class="c">how often AI is put to use</div></div><div class="op">×</div><div class="t p"><div class="s">Capable</div><div class="c">can it do this at all</div></div><div class="op">×</div><div class="t p"><div class="s">Access</div><div class="c">who can get hold of it</div></div><div class="op">×</div><div class="t p"><div class="s">Autonomy</div><div class="c">can it act unwatched</div></div><div class="op">×</div><div class="t p"><div class="s">Reach</div><div class="c">what it is connected to</div></div><div class="op">×</div><div class="t p"><div class="s">Trigger</div><div class="c">does anyone try</div></div><div class="op">×</div><div class="t d"><div class="s">Slips past</div><div class="c">the defences miss it</div></div><div class="op">×</div><div class="t d"><div class="s">Too late</div><div class="c">it spreads before we fix it</div></div></div><div class="hope">He wanted the phone to ring. We would rather it did not.</div></div></div>""",
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="medium")
    left.markdown(
        """<div class="cg-side-card cg-push"><h4>What gives AI real-world power</h4>
<div class="row">Is it <b>capable</b> enough?</div>
<div class="row">Who can get <b>access</b> to it?</div>
<div class="row">Can it <b>act</b> without being watched?</div>
<div class="row">What can it <b>reach</b>?</div>
<div class="row">Would anyone, or anything, <b>try</b>?</div></div>""",
        unsafe_allow_html=True,
    )
    right.markdown(
        """<div class="cg-side-card cg-hold"><h4>What holds it back</h4>
<div class="row">Do we <b>notice</b>?</div>
<div class="row">Can we <b>step in</b>?</div>
<div class="row">Can we <b>contain</b> it?</div>
<div class="row">Do our defences share a <b>blind spot</b>?</div>
<div class="row">How fast do we <b>recover</b>?</div></div>""",
        unsafe_allow_html=True,
    )
    takeaway(
        "<b>A capable AI is not automatically a dangerous one.</b> For a catastrophe, everything on the left has to be present "
        "<i>and</i> everything on the right has to fail, at the same time. The tour takes them one at a time."
    )

    st.write("")
    st.write("")
    st.markdown("#### Or follow something that actually happened")
    st.caption(
        "Three real, cited events. Choosing one sets your scenario from that event and you carry it through the tour, just like the "
        "four above. Chapter 6 comes back to them and scores how close each one came."
    )
    incident_cards(on_start=True)
    chosen = next((i for i in INCIDENTS if i.scenario_name == st.session_state.preset), None)
    if chosen:
        st.write("")
        with st.container(border=True):
            st.markdown(f"##### You are carrying: {chosen.title}")
            st.caption(f"{chosen.when} · rung {chosen.rung} of the precursor ladder: {RUNGS[chosen.rung]}")
            left, right = st.columns([3, 2], gap="large")
            left.markdown(chosen.summary)
            left.markdown("Sources: " + " · ".join(f"[{name}]({url})" for name, url in chosen.sources))
            right.markdown(f"**Why these starting values**\n\n{chosen.scenario_why}")
            right.markdown(" ".join(f"`{t}`" for t in chosen.tags))
            if right.button("See how close it came \u2192", width="stretch"):
                st.switch_page(go("precursors"))
    next_chapter("Chapter 2 · The chain", go("chain"))


# ================================================================ 2. The chain
def chain():
    opener(
        "Chapter 2 of 11 · Understand",
        "Everything has to line up",
        "Five things decide how much real-world power an AI system has. All five are needed, so the weakest one sets the limit.",
        "§5 The causal chain, §6.1 Two kinds of quantity",
        plain=("🔗", "Think of a burglary. It takes a skilled burglar, an unlocked door, nobody watching, something worth stealing, "
                     "and the decision to go through with it. Take away any one and nothing happens. AI risk has the same shape."),
    )
    quiz("chain", "Five things each have a 50% chance of being in place. How often are all five in place at once?",
         ["About half the time", "About 1 time in 10", "About 1 time in 32"], 2,
         "Half of a half of a half of a half of a half is 3%. That is why catastrophes are rare. It is also why they can stop being rare quickly: nudge every link up a little and the product jumps.")
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("**The five links.** 0 is none, 1 is the most there could be.")
        slider("C", "Capability", 0.01, 1.0, 0.01, help="How much of what this scenario needs can the AI already do? The paper calls this C.")
        slider("A", "Access", 0.01, 1.0, 0.01, help="How many people or systems can get hold of that capability? Releasing a model's weights pushes this up; gating it behind an API pushes it down. The paper calls this A.")
        slider("O", "Autonomy", 0.01, 1.0, 0.01, help="Can it act by itself? Tools, permissions, long unsupervised runs. The paper calls this agency, O.")
        slider("X", "Reach", 0.01, 1.0, 0.01, help="What is it connected to? Money, cloud systems, factories, labs. The paper calls this exposure, X.")
        slider("M", "Trigger", 0.01, 1.0, 0.01, help="Does the chain actually start? Someone tries, the system tries, or somebody acts on a confident mistake. 1 is the worst case, and this is where alignment work shows up. The paper calls this M.")
        with st.expander("Advanced: a capable AI helps itself"):
            slider("g", "Coupling", 0.0, 1.0, 0.05, help="A capable system can get access, autonomy and reach for itself, and dodge oversight. 0 means the five links move independently. The paper calls this g (§6.7).")
            st.session_state.gated = st.checkbox(
                "Treat capability as a cliff, not a slope", value=st.session_state.gated,
                help="Some dangerous tasks may be impossible below a capability level and routine above it. The paper's Specification II (§6.5).")  # fmt: skip
            if st.session_state.gated:
                st.session_state.C0 = st.slider("Where the cliff is", 0.05, 0.95, st.session_state.C0, 0.05)
                st.session_state.k = st.slider("How steep", 1.0, 40.0, st.session_state.k, 1.0)

    s = scenario()
    eff = s.effective
    with right:
        live("cover", {"power": [{"name": n, "v": float(eff[k])} for k, n in zip("CAOXM", ("Capable", "Access", "Autonomy", "Reach", "Trigger"))],
                       "layers": [], "rho": 0.0, "rate": 60, "bare": True}, 250, LOOK="0.06")
        st.caption("Live, on your five sliders. Each ring lets through the share you set. Red dots got through all five.")
        st.markdown("**The same thing as a chart: how many uses are still on the dangerous path?**")
        stages = [("Every use", 1.0)] + [(NAMES[k], float(cg.index_factor(k, eff[k], s.theta, s.gates))) for k in "CAOXM"]
        df = pd.DataFrame(stages, columns=["Stage", "Factor"])
        df["Remaining"] = df["Factor"].cumprod()
        base = alt.Chart(df).encode(
            y=alt.Y("Stage:N", sort=list(df["Stage"]), title=None, axis=alt.Axis(labelLimit=200)),
            x=alt.X("Remaining:Q", scale=alt.Scale(type="log"), title="Share still on the path",
                    axis=alt.Axis(values=[10.0**-k for k in range(0, 13)], format="~%", orient="top")),
            tooltip=["Stage", alt.Tooltip("Factor:Q", format=".3f"), alt.Tooltip("Remaining:Q", format=".2e")])  # fmt: skip
        text = base.mark_text(align="right", dx=-10, color=label_colour()).encode(text=alt.Text("Remaining:Q", format=".2~%"))
        st.altair_chart((base.mark_line(color=S1, strokeWidth=2) + base.mark_point(color=S1, filled=True, size=90, opacity=1) + text).properties(autosize=FIT, height=alt.Step(30)), width="stretch")

        lined_up = float(s.indices) * 1000
        focus("chain", right).metric("Out of 1,000 uses, everything lines up in", f"about {lined_up:.0f}" if lined_up >= 1 else "fewer than 1",
                                     help="The five links multiplied together. This is before any defence gets a say.")  # fmt: skip
    with maths():
        st.latex(r"\text{chain} \;=\; " + r" \times ".join(rf"\underbrace{{{tex(eff[k])}}}_{{{k}}}" for k in "CAOXM") + rf" \;=\; {tex(s.indices, 4)}")
        st.caption("C capability, A access, O agency (autonomy), X exposure (reach), M trigger. They multiply, so any one at zero ends the chain.")
    takeaway(
        "<b>All five are needed, and that cuts both ways.</b> It is why catastrophe is rare: five things must coincide. "
        "It is also why the picture is uncomfortable: every one of the five is trending upwards at once, and they are not independent. "
        "A more capable system gets its own access, its own autonomy and its own reach."
    )
    try_this("chain", [
        "Drag **Trigger** down to 0.01. The risk nearly vanishes: that is what alignment work, or a habit of checking the output, buys.",
        "Put **Capability** at 0.9, then open *Advanced* and set coupling to 0.5. Watch the other links climb without you touching them.",
        "Set any single slider to its minimum. One near-zero link ends the chain.",
    ])  # fmt: skip
    next_chapter("Chapter 3 · The number nobody has", go("lambda0"))


# ================================================================ 3. The missing number
def lambda0():
    opener(
        "Chapter 3 of 11 · Understand",
        "The number nobody has",
        "You now have a chain. To turn it into a probability you need one more thing: how often a catastrophe would happen "
        "if every link were at its maximum and nothing stopped it. Nobody knows, because it has never happened.",
        "§12 An illustrative calibration",
        plain=("🎲", "You know how the dice are loaded. You do not know how often they are thrown. Without that, any "
                     "“chance of catastrophe” is mostly a guess about the throwing, dressed up as a fact about the dice."),
    )
    quiz("lambda0", "Two honest experts agree on everything about the AI and the defences. How far apart can their “probability of doom” still be?",
         ["Within a factor of 2", "About 10 times", "Nearly 1,000 times"], 2,
         "With the paper's numbers the answer runs from 0.04% to 33%, depending only on the one rate nobody has measured. See it below.")
    s = scenario()
    T = st.slider("Looking how many years ahead?", 1, 50, 10)
    st.markdown("**Same AI, same defences. Three reasonable guesses for the missing number.**")
    priors = [
        (0.1, "An attempt worth worrying about arises about once a decade."),
        (1.0, "About once a year."),
        (10.0, "Ten a year. The world is full of attempts."),
    ]
    for col, (lam, gloss) in zip(st.columns(3, gap="large"), priors):
        with col:
            st.caption(gloss)
            st.metric(f"Chance of catastrophe · guess {lam:g} a year", f"{float(s.probability(lam, T)):.2%}", label_visibility="visible",
                      help="The guess is the paper's baseline rate λ₀: catastrophes per year if every link were at maximum and nothing stopped them.")  # fmt: skip
    takeaway(
        "<b>Nothing about the world changed between those three columns.</b> The chain is identical, the defences are identical. "
        "The only thing that moved is a rate nobody has ever measured, because the event has never happened. "
        "Pick whichever column you prefer. That is exactly what a published “probability of doom” does, without saying so."
    )

    st.write("")
    left, right = st.columns([1, 2], gap="large")
    with left:
        st.markdown("**Or set your own**")
        lam0 = st.select_slider("The missing number: events a year if nothing stood in the way", options=[0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30, 100], value=0.1)
        focus("p").metric(f"Chance of catastrophe within {T} years", f"{float(s.probability(lam0, T)):.2%}",
                          help="Only as good as your guess of the missing number (the paper's λ₀), which nothing pins down.")  # fmt: skip
        halve = st.radio("Now halve one thing", ["Access", "Trigger", "Recovery time", "Nothing"], index=0)

    key = {"Access": "A", "Trigger": "M", "Recovery time": "tau"}.get(halve)
    grid = np.logspace(-3, 2, 200)
    frames = [pd.DataFrame({"lambda0": grid, "P": s.probability(grid, T), "Chain": "as you set it"})]
    if key:
        halved = scenario(**{key: P()[key] / 2})
        frames.append(pd.DataFrame({"lambda0": grid, "P": halved.probability(grid, T), "Chain": f"{halve.lower()} halved"}))
    df = pd.concat(frames)
    x = alt.X("lambda0:Q", scale=alt.Scale(type="log"), axis=alt.Axis(values=[0.001, 0.01, 0.1, 1, 10, 100], format="~g"),
              title="The missing number (events a year, log scale)")  # fmt: skip
    y = alt.Y("P:Q", scale=alt.Scale(type="log", domain=[1e-6, 1], clamp=True),
              axis=alt.Axis(values=[1, 0.1, 0.01, 0.001, 1e-4, 1e-5, 1e-6], format="~%"), title=f"Chance of catastrophe in {T} years (log scale)")  # fmt: skip
    names = ["as you set it"] + ([f"{halve.lower()} halved"] if key else [])
    colour = alt.Color("Chain:N", scale=alt.Scale(domain=names, range=[S1, S3]), legend=alt.Legend(orient="top", title=None, labelLimit=0))
    lines = alt.Chart(df).mark_line(strokeWidth=2).encode(x=x, y=y, color=colour,
                                                          tooltip=["Chain", alt.Tooltip("lambda0:Q", title="λ₀", format=".3g"), alt.Tooltip("P:Q", format=".2%")])  # fmt: skip
    point = pd.DataFrame({"lambda0": [lam0], "P": [float(s.probability(lam0, T))], "Chain": ["as you set it"]})
    mark = alt.Chart(point).mark_point(size=150, filled=True, color=S1, stroke="white", strokeWidth=2, opacity=1).encode(x=x, y=y)
    right.altair_chart((lines + mark).properties(autosize=FIT, height=340), width="stretch")
    right.caption("The dot is your setting. Slide the missing number and the whole answer slides with it.")

    if key:
        takeaway(
            "<b>Two parallel lines, and they stay parallel.</b> Halving that one thing divides the <i>risk</i> by exactly the same "
            "factor wherever the missing number sits, across the whole chart. The lines close up only at the top right, where both chains are "
            "near certainty and there is no room left. <b>How big the risk is: unknowable. How much it changed: fixed.</b> That ratio is the only thing "
            "here you can measure, and the rest of the tour is about measuring it."
        )
    if abs(lam0 * T - 1) < 0.05:
        takeaway(
            f"<b>Notice the coincidence.</b> Your chain × defences is <b>{num(s.factor, 5)}</b>, and your {T}-year probability is "
            f"<b>{float(s.probability(lam0, T)):.2%}</b>. They are the same number, because λ₀ × T = 1 here. Anyone who reads a chain of "
            "factors straight off as a probability has picked λ₀T = 1 without knowing they picked anything — the paper's own first draft did.",
            warn=True,
        )
    else:
        st.caption(f"Curious? Set the missing number to {1 / T:g} and watch the probability land exactly on the chain × defences figure in the sidebar.")
    next_chapter("Chapter 4 · The layers", go("layers"))


# ================================================================ 4. The layers
def layers():
    opener(
        "Chapter 4 of 11 · Control",
        "Three good layers, one shared blind spot",
        "We notice, we step in, we contain. Three chances to stop something. The catch is what the three have in common.",
        "§6.2 Residual vulnerability with correlated failures",
        plain=("🧀", "Picture slices of Swiss cheese. Each has holes, but the holes are in different places, so stacking three stops almost "
                     "everything. Unless one hole runs straight through all three: the same password, the same monitoring tool, the same "
                     "assumption. Then the stack is only as good as that one hole."),
    )
    quiz("layers", "Three safety layers each stop 90% of what reaches them. There is also a 5% chance of a shared weakness that beats all three at once. Out of 1,000 attempts, how many get through?",
         ["1", "About 5", "About 50"], 2,
         "Without the shared weakness it would be 1 in 1,000. With it, about 51: the blind spot alone lets through 50, and making the layers stronger cannot touch it.")
    left, right = st.columns([1, 1], gap="large")
    with left:
        for i, name in enumerate(LAYERS):
            slider(f"e{i}", f"{name}: how much it stops", 0.0, 0.99, 0.01, help="The share of events reaching this layer that it stops. 0.9 means it stops nine in ten.")
        slider("rho", "Shared blind spot", 0.0, 0.5, 0.01, help="The chance that one weakness defeats every layer at once: one stolen credential, the same monitoring gap. The paper calls this the common-mode rate, ρ.")
        s = scenario()
        rho_now, layers_now = float(s.effective_rho), [float(v) for v in s.effective_layers]
        live("scene_layers", {"layers": [{"name": n, "v": v} for n, v in zip(LAYERS, layers_now)], "rho": rho_now}, 300)
        st.caption("Live, on your settings. White dots can be stopped by a layer. Orange dots travel the shared blind spot, a tunnel through all three, and no layer touches them. Red ones got through the hard way.")

    with right:
        grid = np.linspace(0, 0.99, 200)
        same = np.repeat(grid[:, None], 3, axis=1)
        names = ["if the layers had nothing in common", f"with your shared blind spot ({rho_now:.2f})"]
        df = pd.concat([pd.DataFrame({"e": grid, "V": cg.residual_vulnerability(same, r), "Layers": n}) for n, r in zip(names, (0.0, rho_now))])
        x = alt.X("e:Q", title="How much each layer stops")
        y = alt.Y("V:Q", scale=alt.Scale(type="log", domain=[1e-4, 1], clamp=True), axis=alt.Axis(values=[1, 0.1, 0.01, 0.001, 0.0001], format="~g", labelOverlap=False), title="Share that slips past everything (log scale)")
        colour = alt.Color("Layers:N", scale=alt.Scale(domain=names, range=[S1, S2]), legend=alt.Legend(orient="top", title=None, labelLimit=0))
        curves = alt.Chart(df).mark_line(strokeWidth=2).encode(x=x, y=y, color=colour, tooltip=["Layers", alt.Tooltip("e:Q", format=".2f"), alt.Tooltip("V:Q", format=".4f")])
        you = pd.DataFrame({"e": [float(np.mean(layers_now))], "V": [float(s.V)]})
        here = alt.Chart(you).mark_point(size=160, filled=True, color=S3, opacity=1).encode(x=x, y=y) + alt.Chart(you).mark_text(text="you are here", dx=12, align="left", color=label_colour()).encode(x=x, y=y)
        st.altair_chart((curves + here).properties(autosize=FIT), width="stretch")
        focus("v").metric("Out of 1,000 events, slipping past everything", f"{float(s.V) * 1000:.0f}", f"can never go below {rho_now * 1000:.0f}, the blind spot", delta_color="off", delta_arrow="off",
                          help="The paper calls this the residual vulnerability, V. Its floor is the shared blind spot, ρ.")  # fmt: skip

    takeaway(
        f"<b>Perfect layers would still leave the blind spot.</b> Right now it is <b>{rho_now / float(s.V):.0%}</b> of everything that gets "
        "through. Stronger layers still help at first, but every further point buys less, and soon it buys almost nothing. "
        "After that the thing to buy is <b>difference, not strength</b>: defences built by different people, on different tools, "
        "and monitoring that is separate from the thing it monitors.",
        warn=rho_now / float(s.V) > 0.5,
    )
    st.markdown("#### Score a near-miss, the way nuclear safety does")
    if True:  # kept indented: this is the most surprising number in the app, so it is not hidden
        a, b = st.columns([2, 3])
        passed_n = a.radio("How many layers did the event get past before something stopped it?", [0, 1, 2], index=2, horizontal=True)
        score = cg_precursors.conditional_catastrophe_probability(layers_now[:passed_n], layers_now[passed_n:], rho_now, float(s.p_I))
        naive = float(np.prod([1 - v for v in layers_now[passed_n:]]) * s.p_I)
        c, d = a.columns(2)
        c.metric("Would have completed", f"{score:.1%}")
        d.metric("Naive estimate", f"{naive:.1%}", help="Multiplying the miss rates of the layers still standing, as if they were independent.")
        b.markdown(
            "The US Nuclear Regulatory Commission has scored reactor near-misses since 1979 by asking how likely each one was "
            "to have gone all the way. It is how you calibrate an event that has never happened.\n\n"
            "**Getting past layers is evidence that a shared weakness is in play**, so the real score is higher than the naive one. "
            "That is the same shared blind spot, read backwards from an incident."
        )
    next_chapter("Chapter 5 · The race", go("race"))


# ================================================================ 5. The race
def race():
    opener(
        "Chapter 5 of 11 · Control",
        "The race you do not get to re-run",
        "Something got through. Now two clocks start: the damage spreading, and us fixing it. "
        "Whichever finishes first decides whether this is a story we tell afterwards, or something we cannot undo.",
        "§6.3 Irreversibility as a race",
        plain=("🚒", "A kitchen fire and a fire engine. If the engine arrives before the fire reaches the roof, you repaint. "
                     "If not, you rebuild. Nothing about the fire changed; only who was faster."),
    )
    quiz("race", "Damage spreads exactly as fast as we can fix it. Out of 100 incidents that get through, how many end up beyond repair?",
         ["About 10", "About 25", "About 50"], 2,
         "Equal speeds make it a coin flip. And halving the time to recover does not halve the damage: it takes you from 50 to 33.")
    left, right = st.columns([1, 1], gap="large")
    with left:
        slider("r_esc", "How fast it spreads (times per day)", 0.01, 5.0, 0.01, help="How fast an event that got through grows beyond repair. 2 means it takes about half a day.")
        slider("tau", "How long we take to fix it (days)", 0.05, 20.0, 0.05, help="Time to notice, isolate and restore.")
        s = scenario()
        p_I = float(s.p_I)
        focus("race").metric("Of 100 events that get through…", f"{p_I * 100:.0f} cannot be undone", f"we win the other {100 - p_I * 100:.0f}", delta_color="off", delta_arrow="off")
        with maths():
            st.latex(r"p_I = \frac{r_{\text{esc}}}{r_{\text{esc}} + r_{\text{rec}}} = " + f"{p_I:.2f}")
            st.caption(f"Escalation runs at {P()['r_esc']:.2f}/day; recovery at {1 / P()['tau']:.2f}/day (τ = {P()['tau']:.2f} days).")

    with right:
        live("scene_race", {"r_esc": float(P()["r_esc"]), "tau": float(P()["tau"])}, 340)
        st.caption("One hundred events that already got past every layer, replayed round after round on your two clocks. Each tile grows while the damage spreads. Blue: we got there first. Red: nobody gets to take it back.")

    takeaway(
        "<b>This is the only place where speed is the whole story.</b> Almost every other number here is about making bad things rarer. "
        "This one is about what happens when they get through anyway. "
        "Backups, drills, kill switches, blast-radius limits and circuit breakers all show up here, nowhere else."
    )
    takeaway(
        "One caveat: this treats both clocks as blind luck, which suits accidents. An adversary who waits until your "
        "response team is at its weakest breaks that assumption, and then <b>the real number is worse than the one shown</b>.",
        warn=True,
    )
    try_this("race", [
        "Cut the **time to fix it** in half. The red towers thin out: that is the whole return on incident response.",
        "Set the spread to 5 a day and the fix to 10 days. That is the shape of a biological release: almost nothing is recoverable.",
        "Try to reach a round with no red at all. You cannot count on it; you can only make red rare.",
    ])  # fmt: skip
    next_chapter("Chapter 6 · What nearly happened", go("precursors"))


# ================================================================ 6. Precursors
def precursors_chapter():
    opener(
        "Chapter 6 of 11 · Evidence",
        "Nothing has happened yet. Calibrate on what nearly did",
        "There has been no irreversible AI catastrophe, so there is nothing to count. Nuclear safety hit the same wall and found a way round: "
        "score the near-misses by how close each one came. Here are three real events, scored against the story you are following.",
        "§9.1 Identifiability and precursors",
        plain=("✈️", "Airlines did not get safe by studying crashes; there are too few. They got safe by studying near-misses: every "
                     "aborted landing and every alarm that went off. The close calls are the data."),
    )
    quiz("precursors", "Nuclear plants have had almost no meltdowns. So how do engineers put a number on meltdown risk?",
         ["They wait for more meltdowns", "They score near-misses by how close each came", "They cannot"], 1,
         "The US nuclear regulator has scored reactor near-misses this way since 1979. It is the only honest way to learn about something that has not happened yet.")
    st.caption(
        "Each summary follows its cited source. **Placing an event on this model's layers is our judgement, not the source's** — "
        "it is there to show the method. Disagree loudly; there is a button at the bottom."
    )
    incident_cards()
    st.write("")
    incident = BY_KEY[st.session_state.get("incident", INCIDENTS[0].key)]

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown(f"##### {incident.title}")
        st.caption(f"{incident.when} · rung {incident.rung} of the ladder: {RUNGS[incident.rung]}")
        st.markdown(incident.summary)
        st.markdown(" ".join(f"`{t}`" for t in incident.tags))
        st.markdown("Sources: " + " · ".join(f"[{name}]({url})" for name, url in incident.sources))

    s = scenario()
    rho_now, layers_now = float(s.effective_rho), [float(v) for v in s.effective_layers]
    with right:
        if incident.bypassed is None:
            focus("precursor").metric("What this one measures", "Trigger", f"you have it at {float(s.effective['M']):.2f}", delta_color="off", delta_arrow="off")
        else:
            beaten = [layers_now[i] for i in incident.bypassed]
            held = [v for i, v in enumerate(layers_now) if i not in incident.bypassed]
            score = cg_precursors.conditional_catastrophe_probability(beaten, held, rho_now, float(s.p_I))
            naive = float(np.prod([1 - v for v in held]) * s.p_I)
            focus("precursor").metric(
                "Chance it would have completed", f"{score:.1%}",
                f"naive estimate {naive:.1%}", delta_color="off", delta_arrow="off",
                help="Scored against your current layers, shared blind spot and recovery race. Getting past layers is evidence that a shared weakness is in play, so the honest score beats the naive one.")  # fmt: skip
            names = ", ".join(LAYERS[i].lower() for i in incident.bypassed)
            st.caption(f"It defeated **{names}**; the others held.")
        st.info(incident.mapping_note, icon=":material/rule:")
        if st.session_state.preset == incident.scenario_name:
            st.success("Your scenario is set from this event.", icon=":material/check:")
        elif st.button("Use this event as my scenario", width="stretch", icon=":material/tune:"):
            _start_from_incident(incident.key)
            st.rerun()

    takeaway(incident.teaches)
    if incident.caveat:
        takeaway(incident.caveat, warn=True)

    st.divider()
    a, b = st.columns([3, 2], gap="large")
    a.markdown(
        "**Why this is the only route.** Everything else in this model is a hypothesis about a thing that has never happened. Precursors are "
        "the one place real numbers can enter: how good each layer is from how often it catches something, the shared blind spot from how often a single "
        "weakness defeats several at once, the recovery clock from how long incidents actually take to close.\n\n"
        "It rests on one assumption worth saying out loud: **whatever drives a near-miss must drive a catastrophe in the same proportion**. "
        "Risk assessment in other industries is criticised for exactly this leap, and the criticism lands here too."
    )
    with b.container(border=True):
        st.markdown("**Know a better example?**")
        st.caption("Real, cited events only. Opens a pre-filled issue under your own GitHub account.")
        st.link_button("Propose an event", INCIDENT_ISSUE, width="stretch", icon=":material/add_link:")

    st.divider()
    with st.expander("Advanced: work out how much each link matters, from near-miss counts (§11)"):
        _fit_panel()
    next_chapter("Chapter 7 · Where effort pays", go("levers"))


def _fit_panel():
    """Estimate the elasticities from precursor counts, which is what §11 calls the scientific target."""
    st.markdown("#### Then you can stop guessing the exponents")
    st.markdown(
        "Everywhere else in this app the elasticities θ are set to 1, because that is the paper's prior and nothing better exists yet. "
        "They are not supposed to stay that way. Given enough precursor counts across periods where the indices differed, they can be "
        "**estimated**: a Poisson regression of counts on the log indices, with episode volume as the exposure."
    )
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.caption("One row per period or deployment. Edit the numbers, add rows, or paste your own.")
        seed = pd.DataFrame({
            "Episodes ν": [50_000, 80_000, 120_000, 200_000, 260_000, 340_000],
            "Access A": [0.30, 0.38, 0.50, 0.62, 0.70, 0.80],
            "Agency O": [0.20, 0.35, 0.30, 0.55, 0.50, 0.75],
            "Precursors seen": [3, 9, 17, 48, 61, 132],
        })  # fmt: skip
        table = st.data_editor(seed, width="stretch", num_rows="dynamic", key="fit_rows",
                               column_config={c: st.column_config.NumberColumn(format="%.2f" if "0." in str(seed[c][0]) else "%d") for c in seed.columns})  # fmt: skip
    with right:
        rows = table.dropna()
        if len(rows) < 3:
            st.info("Needs at least three complete rows.", icon=":material/info:")
            return
        try:
            fit = cg_precursors.fit_elasticities(
                rows["Precursors seen"].to_numpy(),
                rows["Episodes ν"].to_numpy(),
                {"A": rows["Access A"].to_numpy(), "O": rows["Agency O"].to_numpy()},
            )
        except Exception as err:  # collinear or constant indices, mostly
            st.warning(f"No fit: {err}", icon=":material/warning:")
            return
        for name, label in (("A", "θ for access"), ("O", "θ for agency")):
            lo, hi = fit.interval(name)
            st.metric(label, f"{fit.theta[name]:.2f}", f"90% interval {lo:.2f} to {hi:.2f}", delta_color="off", delta_arrow="off")
            if lo < 0 < hi:
                st.caption("The interval spans zero: with this much data the fit cannot tell you the sign, let alone the size. That is the honest state of the field.")
        st.caption(f"Per-episode precursor rate at indices of 1: {np.exp(fit.log_scale):.2e}")
    takeaway(
        "<b>This is the scientific target (§11).</b> “Access matters more than capability” is not an opinion, it is the claim "
        "θ<sub>A</sub> &gt; θ<sub>C</sub> — something precursor data can settle. Note what the fit does <i>not</i> give you: "
        "λ₀ is still missing, so this buys you the shape of the hazard, never its level."
    )
    takeaway(
        "And it inherits the assumption from above. These θ describe <i>precursors</i>. Carrying them over to catastrophes assumes the two "
        "share elasticities — the step every precursor programme has to make, and the one it can never fully justify.",
        warn=True,
    )


# ================================================================ 7. The levers
def levers():
    opener(
        "Chapter 7 of 11 · Act",
        "Where would effort actually pay?",
        "You have all the pieces now. Each bar shows how far the risk falls if that one thing gets 10% better. "
        "These are comparisons, so they hold whatever the missing number from step 3 turns out to be.",
        "§11 Sensitivity, §14 What levers act on which variables",
        plain=("💶", "You have one euro to spend on safety. A better lock, a second alarm, a faster fire brigade, or fewer people with a key? "
                     "The bars below are the price list."),
    )
    quiz("levers", "Suppose the shared blind spot is already most of what gets through. What does making each layer stronger buy you?",
         ["A lot", "About the same as anything else", "Almost nothing"], 2,
         "Stronger layers cannot close a hole that goes round them. Raise the blind spot in step 4, come back, and watch the three layer bars collapse.")
    s = scenario()
    p = P()
    changes = {f"{NAMES[key]} −10%": {key: p[key] * 0.9} for key in "CAOXM"}
    changes |= {f"{name}: 10% fewer misses": {f"e{i}": 1 - 0.9 * (1 - p[f"e{i}"])} for i, name in enumerate(LAYERS)}
    changes |= {"Shared blind spot −10%": {"rho": p["rho"] * 0.9}, "Recovery time −10%": {"tau": p["tau"] * 0.9}, "Speed of spread −10%": {"r_esc": p["r_esc"] * 0.9}}
    rows = [{"Lever": k, "Risk reduction, %": (1 - rate(scenario(**v)) / rate(s)) * 100, "Side": "AI's power" if i < 5 else "our control"} for i, (k, v) in enumerate(changes.items())]
    best = max(rows, key=lambda r: r["Risk reduction, %"])

    left, right = st.columns([3, 2], gap="large")
    left.altair_chart(bars(pd.DataFrame(rows), "Risk reduction, %", "Lever", "Side", ["AI's power", "our control"], [S2, S1], ".2f"), width="stretch")
    with right:
        focus("lever").metric("Best value for 10% of effort", f"−{best['Risk reduction, %']:.1f}% risk", best["Lever"], delta_color="off", delta_arrow="off")
        st.write("")
        try_this("levers", [
            "With the paper's example, every orange bar is exactly 10%. The five links multiply, so none is a favourite.",
            "Raise the **shared blind spot** in step 4 to 0.3 and come back. The three layer bars collapse and only the blind spot is worth touching.",
            "Turn on **coupling** in step 2. Capability's bar overtakes everything, because capability now drags the others with it.",
        ])  # fmt: skip

    if p["g"] == 0 and p["rho"] / float(s.V) > 0.5:
        takeaway(f"The shared blind spot is {p['rho'] / float(s.V):.0%} of everything that gets through, which is why the three layer bars are so short. Difference, not strength.", warn=True)
    if p["g"] > 0:
        takeaway("Coupling is on, so capability's bar includes everything it drags with it. That is why it beats the others.")
    takeaway(
        "<b>Nothing here says you have to stop AI getting more capable.</b> Every bar is a lever, and several are cheaper to move than "
        "capability is. That holds as long as the levers are independent, which is exactly what coupling attacks."
    )
    next_chapter("Chapter 8 · Who moves what", go("whatif"))


# ================================================================ 7. What if
def whatif():
    opener(
        "Chapter 8 of 11 · Act",
        "Model advances, governments, open weights",
        "No policy acts on “risk” in general. Each one moves particular pieces, and some pull in both directions at once. "
        "Dial in a mix and watch.",
        "§13 The open-weight question, §14 What levers act on which variables",
        plain=("🎛️", "A mixing desk. Each slider is something the world might do: a breakthrough, a law, a release. "
                     "None of them has a “safer” button; each turns some dials up and others down."),
    )
    quiz("whatif", "A lab releases a powerful model's weights for anyone to download. Does that raise or lower the risk?",
         ["It raises it", "It lowers it", "Both, and which wins depends on the case"], 2,
         "More people get the capability and safeguards can be stripped off. But more defenders get it too, and a more varied ecosystem shrinks the shared blind spot. Try both open-weights sliders below.")
    st.caption(
        "Two sliders are already on, pulling opposite ways, so there is something to read before you touch anything. "
        "Which pieces each one moves follows the paper. **How much is a placeholder**, there to show direction."
    )
    head = st.container(key="sticky")
    support = st.container()
    strengths = {}
    for col, group in zip(st.container(key="levers").columns(len(GROUPS), gap="large"), GROUPS):
        col.markdown(f"**{group}**")
        for lever in (lv for lv in LEVERS if lv.group == group):
            acts = ", ".join(f"{NAMES[k]} {'↑' if u > 0 else '↓'}" for k, u in lever.effects.items())
            start = OPENING_MIX.get(lever.name, 0)
            strengths[lever.name] = col.slider(lever.name, 0, 100, start, 10, format="%d%%", help=lever.description) / 100
            col.caption(f"Acts on: {acts}")

    s, base = scenario(), None
    active = {k: v for k, v in strengths.items() if v > 0}
    ratio = rate(scenario(**apply_levers(flat(), active))) / rate(s)
    solo = pd.DataFrame([{"Driver": k, "Change in risk, %": (rate(scenario(**apply_levers(flat(), {k: v}))) / rate(s) - 1) * 100} for k, v in active.items()])
    moved = abs(ratio - 1) >= 0.005
    chip = f"{'▲' if ratio > 1 else '▼'} {ratio - 1:+.0%} · {'raises' if ratio > 1 else 'lowers'} risk" if moved else "no change yet"
    top = solo.loc[solo["Change in risk, %"].abs().idxmax()] if active else None
    note = f"Biggest effect: <b>{top['Driver']}</b> ({top['Change in risk, %']:+.0f}%)" if active else "Move a slider below. This line stays in view while you scroll."
    strip(f"×{ratio:.2f}", "Risk is multiplied by", chip, note, where=head)

    open_only = {k: v for k, v in active.items() if k.startswith("Open weights")}
    if not active:
        st.caption("Move a driver above. The index shift, the open-weights effect and the term-by-term table appear here.")
    else:
        h = support.columns(3)
        h[0].metric("Shift in the control gap", f"{np.log(ratio):+.2f}", help="The Control Gap Index: the log of the risk ratio. Above zero means AI's power gained on control.")
        if open_only:
            net = rate(scenario(**apply_levers(flat(), open_only))) / rate(s)
            h[1].metric("Open weights, on net", f"{net - 1:+.0%}", help="Proliferation and the defensive ecosystem, together.")
        else:
            h[1].metric("Open weights, on net", "not applied")
        h[2].metric("Sliders in play", f"{len(active)} of {len(LEVERS)}")

        st.divider()
        b, c = st.columns(2, gap="large")
        solo["Effect"] = np.where(solo["Change in risk, %"] >= 0, "raises risk", "lowers risk")
        b.markdown("**Each one on its own**")
        b.altair_chart(bars(solo, "Change in risk, %", "Driver", "Effect", ["raises risk", "lowers risk"], [S2, S1], "+.1f", 30), width="stretch")
        b.caption("Effects multiply, so the bars do not add up to the total.")
        after = scenario(**apply_levers(flat(), active))
        rows = {NAMES["nu"]: (1.0, float(after.nu))} | {NAMES[k]: (float(s.effective[k]), float(after.effective[k])) for k in "CAOXM"}
        rows |= {NAMES["V"]: (float(s.V), float(after.V)), NAMES["p_I"]: (float(s.p_I), float(after.p_I))}
        c.markdown("**Which pieces moved**")
        c.dataframe(
            pd.DataFrame([{"Piece": k, "Before": f"{u:.3f}", "After": f"{v:.3f}", "Change": "" if np.isclose(u, v) else f"{v / u - 1:+.0%}"} for k, (u, v) in rows.items()]),
            hide_index=True,
            width="stretch",
        )
    takeaway(
        "<b>Open weights is the one to sit with.</b> The paper refuses to answer it, on purpose: release widens access and strips "
        "safeguards, and it also builds the defensive ecosystem that shrinks the shared blind spot. Which wins depends on the case "
        "and on how strong that second effect really is. This does not settle the argument. It says which measurement would."
    )
    next_chapter("Chapter 9 · The number to watch", go("gap"))


# ================================================================ 8. The control gap
def _coupled_layers_note(p: dict):
    """Say what capability coupling does to the control-side sliders, which otherwise read as net improvement."""
    years = int(p["horizon"])
    rows, lost = [], []
    for name, (raw, eff) in zip(LAYERS, layer_paths()):
        rows.append(f"{name} {raw[0]:.2f} → {raw[-1]:.2f} as set, {eff[0]:.2f} → {eff[-1]:.2f} against this system")
        if raw[-1] > raw[0] and eff[-1] < eff[0]:
            lost.append(name.lower())
    body = (
        f"<b>The control-side sliders are not the net change.</b> Coupling is on ({p['g']:.2f}), so a more capable AI wears each layer down "
        f"while you improve it. Over {years} years: " + "; ".join(rows) + ". The first figure is what you would measure by testing against "
        "last year's AI. The second is what counts against this year's."
    )
    if lost:
        body += (
            f" <b>You set {' and '.join(lost)} to improve, and it ends lower than it started.</b> A layer gains only while its own "
            "improvement outruns the wear, and the wear grows with capability."
        )
    takeaway(body, warn=bool(lost))
    st.caption(
        "This has started to show up in real measurements. One way to catch a misbehaving AI is to read its written reasoning, and OpenAI's "
        "GPT-6 Astra system card (September 2026) reports that this got harder than with the previous model. It is one pair of models on the "
        "developer's own, largely adversarial tests, and a monitor that saw everything the model did still held. Evidence for the direction, not for the size. "
        "[System card](https://deploymentsafety.openai.com/gpt-6-astra)"
    )


def gap():
    opener(
        "Chapter 9 of 11 · Measure",
        "The one number that survives",
        "Nobody can tell you how big the risk is. But compare this year with last year and the unknown part cancels out. "
        "What is left is a question that can be answered today: is AI's power pulling ahead of our control?",
        "§7 The Control Gap Index, §15 A dashboard",
        plain=("🚗", "A car whose engine gets stronger every year, and whose brakes also improve. You cannot say how likely a crash is. "
                     "You <i>can</i> say whether the engine is improving faster than the brakes. That difference is the control gap."),
    )
    quiz("gap", "In the paper's example, which adds most to the risk over ten years?",
         ["How smart the models get", "How many places they are used", "Who can get access to them"], 1,
         "Capability, access, autonomy and reach all have a ceiling. The number of times AI is used does not, so over a long horizon it tends to dominate.")
    p = P()
    t, parts, total, slope, k_growth, gamma_growth = trend()
    hero(slope, k_growth, gamma_growth, int(p["horizon"]))

    a, b, c = st.columns([1, 1, 1], gap="large")
    a.markdown("**AI's power**, growth % a year")
    for key, label in [("gnu", "Usage"), ("gC", "Capability"), ("gA", "Access"), ("gO", "Autonomy"), ("gX", "Reach"), ("gM", "Trigger")]:
        slider(key, label, -10, 50, 1, where=a)
    b.markdown("**Our control**, change a year")
    for i, name in enumerate(LAYERS):
        slider(f"de{i}", f"{name} (points)", -3.0, 3.0, 0.5, where=b)
    slider("drho", "Shared blind spot (points)", -2.0, 2.0, 0.1, where=b, help="Up is worse: the defences have more in common.")
    slider("dtau", "Recovery time (%)", -20, 20, 1, where=b, help="Down is better: we fix things faster.")
    slider("horizon", "Years ahead", 3, 30, 1, where=b)

    t, parts, total, slope, k_growth, gamma_growth = trend()
    with c:
        st.metric("Control gap · CGI slope", f"{slope:+.3f}", "per year", delta_color="off", delta_arrow="off",
                  help="The Control Gap Index. Above zero: AI's power is gaining on control. Below zero: control is catching up. The banner above shows the same thing as a yearly percentage.")  # fmt: skip
        st.caption("Every number here follows from the yearly changes you set on the left. Set them all to zero and the line goes flat.")
        capped = [NAMES[k] for k in "CAOXM" if min(p[k] * (1 + p[f'g{k}'] / 100) ** t[-1], 1.0) >= 1.0 and p[f"g{k}"] > 0]
        if capped:
            st.warning(f"{', '.join(capped)} reached the maximum inside these years. After that only usage can still grow.", icon=":material/warning:")

    K = sum(parts[k] for k in ("nu", "C", "A", "O", "X", "M"))
    gamma = -(parts["V"] + parts["p_I"])
    wide = pd.DataFrame({"Year": 2026 + t, "Control gap (net)": total, "AI's power pushing up": K, "Our control pulling down": -gamma})
    long = wide.melt("Year", var_name="Series", value_name="Value")
    colour = alt.Color("Series:N", scale=alt.Scale(domain=list(wide.columns[1:]), range=[S1, S2, S3]), legend=alt.Legend(orient="top", title=None, labelLimit=0))
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#898781").encode(y="y:Q")
    lines = alt.Chart(long).mark_line(strokeWidth=2).encode(
        x=alt.X("Year:Q", axis=alt.Axis(format="d")), y=alt.Y("Value:Q", title="Change since 2026 (log scale; 0.7 is a doubling)"), color=colour,
        tooltip=["Year", "Series", alt.Tooltip("Value:Q", format="+.3f")])  # fmt: skip
    left, right = st.columns([3, 2], gap="large")
    left.altair_chart((zero + lines).properties(autosize=FIT), width="stretch")
    contrib = pd.DataFrame({"Term": [NAMES[k] for k in parts], "Contribution": [float(v[-1]) for v in parts.values()]})
    contrib["Side"] = np.where(contrib["Contribution"] >= 0, "raises risk", "lowers risk")
    right.markdown(f"**What drives it after {int(p['horizon'])} years**")
    right.altair_chart(bars(contrib, "Contribution", "Term", "Side", ["raises risk", "lowers risk"], [S2, S1], "+.3f", 26), width="stretch")

    if p["g"] > 0:
        _coupled_layers_note(p)
    takeaway(
        "<b>Zero does not mean safe.</b> It means “no worse than 2026”. There is no safe line on this chart, and how big the risk is "
        "remains unknown. Only the direction is honest. <b>Watch the slope.</b>"
    )
    takeaway(
        "Look at which bar is longest. Usage usually wins, and it is the only piece with no ceiling: the five links "
        "stop at their maximum, deployments do not. That makes <i>what counts as one use</i> the most important measuring decision in the whole framework."
    )
    next_chapter("Chapter 10 · How much we don't know", go("uncertainty"))


# ================================================================ 9. Uncertainty
@st.cache_data(show_spinner="Sampling…")
def _mc(means: tuple, e_mean: float, rho_mean: float, pI_mean: float, conc: float, r: float, median: float, log_sd: float, T: float, n: int):
    clip = lambda m: float(np.clip(m, 0.0, 1.0))
    cfg = MCConfig(index_means={k: clip(v) for k, v in means}, index_concentration=conc, correlation=r,
                   effectiveness=beta_params(np.clip(e_mean, 0.01, 0.99), 10), rho=beta_params(np.clip(rho_mean, 0.01, 0.99), 20),
                   p_I=beta_params(np.clip(pI_mean, 0.01, 0.99), 12),
                   lambda0_median=median, lambda0_log_sd=log_sd, T=T)  # fmt: skip
    return simulate(cfg, n).probabilities, spread_decomposition(cfg, n)


def uncertainty():
    opener(
        "Chapter 10 of 11 · Measure",
        "How much of this do we actually know?",
        "Every slider so far was a single number, and none of them deserves that confidence. Use ranges instead "
        "and two things show up that single numbers hide.",
        "§10 Uncertainty, correlation and the multiple-stage fallacy",
        plain=("🌦️", "A forecast that says “rain: 30%” is hiding a range. Here every input gets its honest range, "
                     "and the computer rolls the dice fifty thousand times to see how wide the answer really is."),
    )
    p = P()
    s = scenario()
    if p["g"] > 0:
        st.warning(
            f"Your scenario has coupling at {p['g']:.2f}, and this simulation leaves it out: the links, the layers and "
            "the recovery race are drawn separately. Treat what follows as the uncoupled case.",
            icon=":material/warning:",
        )
    a, b = st.columns([1, 3], gap="large")
    r = a.slider("Do the five links move together?", 0.0, 0.9, 0.6, 0.05, help="High capability tends to come with broad access, autonomy and reach. Zero pretends they are unrelated. (Correlation between the indices.)")
    median = a.select_slider("Best guess for the missing number", options=[0.001, 0.01, 0.1, 1, 10], value=0.1, help="The baseline rate λ₀ from step 3: events a year if nothing stood in the way.")
    log_sd = a.slider("How unsure are you about it?", 0.0, 3.0, 1.5, 0.1, help="Set it to 0 to see only the uncertainty the model itself produces. (Log standard deviation of λ₀.)")
    conc = a.slider("How sure are you about the five links?", 4.0, 100.0, 12.0, 1.0, help="Higher means narrower ranges. (Beta concentration.)")
    T_mc = a.slider("Years ahead", 1, 50, 10)
    means = tuple((k, p[k]) for k in "CAOXM")
    args = (means, float(np.mean([p["e0"], p["e1"], p["e2"]])), p["rho"], float(s.p_I), conc)
    runs = {"if the links were unrelated": _mc(*args, 0.0, median, log_sd, T_mc, 50_000), f"moving together ({r:g})": _mc(*args, r, median, log_sd, T_mc, 50_000)}

    edges = np.linspace(-7, 0, 71)
    hist = pd.concat([pd.DataFrame({"log10 P": edges[:-1], "Density": np.histogram(np.log10(np.maximum(P_, 1e-7)), edges, density=True)[0], "Indices": name}) for name, (P_, _) in runs.items()])
    chart = alt.Chart(hist).mark_line(interpolate="step-after", strokeWidth=2).encode(
        x=alt.X("log10 P:Q", title=f"Chance of catastrophe within {T_mc} years", axis=alt.Axis(values=list(range(-7, 1)), labelExpr="datum.value >= -2 ? format(pow(10, datum.value), '.0%') : '1 in ' + format(pow(10, -datum.value), ',.0f')")),
        y=alt.Y("Density:Q", title="How often the dice land here", axis=alt.Axis(labels=False, ticks=False)),
        color=alt.Color("Indices:N", scale=alt.Scale(domain=list(runs), range=[S1, S2]), legend=alt.Legend(orient="top", title=None, labelLimit=0)),
        tooltip=["Indices", alt.Tooltip("log10 P:Q", format=".2f"), alt.Tooltip("Density:Q", format=".3f")])  # fmt: skip
    b.altair_chart(chart.properties(autosize=FIT, height=300), width="stretch")
    P_corr = runs[f"moving together ({r:g})"][0]
    cols = b.columns(3)
    with cols[0]:
        focus("mc").metric("Average chance", f"{P_corr.mean():.2%}", f"median {np.median(P_corr):.2%}", delta_color="off", delta_arrow="off",
                           help="The mean sits far above the median because the distribution is skewed. Which one you act on is a decision to make deliberately, not a fact about the draws.")  # fmt: skip
    cols[1].metric("Nine times in ten, between", f"{np.quantile(P_corr, 0.05) * 100:.2g}% – {np.quantile(P_corr, 0.95) * 100:.2g}%", help="The 90% interval: nine draws in ten land inside it.")
    spread = runs[f"moving together ({r:g})"][1]
    cols[2].metric("Width, in factors of ten", f"{spread['all']:.1f}", f"the missing number alone gives {spread['lambda0_only']:.1f}", delta_color="off", delta_arrow="off")

    takeaway(
        "<b>One: pretending the links are unrelated hides the bad cases.</b> Letting them move together barely shifts the typical answer and clearly fattens the "
        "upper end. Shading each factor down separately is the classic way to talk yourself into a comfortable number."
    )
    takeaway(
        f"<b>Two: most of this width is assumed, not discovered.</b> Of the {spread['all']:.1f} factors of ten in that range, "
        f"about {spread['lambda0_only']:.1f} come from your uncertainty about the missing number alone and {spread['without_lambda0']:.1f} from everything else. "
        "Set “how unsure are you about it” to 0 to see what the model itself actually claims."
    )
    next_chapter("Chapter 11 · Your turn", go("challenge"))


def _end_card(cut: float, spent: float = 0.0):
    """What the reader earned, in a form they can paste to a colleague."""
    from ui import CHAPTER_COUNT, share_link

    read = len(st.session_state.get("visited", set()))
    _, _, _, slope, k_growth, gamma_growth = trend()
    s = scenario()
    lines = [
        f"ControlGap — {st.session_state.preset}",
        f"Risk trend {cg.hazard_growth(slope):+.0%}/yr (AI's power {k_growth:+.0%}, our control {gamma_growth:+.0%}).",
        f"Of every 1,000 events, {float(s.V) * 1000:.0f} slip past the defences, and the shared blind spot means that cannot go below {float(s.effective_rho) * 1000:.0f}.",
        f"Of every 100 that get through, {float(s.p_I) * 100:.0f} cannot be undone.",
        f"Spent {spent:.0f} of {BUDGET} points of effort: held the risk down by {cut:.0%}.",
        "The level is not identifiable. The trend is. " + share_link(),
    ]
    with st.container(border=True):
        st.markdown(f"##### You read {read} of {CHAPTER_COUNT} chapters")
        left, right = st.columns([2, 3], gap="large")
        left.markdown(
            "**Three things to leave with**\n\n"
            "1. Nobody can tell you how big the risk is, and anyone who does has quietly guessed the missing number.\n"
            "2. Whether it is rising or falling can be measured today, and that is the thing worth arguing about.\n"
            "3. Once your defences are decent, making them different beats making them stronger."
        )
        right.markdown("**Your run, ready to paste**")
        right.code("\n".join(lines), language=None, wrap_lines=True)
    st.markdown(
        f"#### That's the tour\n\nThe model, the package and the paper are open, and free for anyone to use.\n\n"
        f"- **Paper** — [The AI Drake Equation]({PAPER}), CC BY 4.0\n"
        f"- **Code** — [{REPO.split('//')[1]}]({REPO}), MIT, `pip install -e .`\n"
        f"- **Send it to someone** — [controlgap.streamlit.app](https://controlgap.streamlit.app)\n"
        f"- **Argue with it** — the functional forms are hypotheses and the framework is weakest exactly where it matters most, "
        f"on autonomous loss of control. Issues and pull requests welcome, especially real data for any of these terms."
    )


# ================================================================ 10. Challenge
ROUNDS = [(2026, "2026–28"), (2029, "2029–31"), (2032, "2032–34"), (2035, "2035–37")]
PER_ROUND = BUDGET // len(ROUNDS)
# The deck the world draws from between your rounds: one card before each of rounds 2, 3 and 4. None is a prediction.
# (headline, kind, payload, what it does)
WORLD_DECK = [
    ("Weights for a frontier model are released.", "lever", ("Open weights: proliferation", 0.6),
     "More people can get hold of it, safeguards can be stripped, and weights cannot be recalled."),
    ("A wave of agentic deployment arrives early.", "lever", ("Agentic deployment boom", 0.5),
     "More agents, with more tools, connected to more things."),
    ("A capability generation lands ahead of schedule.", "lever", ("Frontier capability jump", 0.6),
     "Systems can suddenly do more of what this story needs."),
    ("A near-miss makes the front pages.", "points", 10, "Nothing was lost, everyone was frightened, and the money appears: +10 points."),
    ("Insurers start pricing AI incidents.", "points", 5, "Firms pay for drills they used to skip: +5 points."),
    ("Quiet years. Nothing you did not plan for.", "none", None, "Enjoy it. It is not a trend."),
]


def _game_state() -> dict:
    # seed 1 opens with a card that actually does something; a quiet year is a poor first impression
    return st.session_state.setdefault("game", {"round": 0, "spent": {}, "log": [], "seed": 1, "done": False})


def _world_events(game: dict):
    """The cards drawn so far, and what they add up to: lever strengths and bonus points, by the round they land in."""
    order = np.random.default_rng(game["seed"]).permutation(len(WORLD_DECK))[: len(ROUNDS) - 1]
    cards = {i + 1: WORLD_DECK[int(n)] for i, n in enumerate(order) if i + 1 <= game["round"]}
    world: dict = {"levers": {}, "bonus": {}}
    for index, (_, kind, payload, _) in cards.items():
        if kind == "lever":
            world["levers"][index] = {payload[0]: payload[1]}
        elif kind == "points":
            world["bonus"][index] = payload
    return world, cards


def _advance(values: dict, years: float) -> dict:
    """Let the world run forward, using the scenario's own growth rates."""
    out = dict(values)
    p = P()
    for k in "CAOXM":
        out[k] = float(np.clip(values[k] * (1 + p[f"g{k}"] / 100) ** years, 0.01, 1.0))
    out["nu"] = values.get("nu", 1.0) * (1 + p["gnu"] / 100) ** years
    for i in range(3):
        out[f"e{i}"] = float(np.clip(values[f"e{i}"] + p[f"de{i}"] / 100 * years, 0.0, 0.99))
    out["rho"] = float(np.clip(values["rho"] + p["drho"] / 100 * years, 0.0, 1.0))
    out["tau"] = values["tau"] * (1 + p["dtau"] / 100) ** years
    return out


def _play_out(spend_by_round: dict, world: dict) -> float:
    """Cumulative hazard over 2026-37, which is what the paper integrates.

    Scoring the 2037 endpoint alone cannot reward buying early: growth and the
    levers are both multiplicative, so the final state is the same whenever you
    bought. Summing the hazard over the decade does reward it, because an early
    purchase holds the rate down for more of the years in between.
    """
    return sum(_play_rounds(spend_by_round, world))


def _play_rounds(spend_by_round: dict, world: dict) -> list[float]:
    """The same total, one three-year block at a time."""
    have: dict[str, float] = {}
    blocks = []
    for index, _ in enumerate(ROUNDS):
        have |= spend_by_round.get(index, {})
        for name, strength in world.get("levers", {}).get(index, {}).items():
            have[name] = max(have.get(name, 0.0), strength)
        mid = apply_levers(_advance(flat(), 3 * index + 1.5), have)  # the block's midpoint
        blocks.append(3 * rate(scenario(**mid)))
    return blocks


def _efficiency(spend_by_round: dict, world: dict, name: str, this_round: int, step: float = 0.2) -> float:
    """Hazard reduction per point for one more slice of this lever, bought now.

    "Now" is the round being played, not the last one: buying in 2026 holds the
    rate down for a decade, and the number has to say so.
    """
    base = _play_out(spend_by_round, world)
    trial = {k: dict(v) for k, v in spend_by_round.items()}
    current = trial.setdefault(this_round, {})
    already = max((r.get(name, 0.0) for r in spend_by_round.values()), default=0.0)
    if already >= 1.0:
        return 0.0
    current[name] = min(already + step, 1.0)
    cost = step * COST[name]
    return (1 - _play_out(trial, world) / base) / cost * 100 if cost else 0.0


def challenge():
    opener(
        "Chapter 11 of 11 · Play",
        "Ten years, four budgets, a world that does not wait",
        f"You get {PER_ROUND} points of effort every three years. What you buy lasts, and so does everything the world does "
        "in between. Your score is how far you hold the risk down by 2037, compared with doing nothing.",
        "§11 Sensitivity, §14 What levers act on which variables",
        plain=("🎮", "You are the safety minister. Four budgets, about ten years, and a world that plays its own cards between your turns. "
                     "Spend where it pays, and see whether you can beat the computer's planner."),
    )
    game = _game_state()
    world, card = _world_events(game)
    head = st.container(key="sticky")

    do_nothing = _play_out({}, world)
    so_far = _play_out(game["spent"], world)
    held = 1 - so_far / do_nothing
    banked = sum(v * COST[k] for r in game["spent"].values() for k, v in r.items())
    bonus = sum(world["bonus"].values())
    available = PER_ROUND * (game["round"] + 1) + bonus - banked
    if game["done"]:
        chip, label = f"{banked:.0f} of {BUDGET + bonus} pts spent", "Final · 2037"
    else:
        chip, label = f"{available:.0f} pts to spend", f"Round {game['round'] + 1} of {len(ROUNDS)} · {ROUNDS[game['round']][1]}"
    strip(f"−{held:.0%}", "Risk held down by", chip, label, where=head)

    walls = scenario(**_advance(flat(), 3 * game["round"]))
    a, b, c = st.columns(3, gap="large")
    a.metric("The floor you cannot buy past", f"{float(walls.effective_rho) * 1000:.0f} in 1,000", f"the shared blind spot; {float(walls.V) * 1000:.0f} slip past now", delta_color="off", delta_arrow="off")
    b.metric("Not recoverable at any price", f"{float(walls.p_I) * 100:.0f} of 100", "of what gets through", delta_color="off", delta_arrow="off")
    capped = [k for k in "CAOXM" if float(walls.effective[k]) >= 0.999]
    c.metric("At the ceiling already", ", ".join(NAMES[k] for k in capped) if capped else "none yet", "after that only usage grows", delta_color="off", delta_arrow="off")

    _game_scene(game, world)

    if card:
        index = max(card)
        headline, kind, _, effect = card[index]
        tail = {
            "lever": "You had no vote and you cannot unplay it. Your remaining points now have to work in a different world than the one you planned for.",
            "points": "Bad news is when budgets get written. Spend it before the fright wears off.",
            "none": "",
        }[kind]
        takeaway(
            f'<span class="cg-cardtag">World card · drawn before {ROUNDS[index][1]}</span><b>The world played a card: {headline}</b> {effect} {tail} '
            "<b>This is not a prediction</b> that it will happen. It is a reminder that some of what moves these numbers is not on your menu.",
            warn=kind == "lever",
        )
        earlier = [f"{ROUNDS[i][1]}: {card[i][0]}" for i in sorted(card) if i != index]
        if earlier:
            st.caption("Cards already on the table: " + " · ".join(earlier))
    elif not game["done"]:
        st.caption(f"The world draws a card before each of the next {len(ROUNDS) - 1} rounds. You will not see it coming.")

    if game["done"]:
        _game_result(game, world, do_nothing, so_far, held)
        return

    st.markdown(f"#### {ROUNDS[game['round']][1]} — {available:.0f} points available")
    st.caption("Unspent points carry to the next round. Under each slider is what one point buys right now. It changes as you buy.")
    payable = [lv for lv in LEVERS if COST[lv.name] > 0]
    cols = st.columns(3, gap="large")
    picks = {}
    for i, lever in enumerate(payable):
        col = cols[i % 3]
        already = max((r.get(lever.name, 0.0) for r in game["spent"].values()), default=0.0)
        room = int((1.0 - already) * 100)
        if room <= 0:
            col.markdown(f"**{lever.name}**")
            col.caption("Fully funded.")
            continue
        share = col.slider(f"{lever.name} · {COST[lever.name]} pts", 0, room, 0, 10, format="%d%%", key=f"g{game['round']}_{lever.name}", help=lever.description)
        picks[lever.name] = already + share / 100
        eff = _efficiency(game["spent"], world, lever.name, game["round"])
        capped_by_rho = float(walls.effective_rho) / float(walls.V) > 0.5 and set(lever.effects) <= {"e0", "e1", "e2"}
        col.caption(f"{share / 100 * COST[lever.name]:.0f} pts · {eff:.1f}% per point" + (" · blind spot caps this" if capped_by_rho else ""))

    round_cost = sum((picks[k] - max((r.get(k, 0.0) for r in game["spent"].values()), default=0.0)) * COST[k] for k in picks)
    over = round_cost > available
    left, right = st.columns([2, 3], gap="large")
    if over:
        left.error(f"{round_cost - available:.0f} points over. Trim something.", icon=":material/error:")
    else:
        left.metric("This round", f"{round_cost:.0f} pts", f"{available - round_cost:.0f} carried forward", delta_color="off", delta_arrow="off")
    if left.button("Commit this round →", type="primary", disabled=over, width="stretch"):
        game["spent"][game["round"]] = {k: v for k, v in picks.items() if v > 0}
        game["round"] += 1
        if game["round"] >= len(ROUNDS):
            game["round"] = len(ROUNDS) - 1
            game["done"] = True
        st.rerun()
    right.markdown(
        "**What buys what**\n\n"
        "Each extra point buys less than the one before. A lever marked *blind spot caps this* only touches layer strength, "
        "and the shared blind spot is already most of what gets through, so it is buying you a better lock on a door nobody uses.\n\n"
        "Buying early compounds for longer. Saving lets you afford the expensive levers. Neither is always right."
    )
    takeaway(
        "<b>The prices here are invented.</b> The structure is not: each intervention acts on particular terms, the returns "
        "saturate, and the world keeps moving whether you spend or not. Replace the costs with yours and the effect sizes with "
        "evidence — that is what the package is for."
    )


def _game_scene(game: dict, world: dict):
    """The world as it stands this round, with what you are about to buy already applied, as the cover's gates."""
    have: dict[str, float] = {}
    for index in range(game["round"] + 1):
        have |= game["spent"].get(index, {})
        for name, strength in world["levers"].get(index, {}).items():
            have[name] = max(have.get(name, 0.0), strength)
    if not game["done"]:  # sliders the player is moving right now; their values are in session state before they render
        for lever in LEVERS:
            share = st.session_state.get(f"g{game['round']}_{lever.name}", 0)
            if share:
                have[lever.name] = min(1.0, have.get(lever.name, 0.0) + share / 100)
    now = scenario(**apply_levers(_advance(flat(), 3 * game["round"]), have))
    cfg = {
        "power": [{"name": n, "v": float(now.effective[k])} for k, n in zip("CAOXM", ("Capable", "Access", "Autonomy", "Reach", "Trigger"))],
        "layers": [{"name": n, "v": float(v)} for n, v in zip(("Notice", "Step in", "Contain"), now.effective_layers)],
        "rho": float(now.effective_rho), "pI": float(now.p_I), "rate": 70, "compact": True, "key": "game",
    }  # fmt: skip
    live("cover", cfg, 300, LOOK="0.02")
    st.caption(
        "Live: the world in 2037, after everything you bought and every card played." if game["done"] else
        "Live: the world as it stands this round, with what you are about to buy already applied. Move a slider below and watch an opening change."
    )


def _game_result(game: dict, world: dict, do_nothing: float, yours: float, held: float):
    greedy, greedy_rate, greedy_spent = _greedy_plan(world)
    st.markdown("#### 2037")
    rows = pd.DataFrame([
        {"Plan": "Do nothing", "Risk in 2037": f"×{do_nothing / rate(scenario()):.1f}", "Held down by": "—"},
        {"Plan": "Yours", "Risk in 2037": f"×{yours / rate(scenario()):.1f}", "Held down by": f"{held:.0%}"},
        {"Plan": "The computer's planner", "Risk in 2037": f"×{greedy_rate / rate(scenario()):.1f}", "Held down by": f"{1 - greedy_rate / do_nothing:.0%}"},
    ])  # fmt: skip
    yours_flat: dict[str, float] = {}
    for r in game["spent"].values():
        for k, v in r.items():
            yours_flat[k] = max(yours_flat.get(k, 0.0), v)
    planner_held = 1 - greedy_rate / do_nothing
    _verdict_card(game, world, yours_flat, held, planner_held, greedy_spent)
    left, right = st.columns([2, 3], gap="large")
    left.dataframe(rows, hide_index=True, width="stretch")
    right.markdown("**Where you differed**\n\n" + "\n".join(_diagnose(yours_flat, greedy, BUDGET + sum(world["bonus"].values()))))
    if held >= planner_held - 0.02:
        st.success("You matched the planner. There is not much left on this board.", icon=":material/military_tech:")
        st.balloons()
    a, b = st.columns(2)
    if a.button("Play again, different world", width="stretch"):
        st.session_state["game"] = {"round": 0, "spent": {}, "log": game["log"] + [held], "seed": game["seed"] + 1, "done": False}
        st.rerun()
    if b.button("Start over", width="stretch"):
        del st.session_state["game"]
        st.rerun()
    if game["log"]:
        st.caption("Your runs so far: " + " · ".join(f"{x:.0%}" for x in game["log"] + [held]))
        takeaway(
            "<b>A mix that only works when the world cooperates is a bet, not a plan.</b> Run the same idea against a different "
            "card and see which of your choices survive. This is what robustness means here, and it is why the paper refuses to "
            "answer the open-weight question with a number."
        )
    _end_card(held, sum(v * COST[k] for r in game['spent'].values() for k, v in r.items()))


STYLES = [  # (title, the levers that earn it, what it says about how you played)
    ("The Architect", {"Open weights: defensive ecosystem"}, "You made the defences different from each other, not just stronger. That is the one purchase that lowers the floor."),
    ("The Firefighter", {"Incident response capacity"}, "You bet on fixing things fast once they have gone wrong. It works on everything that gets through, and on nothing before that."),
    ("The Locksmith", {"AI-powered defence", "Mandatory evaluations and incident reporting"}, "You bought stronger locks. Most of what gets through goes round them, through the shared blind spot."),
    ("The Gatekeeper", {"Compute governance and export controls", "Know-your-customer and liability"}, "You narrowed who can get hold of it and how capable it is. Expensive, and it acts on every use."),
    ("The Circuit Breaker", {"Critical-infrastructure integration rules"}, "You kept capable systems away from the things that matter most."),
    ("The Aligner", {"Alignment progress"}, "You paid to make systems less inclined to try at all. The dearest lever on the board."),
]  # fmt: skip


def _verdict(yours: dict, held: float, planner_held: float, budget: float) -> tuple[str, str, str]:
    """A medal for how close you came to the planner, and a title for how you played."""
    ratio = held / planner_held if planner_held > 0 else 1.0
    medal = "Gold" if ratio >= 0.98 else "Silver" if ratio >= 0.85 else "Bronze" if ratio >= 0.6 else "No medal"
    spend = {k: v * COST[k] for k, v in yours.items()}
    total = sum(spend.values())
    if total < 0.6 * budget:
        return medal, "The Saver", f"You left {budget - total:.0f} of {budget:.0f} points on the table. Effort you never spent bought nothing."
    share, title, line = max((sum(spend.get(k, 0.0) for k in names) / total, title, line) for title, names, line in STYLES)
    if share < 0.4:
        return medal, "The Generalist", "You spread your points across the board. Nothing was neglected, and nothing compounded."
    return medal, title, line


def _verdict_card(game: dict, world: dict, yours: dict, held: float, planner_held: float, planner_spent: dict):
    from ui import share_buttons

    budget = BUDGET + sum(world["bonus"].values())
    medal, title, line = _verdict(yours, held, planner_held, budget)
    nothing = _play_rounds({}, world)
    mine = [1 - a / b for a, b in zip(_play_rounds(game["spent"], world), nothing)]
    theirs = [1 - a / b for a, b in zip(_play_rounds(planner_spent, world), nothing)]
    top = max(held, planner_held, 0.01)
    cells = lambda xs: "".join(f"<td>−{max(x, 0):.0%}</td>" for x in xs)  # noqa: E731
    story = PRESETS[st.session_state.preset]["short"] if st.session_state.preset in PRESETS else st.session_state.preset
    text = (f"I played safety minister for a decade of AI ({story}) and held the risk down {held:.0%}. "
            f"Verdict: {title}, {medal.lower()}. The computer's planner managed {planner_held:.0%}. Your turn:")
    st.markdown(
        f'<div class="cg-verdict m-{medal.split()[0].lower()}"><div class="top"><div><div class="cg-kicker">Your verdict · 2037</div>'
        f'<div class="title">{title}</div><div class="line">{line}</div></div>'
        f'<div class="medal"><span>{medal}</span>{"matched the planner" if medal == "Gold" else "against the planner"}</div></div>'
        f'<div class="bars"><div class="r"><span>You</span><div class="bar"><i class="you" style="width:{max(held, 0) / top:.0%}"></i></div><b>−{max(held, 0):.0%}</b></div>'
        f'<div class="r"><span>Planner</span><div class="bar"><i style="width:{planner_held / top:.0%}"></i></div><b>−{planner_held:.0%}</b></div></div>'
        f'<table><tr><th>Risk held down in</th>{"".join(f"<th>{label}</th>" for _, label in ROUNDS)}</tr>'
        f"<tr><td>You</td>{cells(mine)}</tr><tr><td>Planner</td>{cells(theirs)}</tr></table>"
        f'<div class="share"><span>Share your result</span>{share_buttons(text)}</div></div>',
        unsafe_allow_html=True,
    )
    with st.expander("The cards the world played"):
        _, cards = _world_events(game)
        st.markdown("\n".join(f"- **{ROUNDS[i][1]}** · {cards[i][0]} {cards[i][3]}" for i in sorted(cards)))


def _greedy_plan(world: dict, step: float = 0.2):
    """A simple planner that spends each round where the next slice buys most."""
    spent: dict[int, dict[str, float]] = {}
    carried = 0.0
    payable = [lv.name for lv in LEVERS if COST[lv.name] > 0]
    for index in range(len(ROUNDS)):
        budget = PER_ROUND + carried + world.get("bonus", {}).get(index, 0)
        round_pick: dict[str, float] = {}
        while True:
            best, best_rate = None, None
            for name in payable:
                already = max((r.get(name, 0.0) for r in list(spent.values()) + [round_pick]), default=0.0)
                if already >= 1.0 or step * COST[name] > budget:
                    continue
                trial = {k: dict(v) for k, v in spent.items()}
                trial[index] = dict(round_pick) | {name: already + step}
                value = _play_out(trial, world)
                if best_rate is None or value < best_rate:
                    best, best_rate = name, value
            if best is None:
                break
            already = max((r.get(best, 0.0) for r in list(spent.values()) + [round_pick]), default=0.0)
            round_pick[best] = already + step
            budget -= step * COST[best]
        spent[index] = round_pick
        carried = budget
    flat_pick: dict[str, float] = {}
    for r in spent.values():
        for k, v in r.items():
            flat_pick[k] = max(flat_pick.get(k, 0.0), v)
    return flat_pick, _play_out(spent, world), spent


def _diagnose(yours: dict, theirs: dict, budget: float = BUDGET) -> list[str]:
    """Two or three sentences about the difference, not just the delta."""
    notes = []
    your_spend = sum(v * COST[k] for k, v in yours.items())
    if your_spend < budget * 0.6:
        notes.append(f"- You left **{budget - your_spend:.0f} of {budget:.0f} points unspent**. Before anything else: effort you never spent bought you nothing.")
    layers = {"AI-powered defence", "Mandatory evaluations and incident reporting"}
    your_layers = sum(yours.get(k, 0) * COST[k] for k in layers)
    their_layers = sum(theirs.get(k, 0) * COST[k] for k in layers)
    if your_layers > their_layers + 10:
        notes.append(f"- You put {your_layers:.0f} points into layer strength and the planner put {their_layers:.0f}. With the shared blind spot where it is, most of what gets through goes round the layers, so a better detector is a better lock on a door nobody uses.")
    for name in sorted(set(theirs) | set(yours), key=lambda k: -abs(theirs.get(k, 0) - yours.get(k, 0)))[:2]:
        delta = theirs.get(name, 0) - yours.get(name, 0)
        if abs(delta) < 0.2:
            continue
        notes.append(f"- {'You underspent on' if delta > 0 else 'You overspent on'} **{name}** by about {abs(delta) * COST[name]:.0f} points.")
    return notes or ["- Almost the same mix. The difference is in when you bought, not what."]
