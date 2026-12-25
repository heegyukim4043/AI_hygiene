"""Render the 22 S23 data panels with Matplotlib, without a display or network."""
import sys
import json
from pathlib import Path
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, font_manager
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter
from .fonts import resolve
from .layout import size

C=dict(ink='#152342',muted='#364E6A',rule='#D2DDE8',accent='#00775F',gray='#90A4B9',second='#2E4A77',warn='#AF3C20')
def configure(family):
    style = {
        'pdf.fonttype': 42,
        'font.family': family,
        'font.size': 14,
        'xtick.labelsize': 13,
        'ytick.labelsize': 13,
        'legend.fontsize': 13,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.edgecolor': C['muted'],
        'axes.labelcolor': C['ink'],
        'xtick.color': C['muted'],
        'ytick.color': C['muted'],
        'text.color': C['ink'],
        'axes.grid': False,
        'grid.color': C['rule'],
        'legend.frameon': False,
        'figure.constrained_layout.use': True,
        'figure.dpi': 110,
        'savefig.dpi': 340,
        'savefig.facecolor': 'white',
        'savefig.bbox': 'standard',
    }
    matplotlib.rcParams.update(style)
LIGHT = "#E6EBEB"
MINUS = "\u2212"


def fmt(v, d=2):
    s = f"{v:.{d}f}"
    return s.replace("-", MINUS)


def comma(n):
    return f"{n:,}"


def save(fig, key):

    fig.savefig(FIGS / f"{key}.pdf",metadata={'CreationDate':None})
    plt.close(fig)


def clean_y(ax):
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def forest(key, rows, *, log=True, xlim, ticks, ref, xlabel, label_w=0.42, val_w=0.27,
           open_rows=(), accent_rows=None, val_fmt=None):
    """Draw point estimates, limits and their labels on a shared scale."""
    w, h = size(key)
    fig, (ax, av) = plt.subplots(1, 2, figsize=(w, h), width_ratios=[1 - val_w, val_w])
    n = len(rows)
    ys = [4.65,2.3,1.24,.18] if key=="f6a" else list(range(n))[::-1]
    for i, ((lab, est, lo, hi), y) in enumerate(zip(rows, ys)):
        hot = accent_rows is None or i in accent_rows
        col = C["accent"] if hot else C["second"]
        ax.plot([lo, hi], [y, y], color=col, lw=2.0, solid_capstyle="butt")
        ax.plot([lo, lo], [y - 0.12, y + 0.12], color=col, lw=1.6)
        ax.plot([hi, hi], [y - 0.12, y + 0.12], color=col, lw=1.6)
        if i in open_rows:
            ax.plot(est, y, marker="s", ms=8, mfc="white", mec=col, mew=1.8, zorder=3)
        else:
            ax.plot(est, y, marker="o", ms=8.5, color=col, zorder=3)
        txt = val_fmt(est, lo, hi) if val_fmt else f"{fmt(est)} ({fmt(lo)}–{fmt(hi)})"
        av.text(0.02, y, txt, va="center", ha="left", fontsize=12.5, color=col if hot else C["ink"],
                fontweight="bold" if hot else "normal")
    ax.axvline(ref, color=C["muted"], lw=1.1, ls=(0, (4, 3)))
    if log:
        ax.set_xscale("log")
    ax.set_xlim(*xlim)
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", MINUS)))
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_ylim(-0.6, n - 0.4)
    if key=="f6a":
        ax.set_ylim(-.65,6.4)
        for yy,desc in [(5.78,"Function count (source Table 3)"),(3.43,"Joint model (source Table 4)")]:
            ax.text(.015,yy,desc,transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=12.5,fontweight='bold',color=C['ink'],bbox=dict(facecolor="white",edgecolor="none",pad=.5))

    ax.set_xlabel(xlabel)
    clean_y(ax)
    ax.grid(axis="x", color=C["rule"], lw=0.7)
    ax.set_axisbelow(True)
    av.set_ylim(ax.get_ylim())
    av.axis("off")
    save(fig, key)



