#!/usr/bin/env python3
"""CI gate: the tone stack each schematic *draws* is the tone stack the site
*plots*.

The tone-stack lab (/reference/guides/tone-stack-lab/) solves a fixed network —
the one documented in site/src/lib/tonestack.js — and fills its component values
from each amp's bom.yaml by reference designator. Nothing checked that the
drawing in amps/<id>/schematic.kicad_sch wires those same designators into that
same network, so a mis-placed wire could publish a curve for a circuit the
corpus does not draw. This gate closes that gap.

The reference designators are read out of the site's own TONE_STACK_SPECS table
rather than restated here, so the two cannot drift apart: rename a part in
corpus.js and this gate follows it. The companion TONE_STACK_GATE_EXTRAS table
(same file) lists the multi-knob networks the lab has read at lug level but
does not plot as their own preset — second channels, mainly — so every
drawing the corpus claims to have read that closely is walked here.

Each preset declares which of the two stack wirings its schematic draws
(`wiring` in TONE_STACK_SPECS), and the gate asserts the matching network.

'joined' — the textbook wiring (node names as tonestack.js writes them):

    IN   stack input        slope resistor · treble cap
    N2   slope foot         slope resistor · treble-pot end lug · bass cap
                            · mid cap
    N3   treble-cap output  treble cap · treble-pot other end lug
    OUT  stack output       treble-pot wiper · bass-pot wiper
    N4   bass-cap output    bass cap · bass-pot end lug
    N5   mid-leg top        bass-pot other end lug · mid cap · mid leg

'ladder' — the wiring the published 5F6, 5F6-A, JTM45, 1987, 1959, AA964,
AB763 (both channels), AA1164 and AA764 sheets draw:

    IN   stack input        slope resistor · treble cap
    N2   slope foot         slope resistor · bass cap · mid cap
    N3   treble-cap output  treble cap · treble-pot end lug
    OUT  stack output       treble-pot WIPER, alone
    N4   bass-cap output    bass cap · treble-pot other end lug ·
                            bass-rheostat hot lug (wiper strapped to an end)
    N5   bass-rheostat foot mid-leg top (mid pot's end lug, or the fixed leg)
    M    mid pot's wiper    the mid cap lands here (three-knob only)

The mid leg below N5 is a pot (three-knob) or a fixed resistor (blackface
two-knob). Which end lug of a pot is the "10" end is a taper fact a drawing
cannot carry, so the gate accepts either orientation and only checks what the
wires say.

'split' — the tweed 5F4's tone circuit (kind 'split'): not a wiring of the
stack above but a different network. Treble and bass ride two branches off the
cathode follower and recombine at the output:

    IN   stack input       treble cap · bass-branch coupler
    N3   treble-cap output treble-pot end lug
    N5   treble cold end   treble-pot other end lug · shunt cap to ground
    OUT  stack output      treble-pot WIPER · 220k from the bass branch
    N2   bass branch       coupler · 220k leak to ground · 100k series
                           (the 4.7M feedback resistor also returns here)
    W    bass injection    100k series · the bass pot's WIPER · 220k to OUT
    N6   bass leg          bass-pot end lug · 0.005 µF to ground; the pot's
                           other end lug is grounded outright

'tapped-ladder' — the ladder as the 6G6-B's Normal channel draws it, on a
Treble pot with a fixed TAP (cx:POT_TAP; pin 4 is the tap). The bass capacitor
lands on the tap instead of on the pot's cold end lug, and that end lug is
bled to ground through its own capacitor:

    IN   stack input        slope resistor · treble cap
    N2   slope foot         slope resistor · bass cap · mid cap
    N3   treble-cap output  treble cap · treble-pot end lug
    OUT  stack output       treble-pot WIPER, alone
    N4   bass-cap output    bass cap · treble-pot TAP · bass-rheostat hot lug
    N5   bass-rheostat foot mid cap · fixed mid leg (to ground)
    COLD treble cold lug    treble-pot other end lug · treble bleed cap (to ground)

'bass-divider' — the two-knob network the brown-Tolex 6G4 and 6G5 sheets draw,
fed through a coupling capacitor from the plate. The treble pot spans the
treble-cap output and the slope foot as in the joined wiring, but the Bass
control is a DIVIDER from the slope foot to ground, not a rheostat in a ladder:
the bass capacitor bridges its upper section (slope foot to wiper) and a fixed
foot resistor bridges its lower section (wiper to ground):

    PLATE                   coupler's far end (not ground, not a stack node)
    IN   stack input        coupler · slope resistor · treble cap
    N2   slope foot         slope resistor · treble-pot end lug · bass cap
                            · bass-pot end lug
    N3   treble-cap output  treble cap · treble-pot other end lug
    OUT  stack output       treble-pot WIPER, alone
    N4   bass-cap output    bass cap · bass-pot WIPER · bass foot resistor
    GND                     bass-pot other end lug · bass foot resistor

'treble-cut' — the single-knob tweed control (kind 'single-knob'), the network
tonestack.js models as trebleCutElements: a series capacitor and a rheostat
bleeding treble from the signal node to ground.

    IN   signal node       cut capacitor's hot end (a plate, a coupler node or
                           the volume pot's top lug — whatever the amp feeds it
                           from; the gate asserts only that it is not ground)
    M    branch middle     cut capacitor · the pot's live lug(s)
    GND  the pot's other live lug

    Whether the capacitor or the pot sits nearer the signal node is arbitrary in
    a two-element series branch, and both orders are drawn in this corpus. A
    third pot lug may be strapped to one of the two nets or
    left unwired (the 6161/GA-40 idiom, waived in sch_open_pins.yaml). What the
    gate does insist on is that the WIPER sits on one of those two nets: a wiper
    on a third live net is a three-terminal blend, not a cut, and that is a
    different network — the 5D3, 5E3, 5F2-A, 5F10, 5G9, 6G2 and 6G3 tone pots
    divide between a treble path and a cut path.

'james' — the B-15N's printed bass/treble board (kind 'james'), fed from a
plate through its own coupler. Bass and treble are separate paths joined by a
link resistor between the two wipers:

    PLATE                   coupler's far end (not ground, not a board node)
    IN   board input        coupler · bass series resistor · treble cap
    BT   bass top           bass series resistor · bass-pot end lug · top cap
    BW   bass wiper         bass-pot WIPER · top cap · foot cap · link
    BF   bass foot          bass-pot other end lug · foot cap · foot resistor
                            (whose far end is ground)
    TT   treble top         treble cap · treble-pot end lug
    TF   treble foot        treble-pot other end lug · capacitor to ground
    OUT  board output       treble-pot WIPER · link

Coverage accounting
-------------------
A gate that walks only what it is handed reports zero problems for every
network nobody declared, which reads as verified and is not. So this file also
carries UNCHECKED_NETWORKS: one dated entry per drawn tone network this gate
cannot walk, with the reason. It is not documentation — it is enforced. Every
circuit whose meta.yaml declares a tone network must either be walked here or
be named there, and an entry naming a network that IS now walked fails as a
stale waiver. A new amp cannot land with an unwalked tone network and no entry.

Run from pipeline/:  python3 check_tonestack_wiring.py
                     python3 check_tonestack_wiring.py --selftest   # planted faults
"""
from __future__ import annotations

import re
import sys
import tempfile
import textwrap
from pathlib import Path

import yaml
from kiutils.schematic import Schematic

from sch_nets import Nets

ROOT = Path(__file__).resolve().parent.parent
CORPUS_JS = ROOT / "site" / "src" / "lib" / "corpus.js"

# Pot pin numbers in the cx:POT library symbol: 1 and 3 are the track ends,
# 2 is the wiper.
POT_ENDS = ("1", "3")
POT_WIPER = "2"
POT_TAP = "4"          # cx:POT_TAP only: the fixed tap into the element

