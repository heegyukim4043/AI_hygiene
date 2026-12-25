"""Optional overview for the repository, separate from the manuscript figures."""
def plot(data, output):
    from matplotlib.figure import Figure
    navy, green, ink, muted = "#183859", "#087267", "#132F46", "#496072"
    fig = Figure(figsize=(10.5, 5), facecolor="white")
    fig.text(.06, .91, "What changes with selection?", fontsize=19, weight="bold", color=ink)
    fig.text(.06, .85, "Historical role assignments and the retrieval of recorded outcome signals",
             color=muted, size=11)
    ax = fig.add_axes([.06, .24, .38, .47])
    bx = fig.add_axes([.57, .24, .39, .47])
    counts = [r["direct"] for r in data["stages"][::3]]
    ax.bar(range(3), counts, color=[navy, green, green], width=.56)
    ax.set_xticks(range(3), ["Register", "Fixed set", "Filtered"])
    ax.set_ylim(0, max(counts)*1.21)
    for i, val in enumerate(counts):
        ax.text(i, val + max(counts)*.04, str(val), ha="center", weight="bold", color=ink)
    ax.set_title("A    Direct assignments", loc="left", color=ink, pad=12, weight="bold")
    seq = data["retrieval"][:4]
    for key, sign, colour, label in (
            ("health_only", "o", green, "Health only"), ("safety", "s", navy, "Safety")):
        values = [x[key] for x in seq]
        bx.plot(range(4), values, marker=sign, color=colour, label=label, lw=2.2, ms=7)
        for i, val in enumerate(values):
            bx.text(i, val+.48 if key=="health_only" else val-.95, str(val),
                    ha="center", weight="bold", color=colour)
    bx.set_xticks(range(4), ["Safety", "Add\nhealth", "Add\nexhaustion", "Any\noutcome"])
    bx.set_xlim(-.3, 3.3)
    bx.set_ylim(-.4, 11)
    bx.set_title("B    Reports recovered", loc="left", color=ink, pad=12, weight="bold")
    bx.legend(frameon=False, loc="upper left", fontsize=9)
    for a in (ax, bx):
        a.spines[["top", "right", "left"]].set_visible(False)
        a.spines["bottom"].set_color("#AEC0CE")
        a.tick_params(length=0, pad=7, colors=ink)
        a.yaxis.set_visible(False)
    fig.text(.06, .057, "A   The fixed set holds report membership constant.      "
             "B   The management term can occur in the title or exposure field.", color=muted, size=9.3)
    fig.savefig(output / "selection.png", dpi=200)