def f2():
    """Supplement S2: record flow, passage availability and technology."""
    w, h = size("f2a")
    fig, ax = plt.subplots(figsize=(w, h))
    labs = [a for a, _ in V.RECORD_FLOW][::-1]
    vals = [b for _, b in V.RECORD_FLOW][::-1]
    cols = [C["gray"]] * 3 + [C["second"]] * 3
    ax.barh(labs, vals, color=cols, height=0.62)
    for y, v in enumerate(vals):
        ax.text(v * 1.08, y, comma(v), va="center", fontsize=13, color=C["ink"])
    ax.set_xscale("log")
    ax.set_xlim(300, 105000)
    ax.xaxis.set_major_locator(FixedLocator([1000, 10000]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: comma(int(v))))
    ax.axhline(2.5, color=C["rule"], lw=1.0)
    ax.set_xlabel("Count (log scale)")
    clean_y(ax)
    save(fig, "f2a")

    w, h = size("f2b")
    fig, axes = plt.subplots(2, 1, figsize=(w, h), height_ratios=[1,1])
    for ax, (lab, (have, tot)) in zip(axes, V.PASSAGE.items()):
        ax.barh([0], [have], color=C["accent"], height=0.55)
        ax.barh([0], [tot - have], left=[have], color=LIGHT, height=0.55, edgecolor=C["gray"], lw=0.8)
        ax.text(have / 2, 0, f"{have}", ha="center", va="center", color="white", fontsize=14, fontweight="bold")
        ax.text(have + (tot - have) / 2, 0, f"{tot - have}", ha="center", va="center", color=C["ink"], fontsize=13)
        ax.set_xlim(0, tot)
        ax.set_yticks([])
        ax.set_title(lab, loc="left", fontsize=13, color=C["ink"], pad=4)
        ax.spines["left"].set_visible(False)
        ax.set_xticks([0, tot])
    axes[-1].set_xlabel("Reports in a separate register")
    save(fig, "f2b")

    w, h = size("f2c")
    fig, ax = plt.subplots(figsize=(w, h))
    labs = [a for a, _ in V.TECH_400]
    vals = [b for _, b in V.TECH_400]
    cols = [C["accent"] if a == "D" else C["gray"] for a in labs]
    ax.bar(labs, vals, color=cols, width=0.62)
    for x, v in enumerate(vals):
        ax.text(x, v + 6, str(v), ha="center", va="bottom", fontsize=13,
                color=C["accent"] if labs[x] == "D" else C["ink"], fontweight="bold" if labs[x] == "D" else "normal")
    ax.set_ylim(0, 370)
    ax.set_yticks([0, 100, 200, 300])
    ax.set_ylabel(f"Reports (n = {sum(vals)})")
    save(fig, "f2c")