# Every tone network this gate does not walk, keyed `<amp id>` or
# `<amp id>:<channel>`, with the reason it is out of reach. Enforced, not
# decorative: `audit_coverage()` fails on a circuit that declares a tone network
# and appears in neither the spec tables nor this one, and on an entry naming a
# network the spec tables now walk. Where an entry records a disagreement with
# the amp's own cited sheet it is a defect note, not a licence — the network
# stays out of the walked set until the drawing is repaired and declared.
UNCHECKED_NETWORKS = {
    # --- single-knob blends: the pot divides between a treble path and a cut
    # path, so its wiper sits on a third live net. tonestack.js models the cut
    # (trebleCutElements) but not the blend, and the two are different networks.
    "5b2": "Single-knob blend, the same arrangement as on the 5F2-A "
           "and 5F10: the 1 M tone pot's wiper sits on the 1 M volume pot's top lug "
           "at the 0.01 uF coupler node, one end bleeds to ground through 0.01 uF "
           "and the other reaches the volume wiper / V1B grid through 500 pF "
           "(undated Fender Princeton Amp sheet, items 5/10/11). No lab model.",
    "5b5": "Single-knob blend inside the interactive wiper-fed volume pair: the 1 M "
           "tone pot puts its wiper on Channel 2's 0.05 uF coupler / VR2 wiper node, "
           "reaches the shared V3A grid mixing bus through a 250 pF 600 V mica cap "
           "from one end, and bleeds to ground through 0.01 uF 600 V from the other "
           "(undated Fender PRO-AMP sheet, items 3/9/10). No lab model.",
    "5b3": "Single-knob blend inside the interactive wiper-fed volume pair: the 1 M "
           "tone pot runs from Channel 1's coupler/volume-wiper node through 500 pF "
           "to its CW lug and through 0.01 uF (600 V on page 2) to ground from its "
           "CCW lug, with its wiper on the shared V2A grid mixing bus (both pages). "
           "No lab model.",
    "5c5": "Single-knob blend inside the interactive wiper-fed volume pair: the 1 M "
           "tone pot runs from Channel 1's coupler node through 500 pF to one end and "
           "through 0.005 uF to ground from the other, with its wiper on the shared "
           "V3A grid mixing node (both pages). No lab model.",
    "5c3": "Single-knob blend inside the interactive wiper-fed volume pair: the 1 M "
           "tone pot divides between a 500 pF treble bypass from Channel 1's coupler "
           "node (CW lug) and a 0.005 uF · 600 V cut to ground (CCW lug), with its "
           "wiper on the shared V2A grid bus (both pages). No lab model.",
    "5c4": "Single-knob blend: the 1 M tone pot divides between a 500 pF treble path "
           "from the channel 1 coupler and a 0.005 uF cut path to ground, with its wiper "
           "feeding the mixed V3A grid. No lab model.",
    "5d2": "Passive dual-wiper blend (J-ED, both pages): C2 (0.02 uF) splits to "
           "C3 (220 pF) -> VR2 (1 M tone) -> C4 (0.005 uF) -> ground and to R5 "
           "(1 M fixed) -> VR1 (1 M volume) -> ground, with both wipers tied "
           "together to feed V1B's grid. No lab model.",
    "5d3": "Single-knob blend: the 1 M tone pot divides between a 500 pF treble path "
           "and a 0.005 uF cut path, with its wiper feeding the next grid. No lab model.",
    "5d5": "Single-knob blend as the 5D3 draws it: the 1 M tone pot divides between a "
           "500 pF mica treble path (from channel 1's coupler node) and a 0.005 uF cut "
           "path, with its wiper feeding the V3A grid bus. No lab model.",
    "5e2": "Pre-volume single-knob blend (E-EE, both pages): 500 pF from V1A's plate to "
           "one end of the 250 k tone pot, 0.005 uF from the other end to ground, and "
           "the tone wiper tied to the 1 M volume pot's top lug alongside the 100 k "
           "resistor from the 0.02 uF plate coupler. Distinct from the 5F2-A blend. No lab model.",
    "5d4": "Single-knob blend: the 1 M tone pot divides between a 500 pF treble path "
           "from the Channel 1 volume wiper and a 0.005 uF cut path to ground, with its "
           "wiper on the V3A grid mixing node. No lab model.",
    "5e3": "Single-knob blend inside the interactive volume pair: the 1 M tone pot "
           "runs from the instrument volume's wiper (the C1 coupler node) through 500 pF "
           "to one end and through 0.005 uF to ground from the other, with its wiper on "
           "the V2A grid line the two volumes' end lugs feed (the volumes are fed on their "
           "wipers). Drawn plate-to-PI-grid until the 2026-10-03 V1 audit found both "
           "drawings had it wrong (F-EE, both pages). No lab model.",
    "5e5": "Single-knob blend inside the interactive volume pair, the 5E3's network: "
           "the 1 M tone pot runs from the instrument volume's wiper (the C1 coupler "
           "node) through 500 pF mica to one end and through 0.005 uF to ground from "
           "the other, with its wiper on the V3A driver grid line fed by the two "
           "wiper-fed volume pots' end lugs. No lab model.",
    "5e9a": "Single-knob blend as the 5E3 and 5G9 draw it (500 pF treble path, "
            "0.005 uF cut), wiper on the mixing node feeding V2A's grid directly. "
            "No lab model.",
    "5g9": "Single-knob blend as the 5D3 draws it (500 pF treble path, 0.005 uF cut), "
           "wiper on the mixing node. No lab model.",
    "6g3:normal": "Single-knob blend, one per channel — the 6G3 draws the 5D3 network "
                  "twice with different cut capacitors. No lab model.",
    "6g3:bright": "The second of the 6G3's two single-knob blends (0.02 uF cut).",
    "5f10": "Single-knob blend: the 1 M tone pot's wiper sits on the volume's input lug, "
            "one end bleeds to ground through 0.005 uF and the other reaches the volume "
            "wiper through 500 pF (F-EF, both pages). Walked as a treble-cut until the "
            "2026-10-03 V1 audit found both drawings had it wrong. No lab model.",
    "5f2": "Single-knob blend, earlier than the 5F2-A: V1A's plate splits into "
           "0.02 uF through a 100 kOhm series resistor to the 1 MOhm volume top "
           "(where the 250 kOhm tone pot's wiper also sits) and 500 pF straight "
           "to one end of the tone pot; the other end returns to ground through "
           "0.005 uF (A-EF, both pages). No lab model.",
    "5f2a": "Single-knob blend, the 5F10's network: the 1 M tone pot's wiper sits on the "
            "volume's top lug with the coupler, one end bleeds to ground through 0.005 uF and "
            "the other reaches the volume wiper through 500 pF (K-EG, both pages). Plotted and "
            "walked as a treble-cut until a 2026-10-02 read, confirmed 2026-12-09, found both "
            "drawings had it wrong. No lab model.",
    "6g2": "Single-knob blend, the 5F10's network: the 1 M tone pot's wiper sits on the "
           "volume's top lug, one end bleeds to ground through 0.005 uF and the other "
           "reaches the volume wiper through 500 pF (H-FA, both pages). Walked as a "
           "treble-cut until the 2026-10-03 V1 audit found both drawings had it wrong. "
           "No lab model.",
    "6g10": "Single-knob blend, the 5F2-A and 5F10 network: the 1 M tone pot's wiper sits "
            "on the volume's top lug with the 0.02 uF coupler, one end bleeds to ground "
            "through 0.005 uF and the other reaches the volume wiper through 500 pF "
            "(D-FB schematic). No lab model.",
    "ga8-gibsonette": "Single-knob blend, the 5F10's network with a 0.0047 uF cut: the 1 M "
                      "linear tone pot's wiper sits on the volume's top lug, one end bleeds "
                      "to ground through 0.0047 uF and the other reaches the volume wiper "
                      "through 500 pF (the Gibson drawing lettered GA-8). No lab model.",
    "r12r": "Single-knob blend, the 5F10's network with a 500 kOhm tone pot, 0.002 uF "
            "treble path and 0.01 uF cut: the tone wiper sits on the 1 MOhm volume top "
            "lug, one end bleeds to ground through 0.01 uF and the other reaches the "
            "volume wiper through 0.002 uF (Ampeg R-12-R, May 1961). No lab model.",
    "ga40t": "Single-knob blend on the direct-coupled V2A/V2B plate mixer: 2 MOhm "
             "audio Tone pot (R25) hangs its wiper on the mixer node (R12/R24 220 kOhm "
             "into grounded R52 68 kOhm || C13 750 pF), with one end bleeding to ground "
             "through C12 (0.02 uF) and the other reaching V2B's plate through C11 "
             "(0.001 uF), plus fixed bridged-T shaping ahead of each channel's volume "
             "control. No lab model.",
    "ga40-first": "Symmetrical passive bridge single-knob Tone control between the "
                  "R13/R14 (270 kOhm) channel mixer and V3's grid (Gibson GA40 1954): "
                  "upper high-pass arm C7 (0.001 uF) into R17 (470 kOhm) to ground, "
                  "lower low-pass arm R15 (470 kOhm) into C8 (0.001 uF) to ground, "
                  "with R16 (2 MOhm linear) spanning the two branch outputs and its "
                  "wiper feeding V3's grid directly. No lab model.",
    "ga79": "Two identical per-channel passive bridged-T tilt controls ahead of the "
            "1 MOhm Volume pots (VR2, VR4): each channel runs V1 plate through 0.02 uF "
            "(CC1A/CC1B) into a 250 pF treble bridge (CT1A/CT1B) in parallel with two "
            "series 150 kOhm resistors (RT1A/RT2A, RT1B/RT2B), with 0.01 uF to ground "
            "(CB1A/CB1B) and the 2 MOhm Tone wiper (VR1/VR3) at the 150 kOhm midpoint; "
            "the Tone ends span tone-out/Volume-top (CCW, darker) and ground (CW, "
            "brighter). No lab model.",
    "ga30rvt": "Per-channel multi-stage voicing (Channel I and Channel II): a passive "
               "Bass network (0.001 uF high-pass across a 10 MOhm reverse-audio Bass "
               "pot and 68 kOhm resistor into 500 kOhm Loudness), a bridged-T Mid "
               "notch (500 pF across twin 150 kOhm resistors shunted by 0.01 uF into "
               "a 250 kOhm Mid rheostat), and a plate-to-cathode active Treble blend "
               "(1 MOhm 30% RA pot with grounded wiper, 0.022 uF to plate, 0.22 uF to "
               "cathode around V2). No lab model.",
    "s6424": "Two independent per-channel three-terminal 500 kOhm Tone dividers (R27 "
             "with C15 0.0033 uF on channel 1, R28 with C25 0.0033 uF on channel 2): "
             "each channel's Volume wiper feeds its Tone pot's top lug, the bottom lug "
             "bleeds to ground through 0.0033 uF, and the wiper feeds a 270 kOhm mixing "
             "resistor (R29/R30) into V2A's grid with a fixed 500 pF shunt (C17). No lab model.",
    "m1974": "Per-channel tone + volume on the Normal channel: 0.005 uF from the "
             "paralleled V1 anodes straight to the top of the 500 k volume pot, and 0.1 uF "
             "from the same anodes into one end of the 500 k tone pot, whose other end "
             "returns to the volume top through 100 k and whose wiper goes to chassis. The "
             "Tremolo channel carries its own 500 k tone and volume pots with joined wipers, "
             "fed through 0.005 uF capacitors, with 470 pF to the tone pot's top. No shared "
             "FMV stack and no lab model.",
    "dr504": "Plate-driven Hiwatt passive tone stack from the DR504 preamp page: "
             "100 kOhm slope resistor into two 0.047 uF caps (one to the middle/bass "
             "junction, one to ground), 1000 pF and 220 pF treble branch with 220 kOhm "
             "across the 220 kOhm linear treble pot, 22 kOhm down to a 100 kOhm linear "
             "middle rheostat shunted by 1000 pF, and a 470 kOhm log bass rheostat. "
             "No lab model.",
    "dr103-ab0309": "Plate-driven Hiwatt passive tone stack from the Issue 4 DR103 "
                    "preamp page (S/No. AB0309 Onwards): 100 kOhm slope resistor into "
                    "two 0.047 uF caps (one to the middle/bass junction, one to ground), "
                    "1000 pF and 220 pF treble branch with 220 kOhm across the 220 kOhm "
                    "linear treble pot, 22 kOhm down to a 100 kOhm linear middle rheostat "
                    "shunted by 1000 pF, and a 470 kOhm log bass rheostat. No lab model.",

    # --- networks the lab has no `kind` for at all.
    "6g6:bass": "Cathode-follower-fed network with a 1 MOhm bass leg bridged by two "
                "0.25 uF capacitors and a 56 kOhm resistor feeding a 25 kOhm-L Bass "
                "rheostat ahead of a 250 kOhm-A Volume pot, plus a post-V2B 100 kOhm-L "
                "Treble control. No lab model.",
    "6g6a:bass": "Cathode-follower-fed network with a 1 MOhm bass leg bridged by two "
                 "0.25 uF capacitors, a 100 pF + 27 kOhm treble branch and a 27 kOhm "
                 "series resistor into a 25 kOhm-L Bass rheostat, plus a 100 kOhm-L "
                 "Treble pot (0.02 uF to ground) downstream of V3B (A-FB both pages). "
                 "No lab model.",
    "6g6a:normal": "Tapped-ladder network on a 350 kOhm Treble pot with a 70 kOhm tap "
                   "(same shape and values as 6g6b:normal; A-FB both pages). Not yet "
                   "added to the lab preset table in site/src/lib/corpus.js.",
    "6g6b:bass": "Cathode-follower-fed network with a 1 MOhm bass leg bridged by two "
                 "0.25 uF capacitors and a 10 kOhm dropper paralleled by a 25 kOhm Bass "
                 "control, and the channel's Treble control sitting in the shared driver "
                 "bottle's own signal path. No lab model.",
    "6g8:normal": "AC-coupled tapped-treble network (0.05 uF input coupler, 220 kOhm "
                  "slope, 200 pF treble cap, 350 kOhm treble pot with 70 kOhm tap and "
                  "0.005 uF cold-lug bleed, 1 MOhm-D three-lug bass divider bridged by "
                  "0.001 uF and 0.01 uF over a 10 kOhm foot). No lab model yet.",
    "6g8:vibrato": "AC-coupled tapped-treble network on the Vibrato channel (0.05 uF "
                   "input coupler, 180 kOhm slope, 250 pF treble cap, 350 kOhm treble "
                   "pot with 70 kOhm tap and 0.005 uF cold-lug bleed, 1 MOhm-D three-lug "
                   "bass divider bridged by 0.001 uF and 0.01 uF over a 10 kOhm foot). "
                   "No lab model yet.",
    "6g8a:normal": "Tapped-treble ladder (100 kOhm slope, 250 pF treble, 350 kOhm-A "
                   "treble pot with 70 kOhm tap, 0.1 uF mid cap to tap, 0.05 uF bass "
                   "cap to 6.8 kOhm foot, 250 kOhm-A bass rheostat, 0.003 uF cold-lug "
                   "bleed). No lab model yet.",
    "6g8a:vibrato": "Second copy of the 6G8-A tapped-treble ladder on the Vibrato "
                    "channel (identical values to Normal). No lab model yet.",
    "ac10": "Tone is a post-inverter differential Top Cut control (250 kOhm log "
            "and 0.005 uF bridged between the two EL84 grid-drive lines after the "
            "0.05 uF coupling capacitors CC1 and CC2, JMI OS/008) — not a stack "
            "fed from one stage. No lab model.",
    "ac15": "Top Cut is a differential control (250 kOhm, 0.005 uF) bridged between the "
            "two EL84 grid-drive lines, after the 0.01 uF phase-inverter coupling "
            "capacitors, JMI OA/031 — not a stack fed from one stage. No lab model.",
    "ac30": "The Cut control is a differential top cut (250 kOhm, 0.0047 uF) bridged "
            "between the two EL84 grid-drive lines, after the 0.15 uF phase-inverter "
            "coupling capacitors (C6 and C9). No lab model.",
    "ac30-top": "Cathode-follower-driven Top Boost Treble/Bass network (JMI OS/010: "
                "100 kOhm slope, 50 pF treble cap, 1 MOhm log Treble pot, two 0.022 uF "
                "caps, and a 1 MOhm log Bass pot wired as a three-terminal divider to "
                "ground across the 10 kOhm foot resistor rather than as a strapped "
                "rheostat), plus the post-inverter differential Cut (250 kOhm, "
                "0.0047 uF). No lab model.",
    "s1483": "One passive Treble + Bass + Volume network per channel, drawn twice "
             "between V1 and V2A (factory sheet 185.11030): two series 220 kOhm "
             "resistors (R13/R14, R17/R18) with two 0.0022 uF shunt caps into a "
             "1 MOhm Treble rheostat (R15, R16, pin 1 open), followed by a 1 MOhm "
             "Bass pot (R22, R19) bridged by 0.0015 uF and 0.006 uF over a 100 kOhm "
             "foot resistor (R21, R20) into a 1 MOhm Volume pot (R26, R27) and "
             "330 kOhm mixing resistor (R28, R29). No lab model.",
    "s1484": "One Bass + Treble network per channel, the same network drawn twice between "
             "V1 and V2: 100 kOhm into a 1 MOhm Bass pot bridged by 0.0015 uF and 0.02 uF "
             "with a 68 kOhm foot, 100 kOhm from the Bass wiper to the top of the Volume "
             "control, and a 1 MOhm Treble pot whose top takes 680 pF from the network's "
             "input, whose foot goes to ground through 0.01 uF and whose wiper is that same "
             "Volume-top node (all three Treble terminals used; factory sheet 185.11040). "
             "No lab model.",
    "s1485": "Same per-channel Bass + Treble network as s1484, drawn twice between V1 and "
             "V2 (100 kOhm into 1 MOhm Bass bridged by 0.0015 uF and 0.02 uF with a 68 kOhm "
             "foot, 100 kOhm from Bass wiper to Volume top, and 1 MOhm Treble fed by 680 pF "
             "with 0.01 uF to ground and wiper to Volume top). No lab model.",
    "g12:channel 1": "James PEC board, but the channel-1 coupler feeds the Intensity "
                     "rheostat and the CL1110-M LDR before the board input, so the "
                     "coupler does not land on the board. Channel 2 is walked.",
    "5c8": "Plate-driven two-knob Treble/Bass network off V3 (6J5) plate (both pages): "
           "250 pF feeds the 1 MOhm Treble pot (0.005 uF shunt to ground, wiper to V4A "
           "grid), while 0.05 uF feeds a 1 MOhm leak to ground and two series 250 kOhm "
           "resistors into V4A grid whose midpoint drops through 47 kOhm into 0.005 uF "
           "shunted by the 2 MOhm Bass rheostat (CW lug open). No lab model.",
    "5d8": "Wide-panel tweed cathode-follower treble/bass network (Fender drawing F-ED): "
           "220 pF feeds the 1 MOhm Treble pot (0.003 uF shunt to ground), while 0.1 uF feeds "
           "a 270 kOhm leak and a 270 kOhm series resistor into a 2 MOhm Bass pot bridged by "
           "100 pF (hot to wiper) and 0.0047 uF (wiper to cold) over a 56 kOhm foot resistor, "
           "with 270 kOhm linking Bass wiper to Treble wiper. No lab model.",
    "b15nf": "Two identical passive Bass + Treble boards (one per channel), related to "
             "the B-15N James board but with a difference the james model does not "
             "represent: a 270 kOhm resistor shunts the Bass wiper node to ground. "
             "No lab model.",
    "b15nc": "Per-channel James/Baxandall bass+treble network between V1A/V2A and "
             "V1B/V2B (sheet 1164): 220 kOhm into a 1 MOhm Bass pot bridged by "
             "0.001 uF and 0.01 uF with a 22 kOhm foot, 470 pF into a 1 MOhm "
             "Treble pot with a 0.0047 uF foot, and a 120 kOhm wiper link — plus "
             "an extra 270 kOhm shunt resistor from the Bass wiper node to ground "
             "(middle digit smudged on channel 2). The site's James lab model "
             "does not include that shunt resistor.",
    "6g16:normal": "Tapped-treble two-knob ladder on the Normal channel (100 kOhm slope, "
                   "250 pF treble, 350 kOhm-A Treble pot with a 70 kOhm tap bled to ground "
                   "through 0.005 uF, 0.1 uF to the tap and 250 kOhm-A Bass rheostat, "
                   "0.05 uF and 6.8 kOhm foot; D-FC pages 1 and 3). No lab model yet.",
    "6g16:bright": "The second of the 6G16's two tapped-treble ladders, on the Bright "
                   "channel (identical values; the 47 pF bright cap sits across the "
                   "1 MOhm-A Volume control after the stack). No lab model yet.",
    "or120": "James-style Bass + Treble network ahead of the Volume pot (100 kOhm into "
             "1 MOhm log Bass bridged by 0.0022 uF and 0.022 uF over 22 kOhm; 0.0015 uF into "
             "Treble pot of unprinted value over 0.01 uF; 100 kOhm linking the two wipers "
             "to the top of the 1 MOhm log Volume pot) plus a 6-position FAC series-cap "
             "selector after V1B. No lab model.",
    "6g13a": "Tapped-treble ladder on both channels (100 kOhm slope, 250 pF treble, "
             "350 kOhm / 70 kOhm tap Treble pot, 0.003 uF cold-lug bleed, 0.1 uF to "
             "tap, 0.02 uF to 6.8 kOhm Bass foot, 250 kOhm-A Bass rheostat; K-FJ). "
             "Same topology as 6G6-B Normal; no corpus.js preset yet.",
    "j12": "Single-knob blend, the same Ampeg network as the R-12-R: the 500 kOhm tone "
           "wiper sits on the 1 MOhm volume top lug, one end bleeds to ground through "
           "0.01 uF and the other reaches the volume wiper through 0.002 uF (Ampeg "
           "J-12, July 1961). No lab model.",
    "s6400": "Single-knob treble cut with a fixed midpoint shunt off V1A's plate: "
             "0.01 uF (CT1) from V1A's plate into the junction of a 0.001 uF fixed "
             "capacitor to ground (CT2) and a 500 kOhm rheostat to ground (VR2) "
             "(Valco Model 6400). No lab model.",
    "ac50": "Cathode-follower-driven Vox Top Boost treble/bass stack (OS/044): 47 pF "
            "treble cap, 100 kOhm slope resistor (R10) into two 0.022 uF caps (C6, C7), "
            "1 MOhm log Treble pot (VR2) and a 1 MOhm log Bass pot (VR3) wired as a "
            "three-terminal divider (one end on Treble cold / C6, the other grounded, "
            "wiper on C7 with R11 10 kOhm shunting wiper to ground) rather than a "
            "two-terminal ladder rheostat. No lab model.",
    "ac100": "Vox Top Boost cathode-follower two-knob tone network (JMI OS/036): "
             "50 pF treble cap (C7) to 1 MOhm log Treble (RV2), 100 kOhm slope (R12) "
             "into two 0.022 uF caps (C5, C6), and 1 MOhm log Bass (RV3) wired as a "
             "three-terminal divider from RV2 cold / C6 to ground with its wiper on "
             "the C5 / 10 kOhm (R11) junction. No lab model.",
    "ac50-mk3": "Two identical Vox-style cathode-follower Treble/Bass networks (one per "
                "channel, off V2B and V6B cathodes): 47 pF silver mica to 1 MOhm linear "
                "Treble, 100 kOhm slope resistor into two 0.022 uF capacitors (one to the "
                "Treble cold / Bass end junction, one to the 1 MOhm log Bass wiper over a "
                "10 kOhm foot resistor to ground; JMI OS/072). No lab preset yet.",
    "5c2": "Single-knob blend after V1B (G-DH): the 1 M tone pot's wiper sits "
           "on the 1 M volume pot's top lug with the 0.02 uF coupler, one end "
           "bleeds to ground through 0.005 uF and the other reaches the volume "
           "wiper and 6V6 grid through 500 pF. No lab model.",
    "b12xt": "Two identical passive James Bass + Treble networks (one per channel, "
             "between V4A/V5B and the vibrato/mix outputs: 220 kOhm into 1 MOhm Bass "
             "bridged by 0.001 uF and 0.01 uF over 22 kOhm, 470 pF into 1 MOhm Treble "
             "over 0.0047 uF, 120 kOhm wiper link; Ampeg 5-67 sheet). Not yet added "
             "to the site's James lab preset table in site/src/lib/corpus.js.",
    "b15s": "Two identical passive PEC NO. 6470000 James Bass + Treble networks (one per "
            "channel, after V1B and V2B: 220 kOhm into 1 MOhm log Bass bridged by 0.001 uF "
            "and 0.01 uF over 22 kOhm, 470 pF into 1 MOhm log Treble over 0.0047 uF, "
            "120 kOhm wiper link; Ampeg DWG. NO. 06400). Not yet added to the site's "
            "James lab preset table in site/src/lib/corpus.js.",
    "ac80": "Cathode-follower-driven Top Boost Treble/Bass network (JMI OS/036: "
            "100 kOhm slope R11, 50 pF treble cap C6, 1 MOhm log Treble pot RV2, "
            "two 0.022 uF caps C7/C8, and a 1 MOhm log Bass pot RV3 wired as a "
            "three-terminal divider to ground across the 10 kOhm foot resistor R12 "
            "rather than as a strapped rheostat). No lab model.",
    "ga77": "Cathode-follower-driven Treble/Bass network (Gibson GA-77 Vanguard: "
            "100 kOhm slope, 50 pF treble cap, 1 MOhm Treble pot, two 0.02 uF "
            "caps, and a 1 MOhm Bass pot wired as a three-terminal divider to "
            "ground across the 10 kOhm foot resistor — the predecessor of the "
            "AC30 Top Boost stack), plus Channel 2's 2 MOhm single-knob blend "
            "(500 pF treble bypass and 0.005 uF cut). No lab model.",
    "ga30": "Series-rheostat single-knob tone network between the passive 100 kOhm "
            "mixer and V3A's grid (undated Gibson GA-30 schematic): 250 pF fixed "
            "treble bypass (C7) in parallel with a 2 MOhm rheostat (VR3, CW lug "
            "open) in series with 0.05 uF (C6), with no drawn DC grid leak on "
            "V3A. No lab model.",
}


