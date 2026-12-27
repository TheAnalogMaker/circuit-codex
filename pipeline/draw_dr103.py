#!/usr/bin/env python3
"""Generate amps/dr103/schematic.kicad_sch from the stage-template library.

The four-input Hiwatt DR103 "Custom 100" — see amps/dr103/meta.yaml for the
sources and amps/dr103/netlist.cir for the DC model this drawing carries.

Preamp values are read from the published four-input preamp drawing taken off
serial number 903 (title block: "HIWATT / Late 60s Four-Input Preamp / Preamp
from DR103 S/N 903 / Drawing rev. 1.0 - Mark Huss"), with the 47 k and 22 k
droppers and the 32 uF and 16 uF filters it draws. The output stage, the rest of
the supply and the bias supply are read from the published early-1970s wiring
diagram of the same archive ("HIWATT DR103 LAYOUT, EARLY 1970'S", credited on
the sheet to Mark Huss with updates from Jukka K. and Brian Haberman, 2007).
Neither is a factory drawing, and they come from two different amplifiers.
Nothing is traced: this is a redraw from the values those drawings letter.

V1-V4 are numbered as on both drawings, and both put Brilliant on V1 pins 1/2/3,
Normal on pins 6/7/8, and the 82 k side of V4 on pins 1/2/3. The preamps differ
beyond that. What follows is the S/N 903 circuit: V1 input (one triode per
channel, ONE shared cathode resistor), V2 second stage plus the cathode follower
that drives the tone stack, V3 driver plus a second cathode follower, V4 the
ECC81 long-tailed pair. The wiring diagram has separate V1 cathodes, no cathode
follower in V2 and a different tone stack; the full list is in notes.md. V5-V8
are our numbers: the wiring diagram numbers no output valve and prints no type.
Two details separate this front end from the contemporary British lead amps it is
usually compared with: a master volume after the tone stack, and a V3B->V3A
coupling capacitor PARALLELED by a 1.8 MOhm resistor, so that stage is
DC-coupled through a divider against the 1 MOhm grid leak.

Heaters, the mains transformer and its primary taps, the fuses, the standby
switch, the mains lamp, the speaker impedance selector and jacks, and the input
jacks' switch contacts are omitted (see netlist.cir); the bias winding, the HT
winding and the output transformer's 16 ohm tap enter as global labels.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "dr103" / "schematic.kicad_sch"
s = Sch()

MIXLINE_X = 110.0          # the two volume controls mix onto this column
V2_Y = 150.0               # the second-stage / driver row

# ======================= V1 input valve — two channels ======================
# Each channel: high + low jacks -> 68 k stoppers -> grid (1 M leak at the
# HIGH-gain jack's tip, jack side of its 68 k); a 220 k plate load off the most-dropped rail; the channel's whole
# voicing in its coupling capacitor (1 nF Brilliant, 10 nF Normal) into a
# 470 k-A volume control and a 470 k mixing resistor. Unlike the Marshall lead
# heads the two halves are NOT voiced apart at the cathode — they share one
# 1.5 k resistor and one 100 uF bypass, drawn below.
for (y, hi, lo, sHi, sLo, gref, pref, plref, cpref, cpval, vref, mref,
     tlx, tly, unit) in [
        (62, "BRILL HI", "BRILL LO", "R1s", "R2s", "RG1", "V1A", "RL1",
         "C2", "1n", "VR1", "RM1", 6.0, -6.4, 2),
        (104, "NORM HI", "NORM LO", "R3s", "R4s", "RG2", "V1B", "RL2",
         "C3", "10n", "VR2", "RM2", -14.0, -11.0, 1)]:
    # Brilliant is pins 1/2/3 (unit 2) and Normal 6/7/8 (unit 1) on both drawings
    t = s.triode(pref, "ECC83", 54, y, lx=tlx, ly=tly, unit=unit)
    gx = t["g"][0]
    s.glabel(hi, 20, y - 4, 180)
    s.wire(20, y - 4, 26, y - 4)
    # the 1 M leak hangs from the HIGH-gain jack's tip, jack side of its 68 k,
    # as the S/N 903 drawing draws it — not from the grid junction
    s.junction(23, y - 4)
    s.sym("R", gref, "1M", 23, y - 0.19, lx=2.0)
    s.gnd(23, y + 3.62)
    hl, hr = s.series_h("R", sHi, "68k", 31, y - 4)
    s.wire(26, y - 4, hl, y - 4)
    s.wire(hr, y - 4, gx - 3.81, y - 4)
    s.wire(gx - 3.81, y - 4, gx - 3.81, y)
    s.glabel(lo, 20, y + 9, 180)
    s.wire(20, y + 9, 26, y + 9)
    ll, lr = s.series_h("R", sLo, "68k", 31, y + 9)
    s.wire(26, y + 9, ll, y + 9)
    s.wire(lr, y + 9, gx - 3.81, y + 9)
    s.wire(gx - 3.81, y + 9, gx - 3.81, y)
    s.junction(gx - 3.81, y)
    s.wire(gx - 3.81, y, gx, y)
    s.plate_load(plref, "220k", t["p"], "B+5")
    # plate stub -> coupler -> volume control -> mixing resistor -> mix column
    ty = y - 7.62 - 3.48
    s.wire(54, ty, 70, ty)
    s.junction(54, ty)
    cl, cr = s.series_h("C", cpref, cpval, 74, ty)
    s.wire(cl, ty, 70, ty)
    s.wire(cr, ty, 88, ty)
    s.sym("POT", vref, "470k-A", 88, ty + 3.81)
    s.wire(88, ty + 7.62, 88, ty + 9.5)
    s.gnd(88, ty + 9.5)
    s.wire(93.08, ty + 3.81, 96.19, ty + 3.81)
    ml, mr = s.series_h("R", mref, "470k", 100, ty + 3.81)
    s.wire(mr, ty + 3.81, MIXLINE_X, ty + 3.81)
    s.wire(MIXLINE_X, ty + 3.81, MIXLINE_X, V2_Y)

# The shared cathode: both halves down to ONE 1.5 k / 100 uF network, drawn
# clear of both bottles. The tie column at x=60 crosses the V1B plate stub's
# coupler tee without a junction — two nets, one crossing.
s.wire(54, 69.62, 54, 73)
s.wire(54, 73, 60, 73)
s.wire(60, 73, 60, 122)
s.wire(54, 111.62, 54, 122)
s.wire(54, 122, 60, 122)
s.wire(60, 122, 68, 122)
s.shunt_rc("RK1", "1k5", "C1", "100u", 68, 122)
s.note('V1 shares ONE cathode resistor between the two channels — they are voiced apart by their coupling capacitors, not at the cathode.')
s.junction(MIXLINE_X, 96.71)
s.junction(MIXLINE_X, V2_Y)

# ================== V2B second stage + V2A cathode follower =================
# Basing from the hiwatt.org sheet (Mark Huss redraw rev 1.0, 4400×3400 — not a
# factory print): the gain stage is 6/7/8 and the cathode follower 1/2/3, so
# V2B is unit 1 and V2A (the follower) unit 2; V3 the same.
t2b = s.triode("V2B", "ECC83", 120, V2_Y, unit=1)
s.wire(MIXLINE_X, V2_Y, t2b["g"][0], V2_Y)
s.plate_load("RL3", "220k", t2b["p"], "B+4")
s.wire(120, V2_Y + 7.62, 120, V2_Y + 10)
s.wire(120, V2_Y + 10, 126, V2_Y + 10)
s.sym("R", "RK2", "2k2", 126, V2_Y + 13.81)     # unbypassed
s.gnd(126, V2_Y + 17.62)
tee = V2_Y - 7.62 - 3.48
s.wire(120, tee, 135, tee)
s.junction(120, tee)
t2a = s.triode("V2A", "ECC83 CF", 147, V2_Y, unit=2)
s.wire(135, tee, 135, V2_Y)
s.wire(135, V2_Y, t2a["g"][0], V2_Y)
s.wire(147, V2_Y - 7.62, 147, V2_Y - 10.5)
s.glabel("B+3", 147, V2_Y - 10.5, 90)
s.wire(147, V2_Y + 7.62, 147, V2_Y + 10.5)
s.junction(147, V2_Y + 10.5)
s.sym("R", "RKCF", "120k 2W", 147, V2_Y + 14.31, lx=-15.0)
s.gnd(147, V2_Y + 18.12)

# ================ FMV tone stack, driven by the cathode follower ============
# Wired as the S/N 903 drawing draws it — the ladder every British lead sheet
# of the period uses: node A (the follower's cathode) carries the 100 pF and
# the 100 k slope; the slope's foot carries the two 47 nF capacitors; the bass
# control is a rheostat with its wiper strapped to its hot lug; the middle
# capacitor lands on the MIDDLE POT'S WIPER; and the stack's output is the
# TREBLE WIPER ALONE, through a 220 k series resistor into the master volume.
CF = V2_Y + 10.5
s.wire(147, CF, 166, CF)
s.sym("R", "RSL", "100k", 170, CF, rot=90, lx=2.0, ly=-6.0)
sl, sr = (166.19, 173.81)
s.wire(166, CF, sl, CF)
s.junction(166, CF)
s.wire(166, CF, 166, 136)                    # node A riser to the 100 pF branch
s.wire(sr, CF, 178, CF)
s.junction(178, CF)
s.wire(178, CF, 178, 148)                    # node B riser, up to the bass cap
s.wire(178, CF, 178, 174)                    # node B riser, down to the mid cap
tl, tr = s.series_h("C", "C4", "100p", 184, 136)
s.wire(166, 136, tl, 136)
s.wire(tr, 136, 193, 136)
s.sym("POT", "VR3", "220k treb", 193, 139.81, lx=13.0)
bl, br = s.series_h("C", "C5", "47n", 184, 148)
s.wire(178, 148, bl, 148)
s.wire(br, 148, 193, 148)
s.wire(193, 143.62, 193, 148)                # treble bottom lug -> bass node
s.junction(193, 148)
s.sym("POT", "VR4", "470k-A bass", 193, 151.81, lx=13.0)
s.wire(198.08, 151.81, 202, 151.81)          # bass wiper strapped to its hot lug
s.wire(202, 151.81, 202, 148)
s.wire(202, 148, 193, 148)
s.sym("C", "C6", "47n", 184, 174, rot=90, lx=2.0, ly=-6.2)
mcl, mcr = (180.19, 187.81)
s.wire(178, 174, mcl, 174)
s.wire(mcr, 174, 200.6, 174)
s.wire(200.6, 174, 200.6, 161.81)
s.wire(200.6, 161.81, 198.08, 161.81)        # -> the middle pot's wiper
s.wire(193, 155.62, 193, 158)                # bass foot -> middle top
s.sym("POT", "VR5", "22k mid", 193, 161.81, lx=13.0)
s.gnd(193, 165.62)
# stack output: the treble wiper alone -> 220 k -> master volume
s.wire(198.08, 139.81, 203, 139.81)
s.wire(203, 139.81, 203, 130)
tml, tmr = s.series_h("R", "RTM", "220k", 210, 130)
s.wire(203, 130, tml, 130)
s.wire(tmr, 130, 217, 130)
s.sym("POT", "VR6", "470k-A master", 217, 133.81, lx=2.4, ly=-8.0)
s.gnd(217, 137.62)

# ================= V3B driver + V3A second cathode follower =================
t3b = s.triode("V3B", "ECC83", 244, V2_Y, unit=1)
s.wire(222.08, 133.81, 226, 133.81)
s.wire(226, 133.81, 226, V2_Y)
s.wire(226, V2_Y, t3b["g"][0], V2_Y)
s.plate_load("RL4", "100k", t3b["p"], "B+5")
s.wire(244, V2_Y + 7.62, 244, V2_Y + 10)
s.wire(244, V2_Y + 10, 250, V2_Y + 10)
s.shunt_rc("RK3", "2k2", "C7", "47n", 250, V2_Y + 10)
# V3B plate -> the V3A grid through 22 nF PARALLELED BY 1.8 M: a DC-coupled
# divider against the 1 M grid leak, which is what lifts the phase inverter's
# grid reference in this amplifier.
PT_Y = V2_Y - 11.1                            # V3B plate stub top
s.wire(244, PT_Y, 252, PT_Y)
s.junction(244, PT_Y)
s.wire(252, PT_Y, 252, 131)
s.junction(252, PT_Y)
c8l, c8r = s.series_h("C", "C8", "22n", 260, PT_Y)
s.wire(252, PT_Y, c8l, PT_Y)
r18l, r18r = s.series_h("R", "R18", "1M8", 260, 131)
s.wire(252, 131, r18l, 131)
s.wire(c8r, PT_Y, 270, PT_Y)
s.wire(r18r, 131, 270, 131)
s.wire(270, 131, 270, PT_Y)
s.junction(270, PT_Y)
s.wire(270, PT_Y, 270, V2_Y)
t3a = s.triode("V3A", "ECC83 CF", 284, V2_Y, unit=2)
s.wire(270, V2_Y, t3a["g"][0], V2_Y)
s.junction(270, V2_Y)
s.wire(270, V2_Y, 270, V2_Y + 2)
s.sym("R", "RG3", "1M", 270, V2_Y + 5.81, lx=-9.4)
s.gnd(270, V2_Y + 9.62)
s.wire(284, V2_Y - 7.62, 284, V2_Y - 10.5)
s.glabel("B+5", 284, V2_Y - 10.5, 90)
s.wire(284, V2_Y + 7.62, 284, V2_Y + 11)
s.junction(284, V2_Y + 11)
s.sym("R", "RKCF2", "220k", 284, V2_Y + 14.81, lx=3.0, ly=1.0)
s.gnd(284, V2_Y + 18.62)

# ================= V4 ECC81 long-tailed-pair phase inverter =================
# The V3A cathode IS the V4A grid node — no coupling capacitor between them.
V4A_Y, V4B_Y = 126.0, 174.0
# Both drawings: 82 k and the driven grid on pins 1 and 2, 91 k and the other grid
# on pins 6 and 7.
t4a = s.triode("V4A", "ECC81", 326, V4A_Y, unit=2)
t4b = s.triode("V4B", "ECC81", 326, V4B_Y, unit=1)
s.wire(284, V2_Y + 11, 303, V2_Y + 11)
s.wire(303, V2_Y + 11, 303, V4A_Y)
s.wire(303, V4A_Y, t4a["g"][0], V4A_Y)
s.junction(310, V4A_Y)
s.wire(310, V4A_Y, 310, 146)                  # 1 M between the two grids
s.sym("R", "RGB", "1M", 310, 149.81, lx=3.0, ly=5.0)
s.wire(310, 153.62, 310, V4B_Y)
s.wire(310, V4B_Y, t4b["g"][0], V4B_Y)
s.plate_load("RLA", "82k", t4a["p"], "B+3")   # driven side -> Output 1
s.plate_load("RLB", "91k", t4b["p"], "B+3")   # deliberately unequal
# shared tail: cathodes -> 22 k -> the feedback junction -> 2.2 k -> ground
s.wire(326, V4A_Y + 7.62, 326, 137)
s.wire(326, 137, 342.5, 137)
s.wire(326, V4B_Y + 7.62, 326, 185)
s.wire(326, 185, 342.5, 185)
s.wire(342.5, 137, 342.5, 196)
s.junction(342.5, 185)
rtl, rtr = s.series_h("R", "RTAIL", "22k", 350, 196)
s.wire(342.5, 196, rtl, 196)
s.wire(rtr, 196, 362, 196)
s.wire(362, 196, 362, 204)
JY = 204.0
s.junction(362, JY)
s.sym("R", "RT2", "2k2", 362, JY + 3.81)
s.gnd(362, JY + 7.62)
# 100 nF from the V4B grid down to the feedback junction (signal reference)
s.junction(314, V4B_Y)
s.wire(314, V4B_Y, 314, 184.19)
s.sym("C", "C9", "100n", 314, 188, lx=-6.6, ly=3.2)
s.wire(314, 191.81, 314, JY)
s.junction(314, JY)
# ---- negative feedback + presence, at the tail junction --------------------
nl, nr = s.series_h("R", "RNFB", "10k", 300, JY)
s.wire(nr, JY, 314, JY)
s.wire(nl, JY, 290, JY)
s.glabel("T1 16Ω", 290, JY, 180)   # the 16 ohm contact itself, ahead of the selector
s.wire(314, JY, 362, JY)
s.junction(328, JY)
s.wire(328, JY, 328, 208)
s.sym("R", "RPD", "270", 328, 211.81)
s.wire(328, 215.62, 328, 219)
s.sym("C", "C10", "10n", 328, 222.81, lx=2.4)
s.gnd(328, 226.62)
# presence: 1 nF off the V3B plate, through the 100 k control, 47 nF back into
# the feedback junction; the wiper shunts to ground through 100 ohms.
s.wire(232, PT_Y, 244, PT_Y)
s.wire(232, PT_Y, 232, 224)
c11l, c11r = s.series_h("C", "C11", "1n", 238, 224)
s.wire(232, 224, c11l, 224)
# Clockwise end (pin 1 of the symbol, lug 3 of the part) toward the 47 nF / feedback-junction side, as the
# S/N 903 drawing's CW arrow points (crop 1740,1130,1920,1240) and as the
# early-1970s wiring diagram wires it (lug 3 = the left lug in its rear view,
# on the feedback-side cap; crop 1560,120,1800,400).
s.sym("POT", "VR7", "100k presence", 252, 224, rot=270, lx=-9.0, ly=-11.0)
s.wire(c11r, 224, 248.19, 224)
s.wire(252, 229.08, 252, 231)
s.sym("R", "RPG", "100", 252, 234.81)
s.gnd(252, 238.62)
c12l, c12r = s.series_h("C", "C12", "47n", 270, 224)
s.wire(255.81, 224, c12l, 224)
s.wire(c12r, 224, 320, 224)
s.wire(320, 224, 320, JY)
s.junction(320, JY)
s.text("Presence and negative feedback both land on the phase-inverter tail "
       "junction. Every branch of the presence network is DC-blocked, so the "
       "control moves no operating point,", 20, 214, 1.2)
s.text("and the inverter's tail returns to ground through the 2.2 k, with the 10 k feedback resistor in parallel.",
       20, 218, 1.2)

# ==================== V5-V8 EL34 quartet, fixed bias ========================
# Two valves per phase. Each phase-inverter plate drives a 47 nF coupler onto a
# grid line carrying one 100 k leak to the bias supply and a 22 k stopper per
# valve — four times the stopper the Marshall lead heads use. V5-V8 are our
# numbers. On the wiring diagram OUTPUT1 (the 82 k plate) feeds the pair beside
# the mains transformer and OUTPUT2 (91 k) the far pair, as we follow the leads
# through a drawn bundle; we call those V5/V6 and V7/V8.
for plate_y, cref, glref, gcol, pairs in [
        (V4A_Y - 11.1, "C13", "RGL1", 370,
         [(52, "V5", "RS5", "RSC5"), (87, "V6", "RS6", "RSC6")]),
        (V4B_Y - 11.1, "C14", "RGL2", 376,
         [(190, "V7", "RS7", "RSC7"), (225, "V8", "RS8", "RSC8")])]:
    gys = [g for g, _, _, _ in pairs]
    top, bot = min(gys + [plate_y]), max(gys + [plate_y])
    # The tee runs THROUGH the tail column at x=342.5 rather than ending on it:
    # a plain crossing, no junction — the phase-B coupler and the inverter tail
    # are different nets and the drawing must not join them.
    s.wire(326, plate_y, 344, plate_y)
    s.junction(326, plate_y)
    cl, cr = s.series_h("C", cref, "47n", 352, plate_y)
    s.wire(344, plate_y, cl, plate_y)
    s.wire(cr, plate_y, gcol, plate_y)
    s.wire(gcol, top, gcol, bot)
    for gy in gys + [plate_y]:
        if top < gy < bot:
            s.junction(gcol, gy)
    for gy, vref2, stref, scref in pairs:
        sl2, sr2 = s.series_h("R", stref, "22k", gcol + 7, gy)
        s.wire(gcol, gy, sl2, gy)
        p = s.pentode(vref2, "EL34", 406, gy, lx=-14.6, ly=4.4)
        s.wire(sr2, gy, p["g1"][0], gy)
        s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 12.19, p["g2"][1])
        sc1, sc2 = s.series_h("R", scref, "100", p["g2"][0] + 16, p["g2"][1])
        s.wire(sc2, p["g2"][1], p["g2"][0] + 23, p["g2"][1])
        s.glabel("B+SCR", p["g2"][0] + 23, p["g2"][1], 0)
        s.gnd(406, p["k"][1])
    s.junction(gcol, bot)
    s.wire(gcol, bot, gcol, bot + 5.62)
    s.sym("R", glref, "100k", gcol, bot + 9.43, lx=-9.6)
    s.wire(gcol, bot + 13.24, gcol, bot + 15.78)
    s.glabel("-BIAS", gcol, bot + 15.78, 270)

# ---- output transformer ----------------------------------------------------
s.sym("OT_PP", "T1", "OT", 470, 145, lx=-6.35, ly=-14.0)
s.wire(406, 43.745, 406, 38)                  # V5 plate
s.wire(406, 38, 448, 38)
s.wire(448, 38, 448, 139.92)
s.wire(406, 78.745, 406, 73)                  # V6 plate, same primary end
s.wire(406, 73, 448, 73)
s.junction(448, 73)
s.wire(448, 139.92, 461.11, 139.92)
s.wire(406, 181.745, 406, 176)                # V7 plate
s.wire(406, 176, 454, 176)
s.wire(406, 216.745, 406, 211)                # V8 plate
s.wire(406, 211, 454, 211)
s.wire(454, 211, 454, 150.08)
s.junction(454, 176)
s.wire(454, 150.08, 461.11, 150.08)
s.wire(461.11, 145, 458, 145)                 # primary centre tap -> reservoir
s.glabel("B+1", 458, 145, 180)
s.wire(478.89, 142.46, 484, 142.46)
s.glabel("T1 16Ω", 484, 142.46, 0)
s.wire(478.89, 147.54, 484, 147.54)
s.glabel("GND", 484, 147.54, 0)
s.note("Output transformer: feedback comes from the 16 Ω tap itself, so it does not move with the speaker selector. The 8 Ω and 4 Ω taps, the selector and the two speaker jacks are not drawn. "
       "V5 to V8 are our numbers. The wiring diagram says the inverter's two outputs may need swapping to suit the output transformer.")
s.text("Two EL34s per phase in parallel push-pull, each with its own 22 k grid "
       "stopper and 100 ohm screen stopper;", 300, 250, 1.15)
s.text("one 100 k grid leak serves each pair. The screens run off their own "
       "470 ohm feed, below the plate rail.", 300, 254, 1.15)

# ======================= power supply — silicon bridge ======================
PY = 246.0
s.text("Power: silicon bridge of four UF5408s; a series pair of 220 uF reservoir "
       "capacitors with 220 k sharing resistors; mains transformer not drawn;", 20, 232, 1.35)
s.text("100 ohm / 1 k / 47 k / 22 k rail droppers, and a 470 ohm feed to the "
       "EL34 screens. C19 is a two-section 50 uF can, one section on HT2 and one on "
       "HT3, its common terminal stacked on the 220 uF C20.",
       20, 237, 1.35)
for x, dU, dL, lab, lx_off in [(44, "D1", "D3", "HT_A", -8),
                               (64, "D2", "D4", "HT_B", 8)]:
    s.sym("DIODE_SS", dU, "UF5408", x, 256, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, 250.92, x, PY)
    s.wire(x, 261.08, x, 264)
    s.sym("DIODE_SS", dL, "UF5408", x, 276, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, 270.92, x, 264)
    s.wire(x, 281.08, x, 282)
    s.junction(x, 264)
    s.junction(x, PY)
    s.wire(x, 264, x + lx_off, 264)
    s.glabel(lab, x + lx_off, 264, 180 if lx_off < 0 else 0)
s.wire(44, PY, 64, PY)
s.wire(44, 282, 64, 282)
s.gnd(54, 282)
s.junction(54, 282)
# reservoir: two 220 uF cans in series, 220 k resistors sharing the rail
s.wire(64, PY, 116, PY)
for x, lib, upper, lower, val in [(96, "C", "C17", "C18", "220u"),
                                  (112, "R", "RB3", "RB4", "220k")]:
    s.sym(lib, upper, val, x, PY + 3.81)
    s.sym(lib, lower, val, x, PY + 11.43)
    s.junction(x, PY)
    s.junction(x, PY + 7.62)
s.wire(96, PY + 7.62, 112, PY + 7.62)
s.wire(96, PY + 15.24, 112, PY + 15.24)
s.gnd(104, PY + 15.24)
s.junction(96, PY + 15.24)
s.junction(112, PY + 15.24)
s.junction(116, PY)
s.wire(116, PY, 116, PY - 3)
s.glabel("B+1", 116, PY - 3, 90)
# dropper chain: 100 R -> B+2 (and the 470 R screen feed), 1 k -> B+3,
# 47 k -> B+4, 22 k -> B+5
d1l, d1r = s.series_h("R", "RD1", "100 5W", 124, PY)
s.wire(116, PY, d1l, PY)
s.wire(d1r, PY, 132, PY)
s.junction(132, PY)
s.wire(132, PY, 132, PY - 3)
s.glabel("B+2", 132, PY - 3, 90)
# HT2 / HT3 filtering, as the wiring diagram wires it: a
# two-section 50 uF · 450 V can whose sections sit on HT2 (C19A) and HT3
# (C19B) with ONE common negative terminal, and that common terminal stacked on
# a 220 uF · 350 V can (C20) to ground — a series stack, so neither 350 V part
# sees the full rail. One 220 k across the HT2 section (RB5) and one across the
# lower can (RB6) share the stack.
MID = PY + 9.0
s.junction(137, PY)
s.sym("C", "C19A", "50u", 137, PY + 3.81, lx=-6.4)
s.wire(137, PY + 7.62, 137, MID)
s.wire(132, PY, 157, PY)
s.junction(146, PY)
s.sym("R", "RB5", "220k", 146, PY + 3.81)
s.wire(146, PY + 7.62, 146, MID)
s.wire(137, MID, 183, MID)          # the can's common terminal; crosses RD2's lead
s.junction(146, MID)
s.sym("R", "RB6", "220k", 146, MID + 3.81)
s.gnd(146, MID + 7.62)
s.junction(170, MID)
s.sym("C", "C20", "220u", 170, MID + 3.81)
s.gnd(170, MID + 7.62)
s.junction(157, PY)
s.sym("R", "RD2", "470 10W", 157, PY + 3.81, lx=2.4)
s.wire(157, PY + 7.62, 157, PY + 10.5)
s.glabel("B+SCR", 157, PY + 10.5, 270)
d3l, d3r = s.series_h("R", "RD3", "1k 2W", 168, PY)
s.wire(157, PY, d3l, PY)
s.wire(d3r, PY, 177, PY)
s.junction(177, PY)
s.wire(177, PY, 177, PY - 3)
s.glabel("B+3", 177, PY - 3, 90)
s.junction(183, PY)
s.sym("C", "C19B", "50u", 183, PY + 3.81, lx=2.4)
s.wire(183, PY + 7.62, 183, MID)
s.wire(177, PY, 195.19, PY)
d4l, d4r = s.series_h("R", "RD4", "47k 2W", 199, PY)
s.wire(d4r, PY, 208, PY)
s.junction(208, PY)
s.wire(208, PY, 208, PY - 3)
s.glabel("B+4", 208, PY - 3, 90)
s.junction(214, PY)
s.sym("C", "C21", "32u", 214, PY + 3.81)
s.gnd(214, PY + 7.62)
s.wire(208, PY, 222.19, PY)
d5l, d5r = s.series_h("R", "RD5", "22k 2W", 226, PY)
s.wire(d5r, PY, 240, PY)
s.junction(235, PY)
s.wire(235, PY, 235, PY - 3)
s.glabel("B+5", 235, PY - 3, 90)
s.junction(240, PY)
s.sym("C", "C22", "16u", 240, PY + 3.81)
s.gnd(240, PY + 7.62)

# ======================= negative-bias supply ===============================
BY = 272.0
s.glabel("BIAS_AC", 150, BY, 180)
# Order as the wiring diagram has it: winding -> cathode, anode -> 1 k -> filter.
s.sym("DIODE_SS", "D5", "UF5408", 160, BY, rot=180, lx=-2.4, ly=-5.4, label_rot=0)
s.wire(150, BY, 154.92, BY)
b1l, b1r = s.series_h("R", "RB1", "1k", 175, BY)
s.wire(165.08, BY, b1l, BY)
s.wire(b1r, BY, 186, BY)
s.junction(186, BY)
s.sym("C", "C16", "100u 63V", 186, BY + 3.81, lx=2.4)
s.gnd(186, BY + 7.62)
s.wire(186, BY, 194, BY)
s.junction(194, BY)
s.sym("R", "RB2", "47k", 194, BY + 3.81)
s.gnd(194, BY + 7.62)
s.wire(194, BY, 206, BY)
s.glabel("-BIAS", 206, BY, 0)
s.text("Bias supply: a separate transformer winding with its other end at chassis, "
       "then a UF5408, a 1 k series resistor, a 100 uF filter and a 47 k bleeder. "
       "The wiring diagram shows no bias trimmer.", 20, 288, 1.2)
s.text("The −38 V figure is from the factory supply sheet of 22/11/94, which "
       "belongs to a later DR103.", 20, 292, 1.2)
s.note("This sheet joins two amplifiers. The preamp follows a published redraw of DR103 S/N 903; the output stage and supply follow a published wiring diagram of an early-1970s DR103. "
       "Neither is a factory drawing. The 400 V and 160 V capacitor ratings are ours.")

s.write(OUT, [
    "Four inputs across two channels into a shared-cathode ECC83, a cathode-follower FMV stack with a master volume, a second cathode follower, an ECC81 long-tailed pair and four EL34s.",
    "Not drawn: heaters, mains transformer, mains switch and lamp, fuses, and the standby switch, which sits between the reservoir and the output transformer's centre tap. The HT fuse sits between the bridge and chassis.",
    "Input jack contacts are not drawn either: with nothing plugged in, the high-gain jack grounds its input and the low-gain jack joins its tip to the grid.",
])
print(f"wrote {OUT}")