def f3():
    """Figure 2A and 2B: question roles and selection rules."""
    w, h = size("f3a")
    fig, ax = plt.subplots(figsize=(w, h))
    names = list(V.ROLES)[::-1]
    segs = [("Direct, accessible", C["accent"], "white"), ("Direct, on hold", C["warn"], "white"),
            ("Other, accessible", C["gray"], C["ink"]), ("Other, on hold", LIGHT, C["ink"])]
    left = [0] * len(names)
    for j, (lab, col, tc) in enumerate(segs):
        vals = [V.ROLES[n][j] for n in names]
        ax.barh(names, vals, left=left, color=col, height=0.56, label=lab,
                edgecolor=C["gray"] if col == LIGHT else col, lw=0.8)
        for y, (l, v) in enumerate(zip(left, vals)):
            if v >= 1:
                ax.text(l + v / 2, y, str(v), ha="center", va="center", fontsize=12, color=tc,
                        fontweight="bold" if j < 2 else "normal")
        left = [a + b for a, b in zip(left, vals)]
    for y, tot in enumerate(left):
        ax.text(tot + 0.6, y, f"{tot}", va="center", fontsize=13, color=C["muted"])
    ax.set_xlim(0, 44)
    ax.set_xlabel("Selected reports")
    clean_y(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=12, handlelength=1.0,
              columnspacing=1.0)
    save(fig, "f3a")

    w, h = size("f3b")
    fig, ax = plt.subplots(figsize=(w, h))
    labs = ["Original", "No automatic\nretention", "Same rules\nfor all", "Also relax\nprior roles"]
    series = [("Total", 1, C["gray"]), ("Passages", 3, C["second"]), ("AI identified", 2, C["accent"])]
    bw = 0.26
    for k, (lab, idx, col) in enumerate(series):
        xs = [i + (k - 1) * bw for i in range(len(V.RULES))]
        vals = [r[idx] for r in V.RULES]
        ax.bar(xs, vals, width=bw * 0.92, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.0, str(v), ha="center", va="bottom", fontsize=12,
                    color=C["accent"] if idx == 2 else C["ink"])
    ax.set_xticks(range(len(labs)), labs)
    ax.set_ylim(0, 72)
    ax.set_ylabel("Reports")
    ax.legend(loc="upper right", ncol=3, fontsize=12, handlelength=1.0)
    save(fig, "f3b")



def ranges(key, rows, xmax, unit, ticks, xlabel):
    w, h = size(key)
    fig, (ax, av) = plt.subplots(1, 2, figsize=(w, h), width_ratios=[0.8, 0.2])
    ys = list(range(len(rows)))[::-1]
    for (lab, lo, hi, cite), y in zip(rows, ys):
        if hi > lo:
            ax.plot([lo, hi], [y, y], color=C["second"], lw=5, solid_capstyle="butt")
            for x in (lo, hi):
                ax.plot([x, x], [y - 0.16, y + 0.16], color=C["second"], lw=1.6)
            txt = f"{lo}–{hi} {unit}"
        else:
            ax.plot(lo, y, marker="o", ms=10, color=C["second"])
            txt = f"{lo} {unit}"
        av.text(0.05, y, txt, va="center", fontsize=14, color=C["second"], fontweight="bold")
    ax.set_yticks(ys, [f"{r[0]}\n{r[3]}" for r in rows])
    for t in ax.get_yticklabels():
        t.set_linespacing(1.25)
    ax.set_xlim(0, xmax)
    ax.set_xticks(ticks)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=C["rule"], lw=0.7)
    ax.set_axisbelow(True)
    clean_y(ax)
    av.set_ylim(ax.get_ylim())
    av.axis("off")
    save(fig, key)


def f4():
    """Figure 3A-C: separate time units and rule records."""
    ranges("f4a", V.OFFER_WINDOWS_S, 62, "s", [0, 10, 20, 30, 40, 50, 60], "Seconds")
    ranges("f4b", V.COMPLETION_MIN, 42, "min", [0, 10, 20, 30, 40], "Minutes")
    w, h = size("f4c")
    fig, ax = plt.subplots(figsize=(w, h))
    xs = [f"{k}" for k, _ in V.RULE_DEPTH]
    vals = [v for _, v in V.RULE_DEPTH]
    ax.bar(xs, vals, color=[C["second"], C["gray"], C["gray"]], width=0.58)
    for x, v in enumerate(vals):
        ax.text(x, v + 0.6, f"{v}", ha="center", va="bottom", fontsize=13)
    ax.set_ylim(0, 31)
    ax.set_xlabel("Rule records per report")
    ax.set_ylabel("Reports")
    save(fig, "f4c")