def _parse_table(src: str, name: str) -> list:
    m = re.search(r"const " + name + r" = \[(.*?)\n\];", src, re.S)
    if not m:
        raise SystemExit(f"check_tonestack_wiring: {name} not found in corpus.js")
    # Whole-line `//` comments first: an entry that opens with one used to fall
    # out of the block pattern silently, and a spec this gate never parses is a
    # drawing this gate never walks while the summary still says zero failures.
    # That is how the 5F2-A — a *plotted* preset — went unwalked from the day it
    # landed. The count assertion below is what makes the silence impossible.
    body_src = "\n".join(ln for ln in m.group(1).split("\n") if not ln.lstrip().startswith("//"))
    specs = []
    for block in re.findall(r"\{\s*\n?\s*id: '([^']+)', kind: '([^']+)',(.*?)\n  \},", body_src, re.S):
        amp, kind, body = block
        refs = {}
        rm = re.search(r"refs: \{([^}]*)\}", body)
        if rm:
            for k, v in re.findall(r"(\w+): '([^']+)'", rm.group(1)):
                refs[k] = v
        mid = None
        mm = re.search(r"midLeg: \{ kind: '([^']+)'(?:, ref: '([^']+)')? \}", body)
        if mm:
            mid = (mm.group(1), mm.group(2))
        wm = re.search(r"wiring: '([^']+)'", body)
        wiring = wm.group(1) if wm else "joined"
        cm = re.search(r"channel: '([^']+)'", body)
        specs.append({"id": amp, "kind": kind, "refs": refs, "midLeg": mid,
                      "wiring": wiring, "channel": cm.group(1) if cm else None})
    written = len(re.findall(r"^\s*id: '", body_src, re.M))
    if written != len(specs):
        raise SystemExit(f"check_tonestack_wiring: {name} declares {written} entr(ies) but "
                         f"{len(specs)} parsed — an entry this gate cannot read is a "
                         "network it silently does not walk. Fix the table's shape.")
    return specs