def f5():
    """Figure 3D and 3E: measurement rules, including inapplicable scales."""
    w, h = size("f5a")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = V.DEFINITIONS
    ys = list(range(len(rows)))[::-1]
    for (lab, sc, tot, hl, sf), y in zip(rows, ys):
        hot = sc == V.PRIMARY_DEF
        c1 = C["accent"] if hot else C["second"]
        c2 = "#7FB3AC" if hot else C["gray"]
        ax.barh(y, hl, color=c1, height=0.6)
        ax.barh(y, sf, left=hl, color=c2, height=0.6)
        ax.text(tot + 0.35, y, str(tot), va="center", fontsize=13, color=c1,
                fontweight="bold" if hot else "normal")
    ax.set_yticks(ys, [r[0] for r in rows])
    for t, r in zip(ax.get_yticklabels(), rows):
        if r[1] == V.PRIMARY_DEF:
            t.set_color(C["accent"])
            t.set_fontweight("bold")
    ax.axhline(ys[2] - 0.5, color=C["muted"], lw=0.9, ls=(0, (3, 3)))
    ax.text(V.SIGNALS_27 - 0.2, ys[0] + 0.05, "Earlier", ha="right", va="center", fontsize=12, color=C["muted"])
    ax.text(V.SIGNALS_27 - 0.2, ys[3] + 0.05, "Recheck", ha="right", va="center", fontsize=12, color=C["muted"])
    ax.set_xlim(0, V.SIGNALS_27)
    ax.set_xticks([0, 5, 10, 15, 20, V.SIGNALS_27])
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(f"Reports with measurement evidence (of {V.SIGNALS_27})")
    clean_y(ax)
    save(fig, "f5a")

    w, h = size("f5b")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = [("Policy or system" if lab=="Implemented" else lab,k,n) for lab,k,n in V.BY_EXPOSURE]
    ys = [1, 0]
    for (lab, k, n), y in zip(rows, ys):
        ax.barh(y, n, color=LIGHT, edgecolor=C["gray"], lw=0.8, height=0.55)
        if k is not None:
            ax.barh(y, k, color=C["accent"], height=0.55)
        ax.text(n + 0.5, y, f"{k} of {n}" if k is not None else f"{n} reports, scale rule inapplicable", va="center", fontsize=14,
                color=C["accent"] if k is not None else C["ink"], fontweight="bold")
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_xlim(0, 35)
    ax.set_xticks([0, 10, 20, 25])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlabel("Reports with outcome signals")
    clean_y(ax)
    save(fig, "f5b")



def f6():
    """Figure 4A and 4B: separate OR and PR estimates."""
    forest("f6a", V.OSH_PULSE_OR, xlim=(0.8, 1.4), ticks=[0.8, 1, 1.2, 1.4],
           ref=1, xlabel="Odds ratio (log scale)", open_rows=(), accent_rows=(0,), val_w=0.34)
    forest("f6b", [r[:4] for r in V.SWEDEN_PR], xlim=(0.8, 3.4), ticks=[0.8, 1, 1.5, 2, 3],
           ref=1, xlabel="Prevalence ratio (log scale)", open_rows=(0, 1), accent_rows=(2, 3), val_w=0.34)


def f7():
    """Supplement S4: burnout and riding behaviour."""
    forest("f7a", V.BURNOUT_OR, xlim=(0.5, 15), ticks=[0.5, 1, 2, 5, 10], ref=1,
           xlabel="Burnout OR, high vs low control (log scale)", accent_rows=(0,), val_w=0.34)
    w, h = size("f7b")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = V.RIDER_COEF
    ys = list(range(len(rows)))[::-1]
    for (lab, v), y in zip(rows, ys):
        ax.barh(y, v, color=C["second"], height=0.5)
        ax.text(v + (0.012 if v > 0 else -0.012), y, fmt(v, 3), va="center",
                ha="left" if v > 0 else "right", fontsize=14, color=C["second"], fontweight="bold")
    ax.axvline(0, color=C["muted"], lw=1.1)
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_xlim(-0.43, 0.43)
    ax.set_xticks([-0.3, -0.15, 0, 0.15, 0.3])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", MINUS)))
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel("Standardised path to risky riding")
    clean_y(ax)
    save(fig, "f7b")