def load_specs() -> list:
    """Every tone-stack network the site's tables declare: the published
    presets (TONE_STACK_SPECS) plus the read-but-not-plotted networks
    (TONE_STACK_GATE_EXTRAS), straight out of corpus.js."""
    src = CORPUS_JS.read_text(encoding="utf-8")
    specs = _parse_table(src, "TONE_STACK_SPECS")
    if not specs:
        raise SystemExit("check_tonestack_wiring: parsed no presets out of TONE_STACK_SPECS")
    extras = _parse_table(src, "TONE_STACK_GATE_EXTRAS")
    if not extras:
        raise SystemExit("check_tonestack_wiring: parsed no entries out of TONE_STACK_GATE_EXTRAS")
    return specs + extras


class Fail(Exception):
    pass


def _pairing(nets, ref_a, ref_b, label):
    """Two two-pin parts sharing exactly one net: returns (shared, other_a, other_b)."""
    a = [nets.pin(ref_a, "1"), nets.pin(ref_a, "2")]
    b = [nets.pin(ref_b, "1"), nets.pin(ref_b, "2")]
    shared = [x for x in a if x in b]
    if len(shared) != 1:
        raise Fail(f"{label}: {ref_a} and {ref_b} share {len(shared)} nets, expected exactly 1")
    s = shared[0]
    return s, next(x for x in a if x != s), next(x for x in b if x != s)


def _pot(nets, ref, want_ends, wiper_net, label):
    """A pot whose two end lugs sit on `want_ends` (either way round) and whose
    wiper sits on `wiper_net`."""
    ends = {nets.pin(ref, p) for p in POT_ENDS}
    if ends != set(want_ends):
        raise Fail(f"{label}: {ref} end lugs are not on the two expected nets")
    if nets.pin(ref, POT_WIPER) != wiper_net:
        raise Fail(f"{label}: {ref} wiper is not on the stack output net")


def _sheet(amp: str, path=None) -> Path:
    """The sheet a walker reads: the amp's own, or an override (the self-test
    hands in a planted-fault copy)."""
    return Path(path) if path else ROOT / "amps" / amp / "schematic.kicad_sch"


def _bass_rheostat(nets, amp: str, ref: str, n4, out):
    """The bass pot as a rheostat from N4 to the foot; returns the foot node.

    Two wirings are the same rheostat. Schematic pages strap the wiper to one
    end lug. Layout pages often leave one end lug bare (waived in
    sch_open_pins.yaml), so the wiper and the other end lug carry the circuit."""
    wiper = nets.pin(ref, POT_WIPER)
    ends = [nets.pin(ref, p) for p in POT_ENDS]
    if wiper == out:
        raise Fail(f"{amp}: bass pot {ref} wiper reaches the output — "
                   "that is the joined wiring, not the ladder the preset claims")
    members = nets.nets()
    live = [e for e in ends if len(members.get(e, ())) > 1]
    if len(members.get(wiper, ())) < 2:
        raise Fail(f"{amp}: bass pot {ref} wiper is not connected")
    if len(live) == 2 and wiper not in ends:
        raise Fail(f"{amp}: bass pot {ref} wiper is not strapped — the "
                   "sheet draws a rheostat, so the wiper ties to one end of its track")
    if not live or len(set(live) | {wiper}) != 2:
        raise Fail(f"{amp}: bass pot {ref} is wired neither as a strapped rheostat "
                   "nor with one live end lug and one bare end lug")
    if n4 not in (*live, wiper):
        raise Fail(f"{amp}: bass pot {ref} does not sit on the bass-cap node")
    return next(x for x in (*live, wiper) if x != n4)