def f8():
    """Figure 4C and 4D: roles and allocation-plan comparisons."""
    w, h = size("f8a")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = V.D_RQ3["parts"] + [("On hold", V.D_RQ3["held"])]
    ys = list(range(len(rows)))[::-1]
    for (lab, v), y in zip(rows, ys):
        if lab == "On hold":
            ax.barh(y, v, color=LIGHT, edgecolor=C["gray"], hatch="///", lw=0.8, height=0.55)
        else:
            ax.barh(y, v, color=C["accent"] if lab == "Exertion" else C["second"], height=0.55)
        ax.text(v + 0.2, y, str(v), va="center", fontsize=14,
                color=C["accent"] if lab == "Exertion" else C["ink"],
                fontweight="bold" if lab == "Exertion" else "normal")
    ax.axhline(ys[-1] + 0.5, color=C["rule"], lw=1.0)
    ax.set_yticks(ys, [r[0] for r in rows])
    for t in ax.get_yticklabels():
        if t.get_text() == "Exertion":
            t.set_color(C["accent"])
            t.set_fontweight("bold")
    ax.set_xlim(0, 10.5)
    ax.set_xticks([0, 3, 6, 9])
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(f"Reports with identified AI (n = {V.D_RQ3['reports']})")
    clean_y(ax)
    save(fig, "f8a")

    w, h = size("f8b")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = V.ASSEMBLY
    ys = list(range(len(rows)))[::-1]
    for r, y in zip(rows, ys):
        rnd, alt = r[5], r[6]
        ax.plot([alt, rnd], [y, y], color=C["rule"], lw=3, zorder=1)
        ax.plot(rnd, y, marker="s", ms=10, mfc="white", mec=C["gray"], mew=2, zorder=3)
        ax.plot(alt, y, marker="o", ms=11, color=C["accent"], zorder=3)
        ax.text(rnd + 0.25, y + 0.02, fmt(rnd,r[1]), va="center", fontsize=14, color=C["muted"])
        ax.text(alt - 0.25, y + 0.02, fmt(alt,r[1]), va="center", ha="right", fontsize=14, color=C["accent"],
                fontweight="bold")
    ax.set_yticks(ys, [f"{r[0]}\nn = {r[2]}, {r[3]} builds per plan" for r in rows])
    for t in ax.get_yticklabels():
        t.set_linespacing(1.25)
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.grid(axis="x", color=C["rule"], lw=0.7)
    ax.set_axisbelow(True)
    ax.set_xlabel("Mean modified Borg rating (0–10)")
    clean_y(ax)
    ax.plot([], [], marker="o", ms=9, color=C["accent"], ls="", label="Alternative plan")
    ax.plot([], [], marker="s", ms=9, mfc="white", mec=C["gray"], mew=2, ls="", label="Random allocation")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=13)
    save(fig, "f8b")



def f9():
    """Supplement S5: participant flow and mental demand."""
    # Population counts go to Fig. S5B. Intervals are exported separately in Table S5.
    fig,ax=plt.subplots(figsize=size('f9b'))
    rows=[q for q in V.EXPERIMENT if q['outcome']=='demand']
    for ii,(lab,name) in enumerate([('Completers','complete31'),('Restricted','match27')]):
        ref=next(q for q in rows if q['sample']==name)
        y=[v+(.18 if ii==0 else -.18) for v in (2,1,0)]
        vals=[int(ref[j]) for j in ['n_automatic','n_fixed','n_human_outside']]
        col=[C['accent'],C['second']][ii]
        ax.barh(y,vals,height=.32,color=col,label=f'{lab} (n = {sum(vals)})')
        for a,b in zip(y,vals):ax.text(b+.18,a,str(b),va='center',fontsize=12,color=col,fontweight='bold')
    ax.set_yticks([2,1,0],['Automatic','Fixed','Manual'])
    ax.set_xticks([0,2,4,6,8,10,12])
    ax.set_xlim(0,12.7)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,fontsize=12,handlelength=1,columnspacing=1)
    clean_y(ax)
    save(fig,'f9b')
    w, h = size("f9c")
    fig, ax = plt.subplots(figsize=(w, h))
    rows = V.SELECTION_TLX
    ys = [1, 0]
    for (lab, v), y in zip(rows, ys):
        ax.barh(y, v, color=C["gray"] if y else C["second"], height=0.55)
        ax.text(v + 1.5, y, fmt(v, 1), va="center", fontsize=14)
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlabel("Mean NASA-TLX mental demand")
    clean_y(ax)
    save(fig, "f9c")