def check_ladder(amp: str, spec: dict, path=None) -> list:
    """The published-sheet wiring: treble-wiper-only output, bass rheostat,
    mid cap into the mid pot's wiper (or onto the fixed leg's top)."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])

        # IN / N2 / N3 from the slope resistor and the treble cap.
        node_in, n2, n3 = _pairing(nets, r["slope"], r["trebleCap"], amp)
        # Some sheets pad the treble control with a resistor between the treble
        # capacitor and the pot's hot lug (the AA864's Bass Instrument channel
        # puts 250 kOhm above a 50 kOhm pot). Where a preset declares one, the
        # stack's N3 is the far side of it.
        if "trebleSeries" in r:
            ts = [nets.pin(r["trebleSeries"], "1"), nets.pin(r["trebleSeries"], "2")]
            if n3 not in ts:
                raise Fail(f"{amp}: treble series resistor {r['trebleSeries']} is not fed "
                           f"from the treble cap {r['trebleCap']}")
            n3 = next(x for x in ts if x != n3)
        # N4 hangs off the bass cap, which must be fed from N2.
        bc = [nets.pin(r["bassCap"], "1"), nets.pin(r["bassCap"], "2")]
        if n2 not in bc:
            raise Fail(f"{amp}: bass cap {r['bassCap']} is not fed from the slope foot")
        n4 = next(x for x in bc if x != n2)

        # Treble pot: end lugs on N3 and N4, wiper = the output, alone.
        out = nets.pin(r["treblePot"], POT_WIPER)
        _pot(nets, r["treblePot"], (n3, n4), out, amp)

        # Bass pot: a rheostat from N4 down to N5.
        n5 = _bass_rheostat(nets, amp, r["bassPot"], n4, out)

        if "midPot" in r:
            pins = {p: nets.pin(r["midPot"], p) for p in ("1", "2", "3")}
            ends = {pins["1"], pins["3"]}
            if n5 not in ends:
                raise Fail(f"{amp}: mid pot {r['midPot']} end lug is not on the bass-rheostat foot")
            cold_end = next(x for x in ends if x != n5)
            if "midCap" in r:
                mc = [nets.pin(r["midCap"], "1"), nets.pin(r["midCap"], "2")]
                if n2 not in mc:
                    raise Fail(f"{amp}: mid cap {r['midCap']} is not fed from the slope foot")
                mnode = next(x for x in mc if x != n2)
                if pins[POT_WIPER] != mnode:
                    raise Fail(f"{amp}: mid cap {r['midCap']} does not land on the mid pot's "
                               "wiper — the sheet feeds the wiper, not an end lug")
            # The cold end returns to ground, directly or (5F6) through the
            # presence pot in the stack's ground leg.
            if (spec["midLeg"] or ("", ""))[0] == "series":
                ref = spec["midLeg"][1]
                if cold_end not in {nets.pin(ref, p) for p in ("1", "2", "3")}:
                    raise Fail(f"{amp}: mid pot {r['midPot']} does not reach {ref}")
                if gnd not in {nets.pin(ref, p) for p in ("1", "2", "3")}:
                    raise Fail(f"{amp}: {ref} does not reach ground")
            elif cold_end != gnd:
                raise Fail(f"{amp}: mid pot {r['midPot']} cold end is not grounded")
        elif spec["midLeg"]:
            kind, ref = spec["midLeg"]
            if "midCap" in r:
                mc = [nets.pin(r["midCap"], "1"), nets.pin(r["midCap"], "2")]
                if {n2, n5} != set(mc):
                    raise Fail(f"{amp}: mid cap {r['midCap']} does not run from the slope "
                               "foot to the bass-rheostat foot")
            if kind == "fixed":
                legs = {nets.pin(ref, "1"), nets.pin(ref, "2")}
                if legs != {n5, gnd}:
                    raise Fail(f"{amp}: mid-leg resistor {ref} does not run from the "
                               "bass-rheostat foot to ground")
            elif kind == "ground" and n5 != gnd:
                raise Fail(f"{amp}: the bass-rheostat foot is not grounded")

        distinct = [node_in, n2, n3, out, n4, n5]
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-stack nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def check_tapped_ladder(amp: str, spec: dict, path=None) -> list:
    """The 6G6-B Normal channel: a ladder whose bass capacitor lands on the
    treble pot's TAP (cx:POT_TAP pin 4), the pot's cold end lug bled to ground
    through its own capacitor, a bass rheostat down to a fixed mid leg."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])
        node_in, n2, n3 = _pairing(nets, r["slope"], r["trebleCap"], amp)
        bc = [nets.pin(r["bassCap"], "1"), nets.pin(r["bassCap"], "2")]
        if n2 not in bc:
            raise Fail(f"{amp}: bass cap {r['bassCap']} is not fed from the slope foot")
        n4 = next(x for x in bc if x != n2)

        tp = r["treblePot"]
        if POT_TAP not in nets.pins.get(tp, {}):
            raise Fail(f"{amp}: treble pot {tp} has no tap pin — a tapped ladder needs the "
                       "four-terminal cx:POT_TAP symbol")
        ends = {nets.pin(tp, p) for p in POT_ENDS}
        out = nets.pin(tp, POT_WIPER)
        tap = nets.pin(tp, POT_TAP)
        if n3 not in ends:
            raise Fail(f"{amp}: treble pot {tp} has no end lug on the treble cap")
        cold = next(x for x in ends if x != n3)
        if tap != n4:
            raise Fail(f"{amp}: treble pot {tp} TAP is not on the bass-cap node — the sheet "
                       "lands the bass capacitor on the tap, not on an end lug")
        if cold in (node_in, n2, n3, n4, out, gnd):
            raise Fail(f"{amp}: treble pot {tp} cold end lug is not its own node — the sheet "
                       "bleeds it to ground through a capacitor, it is not tied to the stack")
        bleed = [nets.pin(r["trebleBleedCap"], "1"), nets.pin(r["trebleBleedCap"], "2")]
        if set(bleed) != {cold, gnd}:
            raise Fail(f"{amp}: treble bleed cap {r['trebleBleedCap']} does not run from "
                       f"{tp}'s cold end lug to ground")

        # Bass pot: a rheostat from N4 down to N5.
        n5 = _bass_rheostat(nets, amp, r["bassPot"], n4, out)

        mc = [nets.pin(r["midCap"], "1"), nets.pin(r["midCap"], "2")]
        if {n2, n5} != set(mc):
            raise Fail(f"{amp}: mid cap {r['midCap']} does not run from the slope foot to "
                       "the bass-rheostat foot")
        kind, ref = spec["midLeg"] or ("", "")
        if kind != "fixed":
            raise Fail(f"{amp}: a tapped ladder declares a fixed mid leg")
        legs = {nets.pin(ref, "1"), nets.pin(ref, "2")}
        if legs != {n5, gnd}:
            raise Fail(f"{amp}: mid-leg resistor {ref} does not run from the bass-rheostat "
                       "foot to ground")

        distinct = [node_in, n2, n3, out, n4, n5, cold]
        if gnd in distinct:
            raise Fail(f"{amp}: a tone-stack node is grounded")
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-stack nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def check_bass_divider(amp: str, spec: dict, path=None) -> list:
    """The brown-Tolex 6G4/6G5 two-knob network: coupler into the stack, treble
    pot across the treble-cap output and the slope foot, the Bass control a
    divider from the slope foot to ground with the bass capacitor across its
    upper section and a fixed foot resistor across its lower one."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])
        node_in, n2, n3 = _pairing(nets, r["slope"], r["trebleCap"], amp)
        if "coupler" in r:
            cp = [nets.pin(r["coupler"], "1"), nets.pin(r["coupler"], "2")]
            if node_in not in cp:
                raise Fail(f"{amp}: coupler {r['coupler']} does not feed the stack input")
            plate = next(x for x in cp if x != node_in)
            if plate == gnd:
                raise Fail(f"{amp}: coupler {r['coupler']} is grounded on its far side")
            if plate in (n2, n3):
                raise Fail(f"{amp}: coupler {r['coupler']} is shorted across the stack")
            if len(nets.nets().get(plate, ())) < 2:
                raise Fail(f"{amp}: coupler {r['coupler']} reaches nothing on its far side")
        bc = [nets.pin(r["bassCap"], "1"), nets.pin(r["bassCap"], "2")]
        if n2 not in bc:
            raise Fail(f"{amp}: bass cap {r['bassCap']} is not fed from the slope foot")
        n4 = next(x for x in bc if x != n2)

        out = nets.pin(r["treblePot"], POT_WIPER)
        _pot(nets, r["treblePot"], (n3, n2), out, amp)

        bends = {nets.pin(r["bassPot"], p) for p in POT_ENDS}
        if bends != {n2, gnd}:
            raise Fail(f"{amp}: bass pot {r['bassPot']} does not run from the slope foot "
                       "to ground — the sheet draws it as a divider, one end lug on each")
        if nets.pin(r["bassPot"], POT_WIPER) != n4:
            raise Fail(f"{amp}: bass pot {r['bassPot']} wiper is not on the bass cap's "
                       "far end — the sheet hangs the bass capacitor on the wiper")
        foot = {nets.pin(r["bassFoot"], "1"), nets.pin(r["bassFoot"], "2")}
        if foot != {n4, gnd}:
            raise Fail(f"{amp}: bass foot resistor {r['bassFoot']} does not run from the "
                       "bass wiper to ground")

        distinct = [node_in, n2, n3, out, n4]
        if gnd in distinct:
            raise Fail(f"{amp}: a tone-stack node is grounded")
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-stack nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def check_split(amp: str, spec: dict, path=None) -> list:
    """The 5F4's split network: two branches off the follower, recombined."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])

        # IN from the treble cap and the bass-branch coupler, which share it.
        node_in, n3, n2 = _pairing(nets, r["trebleCap"], r["bassCoupler"], amp)

        # Treble branch: pot from N3 down to the shunt-cap node, wiper = OUT.
        sc = [nets.pin(r["trebleShuntCap"], "1"), nets.pin(r["trebleShuntCap"], "2")]
        if gnd not in sc:
            raise Fail(f"{amp}: treble shunt cap {r['trebleShuntCap']} does not reach ground")
        n5 = next(x for x in sc if x != gnd)
        out = nets.pin(r["treblePot"], POT_WIPER)
        _pot(nets, r["treblePot"], (n3, n5), out, amp)

        # Bass branch: N2 carries the leak to ground and the series resistor.
        sh = [nets.pin(r["bassShunt"], "1"), nets.pin(r["bassShunt"], "2")]
        if set(sh) != {n2, gnd}:
            raise Fail(f"{amp}: bass-branch leak {r['bassShunt']} does not run from the "
                       "coupler node to ground")
        se = [nets.pin(r["bassSeries"], "1"), nets.pin(r["bassSeries"], "2")]
        if n2 not in se:
            raise Fail(f"{amp}: bass-branch series resistor {r['bassSeries']} is not fed "
                       "from the coupler node")
        w = next(x for x in se if x != n2)

        # The branch injects at the bass pot's WIPER; one end lug is grounded,
        # the other carries the 0.005 µF leg.
        if nets.pin(r["bassPot"], POT_WIPER) != w:
            raise Fail(f"{amp}: the bass branch does not land on {r['bassPot']}'s wiper — "
                       "the sheet injects at the wiper, not an end lug")
        bends = {nets.pin(r["bassPot"], p) for p in POT_ENDS}
        if gnd not in bends:
            raise Fail(f"{amp}: neither end lug of {r['bassPot']} is grounded")
        n6 = next(x for x in bends if x != gnd)
        lc = [nets.pin(r["bassLegCap"], "1"), nets.pin(r["bassLegCap"], "2")]
        if set(lc) != {n6, gnd}:
            raise Fail(f"{amp}: bass leg cap {r['bassLegCap']} does not run from "
                       f"{r['bassPot']}'s far end lug to ground")

        # Recombination: 220k from the injection node to the treble wiper.
        os_ = [nets.pin(r["outSeries"], "1"), nets.pin(r["outSeries"], "2")]
        if set(os_) != {w, out}:
            raise Fail(f"{amp}: series resistor {r['outSeries']} does not run from the "
                       "bass injection node to the stack output")

        distinct = [node_in, n2, n3, out, w, n5, n6]
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-network nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def _two(nets, ref):
    return [nets.pin(ref, "1"), nets.pin(ref, "2")]