def f10():
    """Figure 5B and 5C: hypothetical time overlap and incomplete observations."""
    w, h = size("f10b")
    fig, ax = plt.subplots(figsize=(w, h))
    (l1, a1, b1), (l2, a2, b2) = V.INTERVALS
    union = (min(a1, a2), max(b1, b2))
    ov = (max(a1, a2), min(b1, b2))
    rows = [(l1, a1, b1, C["second"]), (l2, a2, b2, C["second"]), ("Union", *union, C["accent"])]
    ys = [2, 1, 0]
    for (lab, a, b, col), y in zip(rows, ys):
        ax.barh(y, b - a, left=a, color=col, height=0.5)
    ax.axvspan(*ov, color=C["warn"], alpha=0.14, lw=0)
    ax.text(sum(ov) / 2, 2.55, f"{ov[1] - ov[0]} min overlap", ha="center", va="bottom", fontsize=13, color=C["warn"])
    tot = union[1] - union[0]
    ax.text(union[1] + 1, 0, f"{tot} / {V.WINDOW_MIN} min = {100 * tot / V.WINDOW_MIN:.1f}%", va="center",
            fontsize=14, color=C["accent"], fontweight="bold")
    ax.text(b2 + 1, 1, f"Sum = {b1 - a1 + b2 - a2} min (overcounts)", va="center", fontsize=13, color=C["muted"])
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.set_xlim(0, V.WINDOW_MIN)
    ax.set_xticks(range(0, 61, 10), [f"09:{m:02d}" if m < 60 else "10:00" for m in range(0, 61, 10)])
    ax.set_ylim(-0.6, 3.0)
    ax.set_xlabel("Observation time (example)")
    clean_y(ax)
    save(fig, "f10b")

    w, h = size("f10c")
    fig, ax = plt.subplots(figsize=(w, h))
    c = V.CHECKS
    unk = c["required"] - c["observed"]
    vals = [("Observed\n90 tasks", 100 * c["omitted"] / c["observed"], C["accent"]),
            ("No further\nomissions", 100 * c["omitted"] / c["required"], C["gray"]),
            ("10 further\nomissions", 100 * (c["omitted"] + unk) / c["required"], C["gray"])]
    for x, (lab, v, col) in enumerate(vals):
        ax.bar(x, v, color=col, width=0.58)
        ax.text(x, v + 0.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=14,
                color=C["accent"] if col == C["accent"] else C["ink"], fontweight="bold")
    ax.set_xticks(range(3), [v[0] for v in vals])
    ax.set_ylim(0, 23)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_ylabel("Omissions (%)")
    save(fig, "f10c")