def check_james(amp: str, spec: dict, path=None) -> list:
    """The B-15N's printed board: coupler into the board, a bass pot bridged by
    a capacitor across each half of its track, a treble pot between a series
    capacitor and a capacitor to ground, and a link from the bass wiper to the
    treble wiper, which is the output."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])

        # IN is the one net the coupler, the bass series resistor and the treble
        # cap all share.
        node_in, bt, tt = _pairing(nets, r["bassSeries"], r["trebleCap"], amp)
        cp = _two(nets, r["coupler"])
        if node_in not in cp:
            raise Fail(f"{amp}: coupler {r['coupler']} does not feed the board input")
        plate = next(x for x in cp if x != node_in)
        if plate == gnd:
            raise Fail(f"{amp}: coupler {r['coupler']} is grounded on its far side")
        if len(nets.nets().get(plate, ())) < 2:
            raise Fail(f"{amp}: coupler {r['coupler']} reaches nothing on its far side")

        # Bass pot: one end lug on the series resistor's far end, the other on
        # the foot; the foot resistor runs from there to ground.
        bends = {nets.pin(r["bassPot"], p) for p in POT_ENDS}
        if bt not in bends:
            raise Fail(f"{amp}: bass pot {r['bassPot']} is not fed from the series "
                       f"resistor {r['bassSeries']}")
        bf = next(x for x in bends if x != bt)
        if set(_two(nets, r["bassFoot"])) != {bf, gnd}:
            raise Fail(f"{amp}: foot resistor {r['bassFoot']} does not run from "
                       f"{r['bassPot']}'s bottom lug to ground")
        bw = nets.pin(r["bassPot"], POT_WIPER)
        if set(_two(nets, r["bassTopCap"])) != {bt, bw}:
            raise Fail(f"{amp}: capacitor {r['bassTopCap']} does not bridge "
                       f"{r['bassPot']}'s top lug and wiper")
        if set(_two(nets, r["bassFootCap"])) != {bf, bw}:
            raise Fail(f"{amp}: capacitor {r['bassFootCap']} does not bridge "
                       f"{r['bassPot']}'s bottom lug and wiper")

        # Treble pot: top lug on the treble cap, bottom lug on a capacitor to
        # ground, wiper = the board output.
        tf_cap = _two(nets, r["trebleFootCap"])
        if gnd not in tf_cap:
            raise Fail(f"{amp}: treble foot capacitor {r['trebleFootCap']} does not reach ground")
        tf = next(x for x in tf_cap if x != gnd)
        out = nets.pin(r["treblePot"], POT_WIPER)
        _pot(nets, r["treblePot"], (tt, tf), out, amp)

        # The link joins the two wipers.
        if set(_two(nets, r["link"])) != {bw, out}:
            raise Fail(f"{amp}: link {r['link']} does not run from {r['bassPot']}'s wiper "
                       f"to {r['treblePot']}'s wiper")

        distinct = [plate, node_in, bt, bw, bf, tt, tf, out]
        if gnd in distinct:
            raise Fail(f"{amp}: a tone-board node is grounded")
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-board nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def check_treble_cut(amp: str, spec: dict, path=None) -> list:
    """The single-knob tweed cut: a capacitor and a rheostat in series from the
    signal node to ground. Either element may sit nearer the signal — a
    two-element series branch has no order — so the gate finds the branch rather
    than assuming one."""
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])
        cap = [nets.pin(r["cutCap"], "1"), nets.pin(r["cutCap"], "2")]
        pot = {p: nets.pin(r["tonePot"], p) for p in ("1", "2", "3")}
        live = [n for n in pot.values() if n in cap and n != gnd]
        if not live:
            raise Fail(f"{amp}: tone pot {r['tonePot']} does not touch the cut capacitor "
                       f"{r['cutCap']}")
        mid = live[0]
        if gnd in cap:
            # Pot on the signal side, capacitor to ground (e.g. OS/005 Channel II).
            other = [n for n in dict.fromkeys(pot.values())
                     if n != mid and len(nets.nets().get(n, ())) > 1]
            if not other:
                raise Fail(f"{amp}: tone pot {r['tonePot']} does not reach a signal node")
            if gnd in other:
                raise Fail(f"{amp}: cut capacitor {r['cutCap']} runs to ground alongside "
                           f"a grounded {r['tonePot']} lug")
            if len(other) > 1:
                raise Fail(f"{amp}: tone pot {r['tonePot']} reaches more than one live "
                           "net outside the cut branch")
            node_in = other[0]
            allowed = (mid, node_in)
        else:
            # Capacitor on the signal side, pot to ground.
            node_in = next(x for x in cap if x != mid)
            if node_in == gnd:
                raise Fail(f"{amp}: the cut branch's signal end is grounded")
            if gnd not in pot.values():
                raise Fail(f"{amp}: tone pot {r['tonePot']} does not reach ground")
            allowed = (mid, gnd)
        if pot[POT_WIPER] not in allowed:
            raise Fail(f"{amp}: tone pot {r['tonePot']} wiper is on a third live net — "
                       "that is a treble/cut blend, not the cut this preset claims")
        # A third lug may be strapped to either end of the branch or left
        # unwired (a waived open pin), but never taken anywhere else.
        stray = [p for p, n in pot.items() if n not in allowed
                 and len(nets.nets().get(n, ())) > 1]
        if stray:
            raise Fail(f"{amp}: tone pot {r['tonePot']} lug(s) {', '.join(sorted(stray))} "
                       "are wired outside the cut branch")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


def check(amp: str, spec: dict, path=None) -> list:
    if spec["kind"] == "single-knob":
        return check_treble_cut(amp, spec, path)
    if spec["kind"] == "split":
        return check_split(amp, spec, path)
    if spec["kind"] == "james":
        return check_james(amp, spec, path)
    if spec.get("wiring") == "ladder":
        return check_ladder(amp, spec, path)
    if spec.get("wiring") == "tapped-ladder":
        return check_tapped_ladder(amp, spec, path)
    if spec.get("wiring") == "bass-divider":
        return check_bass_divider(amp, spec, path)
    path = _sheet(amp, path)
    if not path.exists():
        return [f"{amp}: no schematic.kicad_sch"]
    nets = Nets(path)
    r = spec["refs"]
    problems = []
    try:
        gnd = nets.at(*nets.labels["GND"][0])

        # IN / N2 / N3 from the slope resistor and the treble cap.
        node_in, n2, n3 = _pairing(nets, r["slope"], r["trebleCap"], amp)
        # N4 hangs off the bass cap, which must be fed from N2.
        bc = [nets.pin(r["bassCap"], "1"), nets.pin(r["bassCap"], "2")]
        if n2 not in bc:
            raise Fail(f"{amp}: bass cap {r['bassCap']} is not fed from the slope foot")
        n4 = next(x for x in bc if x != n2)

        out = nets.pin(r["treblePot"], POT_WIPER)
        _pot(nets, r["treblePot"], (n3, n2), out, amp)

        # N5: the bass pot's far end lug.
        bends = {nets.pin(r["bassPot"], p) for p in POT_ENDS}
        if n4 not in bends:
            raise Fail(f"{amp}: bass pot {r['bassPot']} does not sit on the bass-cap node")
        n5 = next(x for x in bends if x != n4)
        _pot(nets, r["bassPot"], (n4, n5), out, amp)

        if "midCap" in r:
            mc = [nets.pin(r["midCap"], "1"), nets.pin(r["midCap"], "2")]
            if {n2, n5} != set(mc):
                raise Fail(f"{amp}: mid cap {r['midCap']} does not run from the slope foot "
                           "to the bass-pot foot")
        if "midPot" in r:
            pins = {p: nets.pin(r["midPot"], p) for p in ("1", "2", "3")}
            if n5 not in pins.values():
                raise Fail(f"{amp}: mid pot {r['midPot']} is not on the bass-pot foot")
            # Normally the mid pot's cold end is ground. One circuit returns it
            # through another control (the 5F6's presence pot); the preset says so.
            cold = gnd
            if (spec["midLeg"] or ("", ""))[0] == "series":
                ref = spec["midLeg"][1]
                between = set(pins.values()) & {nets.pin(ref, p) for p in ("1", "2", "3")}
                if not between:
                    raise Fail(f"{amp}: mid pot {r['midPot']} does not reach {ref}")
                if gnd not in {nets.pin(ref, p) for p in ("1", "2", "3")}:
                    raise Fail(f"{amp}: {ref} does not reach ground")
                cold = next(iter(between))
            if cold not in pins.values():
                raise Fail(f"{amp}: mid pot {r['midPot']} is not grounded")
            if pins[POT_WIPER] not in (n5, cold):
                raise Fail(f"{amp}: mid pot {r['midPot']} wiper is floating — the mid leg is "
                           "drawn as a rheostat, so the wiper ties to one end of its track")
        elif spec["midLeg"]:
            kind, ref = spec["midLeg"]
            if kind == "fixed":
                legs = {nets.pin(ref, "1"), nets.pin(ref, "2")}
                if legs != {n5, gnd}:
                    raise Fail(f"{amp}: mid-leg resistor {ref} does not run from the "
                               "bass-pot foot to ground")
            elif kind == "ground" and n5 != gnd:
                raise Fail(f"{amp}: the bass-pot foot is not grounded")

        distinct = [node_in, n2, n3, out, n4]
        if spec["kind"] == "fmv" or (spec["midLeg"] or ("", ""))[0] == "fixed":
            distinct.append(n5)
        if len(set(distinct)) != len(distinct):
            raise Fail(f"{amp}: two tone-stack nodes are shorted together")
    except Fail as exc:
        problems.append(str(exc))
    except KeyError as exc:
        problems.append(f"{amp}: reference {exc} is not in the drawing")
    return problems


WALKED_KINDS = ("fmv", "tb", "split", "single-knob", "james")


def _corpus_tone_networks() -> dict:
    """{amp id: declared topology.tone_stack} for every circuit in amps/."""
    out = {}
    for d in sorted((ROOT / "amps").iterdir()):
        meta = d / "meta.yaml"
        if d.name.startswith("_") or not meta.is_file():
            continue
        doc = yaml.safe_load(meta.read_text(encoding="utf-8")) or {}
        out[d.name] = ((doc.get("topology") or {}).get("tone_stack"))
    return out


def audit_coverage(specs: list) -> list:
    """Every circuit that draws a tone network is walked above or named in
    UNCHECKED_NETWORKS, and nothing is named there that is now walked.

    Without this, the gate's own summary is the misleading number: it counts the
    networks it was handed and says nothing about the ones nobody declared, so a
    tone network drawn on a sheet and compared against nothing reads as clean.
    """
    problems = []
    walked = {(s["id"], s.get("channel")) for s in specs}
    walked_ids = {i for i, _ in walked}
    declared = _corpus_tone_networks()

    for key in sorted(UNCHECKED_NETWORKS):
        amp, _, channel = key.partition(":")
        if amp not in declared:
            problems.append(f"UNCHECKED_NETWORKS names {key}, which is not a circuit here")
            continue
        if declared[amp] in (None, "none"):
            problems.append(f"UNCHECKED_NETWORKS names {key}, whose meta.yaml declares no "
                            "tone network — drop the entry")
            continue
        if (amp, channel or None) in walked:
            problems.append(f"UNCHECKED_NETWORKS still names {key}, which the spec tables "
                            "now walk — stale entry, drop it")

    named = {k.partition(":")[0] for k in UNCHECKED_NETWORKS}
    for amp, kind in sorted(declared.items()):
        if kind in (None, "none"):
            continue
        if amp not in walked_ids and amp not in named:
            problems.append(f"{amp} declares tone_stack: {kind} and is neither walked by a "
                            "spec nor named in UNCHECKED_NETWORKS — its drawn tone network "
                            "is compared against nothing")
    return problems


def _pin_xy(amp: str, ref: str, num: str) -> tuple:
    return Nets(ROOT / "amps" / amp / "schematic.kicad_sch").pins[ref][num]


def _mutated(amp: str, edit) -> Path:
    """A copy of the amp's sheet with `edit(schematic)` applied, in a temp dir."""
    sch = Schematic.from_file(str(ROOT / "amps" / amp / "schematic.kicad_sch"))
    edit(sch)
    out = Path(tempfile.mkdtemp(prefix="cx-tonestack-")) / "schematic.kicad_sch"
    sch.to_file(str(out))
    return out


def _wires_at(sch, xy):
    for w in sch.graphicalItems:
        if getattr(w, "type", None) != "wire":
            continue
        for pt in w.points:
            if (round(pt.X, 3), round(pt.Y, 3)) == xy:
                yield w, pt


def _move_wire_end(sch, src, dst) -> int:
    n = 0
    for _, pt in list(_wires_at(sch, src)):
        pt.X, pt.Y = dst
        n += 1
    return n


def _delete_wires_at(sch, xy) -> int:
    hit = {id(w) for w, _ in _wires_at(sch, xy)}
    sch.graphicalItems = [g for g in sch.graphicalItems if id(g) not in hit]
    return len(hit)


def selftest() -> int:
    """A walker that cannot catch a planted fault is decoration. Each case
    mutates a copy of a sheet the gate passes today and requires the walker to
    fail naming the mutated part — and the unmutated sheet to keep passing."""
    specs = {(s["id"], s.get("channel")): s for s in load_specs()}
    cases = [
        # (amp, channel, label, mutation, ref the failure must name)
        ("6g6b", "normal",
         "the 0.1 uF moved off the Treble pot's TAP onto its cold end lug — the "
         "very collapse the drawing shipped with",
         lambda sch: _move_wire_end(sch, _pin_xy("6g6b", "VR3", POT_TAP),
                                    _pin_xy("6g6b", "VR3", "3")),
         "VR3"),
        ("6g6b", "normal",
         "the 0.005 uF bleed deleted from the Treble pot's cold end lug",
         lambda sch: _delete_wires_at(sch, _pin_xy("6g6b", "CTN6", "1")),
         "CTN6"),
        ("6g4", "channel 1",
         "the Bass pot's wiper lead deleted (a rheostat, not the divider the sheet draws)",
         lambda sch: _delete_wires_at(sch, _pin_xy("6g4", "VRB1", POT_WIPER)),
         "VRB1"),
        ("6g5", "channel 2",
         "the coupler's stack-side lead moved onto the slope foot (a short across "
         "the slope resistor)",
         lambda sch: _move_wire_end(sch, _pin_xy("6g5", "CC2T", "2"),
                                    _pin_xy("6g5", "RS2T", "2")),
         "RS2T"),
        ("6g5", "channel 1",
         "the coupler's plate-side lead deleted (a coupler reaching nothing)",
         lambda sch: _delete_wires_at(sch, _pin_xy("6g5", "CC1T", "1")),
         "CC1T"),
        ("b15n", "channel 1",
         "the link's bass-side lead moved off the Bass wiper onto the pot's top lug",
         lambda sch: _move_wire_end(sch, _pin_xy("b15n", "R17", "1"),
                                    _pin_xy("b15n", "VR2", "1")),
         "R17"),
        ("b15n", "channel 2",
         "the bottom-lug capacitor's wiper lead deleted (only one half of the Bass "
         "track bridged)",
         lambda sch: _delete_wires_at(sch, _pin_xy("b15n", "CTB2", "2")),
         "CTB2"),
        ("aa763-deluxe", None,
         "the wiper lead deleted from a Bass pot that already has one bare end lug",
         lambda sch: _delete_wires_at(sch, _pin_xy("aa763-deluxe", "VRBN", POT_WIPER)),
         "VRBN"),
        ("aa763-deluxe", None,
         "the one live end lug's lead deleted from the same Bass pot",
         lambda sch: _delete_wires_at(sch, _pin_xy("aa763-deluxe", "VRBN", "3")),
         "VRBN"),
        ("aa763-deluxe", None,
         "the same Bass pot's wiper lead moved onto its live end lug",
         lambda sch: _move_wire_end(sch, _pin_xy("aa763-deluxe", "VRBN", POT_WIPER),
                                    _pin_xy("aa763-deluxe", "VRBN", "3")),
         "VRBN"),
    ]
    fails = []
    for amp, channel, label, edit, ref in cases:
        spec = specs.get((amp, channel))
        if spec is None:
            fails.append(f"{amp} ({channel}): no spec in corpus.js to walk")
            print(f"FAIL {fails[-1]}")
            continue
        if check(amp, spec):
            fails.append(f"{amp} ({channel}): baseline sheet does not pass")
            print(f"FAIL {fails[-1]}")
            continue
        problems = check(amp, spec, _mutated(amp, edit))
        if not problems:
            fails.append(f"{amp} ({channel}): {label} — NOT CAUGHT")
            print(f"FAIL {fails[-1]}")
        elif not any(ref in p for p in problems):
            fails.append(f"{amp} ({channel}): {label} — caught, but the finding does not "
                         f"name {ref}: {problems}")
            print(f"FAIL {fails[-1]}")
        else:
            print(f"ok   {amp} ({channel}): {label} -> {problems[0]}")
    print(f"\nselftest: {len(cases)} planted fault(s), {len(fails)} escape(s)")
    return 1 if fails else 0


def main() -> int:
    if "--selftest" in sys.argv[1:]:
        return selftest()
    specs = [s for s in load_specs() if s["kind"] in WALKED_KINDS]
    unwalkable = [s for s in load_specs() if s["kind"] not in WALKED_KINDS]
    failures = []
    for spec in specs:
        label = spec["id"] + (f" ({spec['channel']} channel)" if spec.get("channel") else "")
        problems = check(spec["id"], spec)
        if problems:
            failures.extend(problems)
            for p in problems:
                print(f"FAIL {p}")
        else:
            print(f"ok   {label}: drawing matches the declared {spec['kind']} "
                  f"network ({spec['wiring']} wiring)")
    for spec in unwalkable:
        failures.append(f"{spec['id']}: kind '{spec['kind']}' has no walker in this gate")
        print(f"FAIL {failures[-1]}")

    for p in audit_coverage(specs):
        failures.append(p)
        print(f"FAIL {p}")

    declared = _corpus_tone_networks()
    no_network = sorted(a for a, k in declared.items() if k in (None, "none"))
    print(f"\nchecked {len(specs)} tone network(s), {len(failures)} failure(s)")
    print(f"{len(no_network)} circuit(s) carry no tone control at all: "
          f"{', '.join(no_network)}")
    print(f"{len(UNCHECKED_NETWORKS)} drawn tone network(s) remain UNCHECKED — drawn on "
          "the sheet, compared against nothing:")
    for key in sorted(UNCHECKED_NETWORKS):
        for i, line in enumerate(textwrap.wrap(UNCHECKED_NETWORKS[key], 84)):
            print(f"  - {key}: {line}" if i == 0 else f"    {' ' * len(key)}  {line}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