def f11():
    """Figure 2D and 2E: retrieval by outcome rule and earlier data extraction."""
    w, h = size("f11a")
    fig, ax = plt.subplots(figsize=(w, h))
    labels = [r[0] for r in V.RETRIEVAL["title_or_field"]]
    bw = 0.36
    for k, (path, name) in enumerate((("title_or_field", "title or field"), ("field_only", "field only"))):
        xs = [i + (k - 0.5) * bw for i in range(len(labels))]
        hl = [r[1] for r in V.RETRIEVAL[path]]
        sf = [r[2] for r in V.RETRIEVAL[path]]
        c1 = C["accent"] if k == 0 else C["second"]
        ax.bar(xs, sf, width=bw * 0.92, color=C["gray"], label="Includes safety" if k == 0 else None)
        ax.bar(xs, hl, bottom=sf, width=bw * 0.92, color=c1, label=f"Health only, term in {name}")
        for x, a, b in zip(xs, hl, sf):
            ax.text(x, a + b + 0.25, str(a + b), ha="center", va="bottom", fontsize=13, color=c1,
                    fontweight="bold" if k == 0 else "normal")
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylim(0, 20)
    ax.set_yticks([0, 4, 8, 12, 16])
    ax.set_ylabel(f"Reports recovered (of {V.SIGNALS_27})")
    ax.set_xlabel("Outcome restriction")
    ax.legend(loc="upper left", fontsize=12, ncol=1, handlelength=1.0)
    save(fig, "f11a")

    w, h = size("f11b")
    fig, axes = plt.subplots(2, 1, figsize=(w, h))
    m = V.MISSED
    parts = [(m["recovered"], "Recovered", C["accent"], "white"), (m["no_rows"], "No rows", C["gray"], C["ink"]),
             (m["term"], "No term\nmatch", LIGHT, C["ink"])]
    ax = axes[0]
    left = 0
    for v, lab, col, tc in parts:
        ax.barh(0, v, left=left, color=col, height=0.5, edgecolor=C["gray"] if col == LIGHT else col, lw=0.8)
        ax.text(left + v / 2, 0, str(v), ha="center", va="center", fontsize=14, color=tc, fontweight="bold")
        ax.text(left + v / 2, -0.42, lab, ha="center", va="top", fontsize=12, color=C["muted"], linespacing=1.1)
        left += v
    ax.set_xlim(0, m["missed"])
    ax.set_ylim(-1.25, 0.5)
    ax.set_title(f"{m['missed']} reports the original rule missed", loc="left", fontsize=13, pad=4)
    ax.axis("off")
    ax = axes[1]
    ax.barh(0, V.WITH_ROWS, color=C["second"], height=0.5)
    ax.barh(0, V.FRAME229 - V.WITH_ROWS, left=V.WITH_ROWS, color=LIGHT, edgecolor=C["gray"], lw=0.8, height=0.5)
    ax.text(V.WITH_ROWS / 2, 0, str(V.WITH_ROWS), ha="center", va="center", color="white", fontsize=14,
            fontweight="bold")
    ax.text(V.WITH_ROWS + (V.FRAME229 - V.WITH_ROWS) / 2, 0, str(V.FRAME229 - V.WITH_ROWS), ha="center",
            va="center", fontsize=14)
    ax.text(V.WITH_ROWS / 2, -0.42, "Rows", ha="center", va="top", fontsize=12, color=C["muted"])
    ax.text(V.WITH_ROWS + (V.FRAME229 - V.WITH_ROWS) / 2, -0.42, "No rows", ha="center", va="top",
            fontsize=12, color=C["muted"])
    ax.set_xlim(0, V.FRAME229)
    ax.set_ylim(-1.25, 0.5)
    ax.set_title(f"{V.FRAME229} RQ3 reports with passages", loc="left", fontsize=13, pad=4)
    ax.axis("off")
    save(fig, "f11b")



def main(folder, mode):
    global V, FIGS
    V = SimpleNamespace(**json.loads((folder / "inputs.json").read_text(encoding="utf-8"))["values"])
    FIGS = folder / "panels"
    FIGS.mkdir(exist_ok=True)
    family, paths = resolve(mode)
    for path in paths:
        font_manager.fontManager.addfont(path)
    configure(family)
    for draw in (f2, f3, f4, f5, f6, f7, f8, f9, f10, f11):
        draw()
    print(f"Rendered {len(list(FIGS.glob('*.pdf')))} panels in {family}.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
