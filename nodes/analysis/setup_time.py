#%%
import re
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from common import TOOL_COLORS, TOOL_MARKERS, TOOLS, TOOL_NAMES

try:
    get_ipython().run_line_magic("matplotlib", "widget")  # type: ignore[name-defined]
except (NameError, AttributeError):
    pass

out_dir = Path(__file__).parent.parent / "out"

rows = []
for time_file in out_dir.glob("*/*/time"):
    if time_file.parent.name == ".warmup":
        continue
    m = re.match(r"(\w+)-(\d+)", time_file.parent.parent.name)
    if not m:
        continue
    tool, n = m.group(1), int(m.group(2))
    if tool not in TOOLS:
        continue
    run = time_file.parent.name
    t_ns = int(time_file.read_text().strip())
    rows.append({"tool": tool, "n": n, "run": run, "time": t_ns / 1e9})

df = pd.DataFrame(rows)
df

#%%
def agg_with_run(s):
    return pd.Series({
        "median": s["time"].median(),
        "min": s["time"].min(),
        "min_run": s.loc[s["time"].idxmin(), "run"],
        "max": s["time"].max(),
        "max_run": s.loc[s["time"].idxmax(), "run"],
    })

stats = df.groupby(["tool", "n"]).apply(agg_with_run).reset_index()
#print(stats)

pivot = stats.pivot(index="n", columns="tool", values="median")
print(pivot.to_string())
pivot.to_csv(out_dir / "time.csv")

def plot_setup_time(stats, title, path):
    fig, ax = plt.subplots(figsize=(4, 3))
    for tool, group in stats.groupby("tool"):
        group = group.sort_values("n")
        color = TOOL_COLORS.get(tool)
        ax.plot(group["n"], group["median"], marker=TOOL_MARKERS.get(tool), label=TOOL_NAMES.get(tool, tool), color=color)
        ax.fill_between(group["n"], group["min"], group["max"], alpha=0.2, color=color)
    
    ax.set_xlabel("Number of nodes (#)")
    ax.set_ylabel("Time (s)")
    ax.set_title(title, fontsize=10)
    
    # Restore the legend, placing it in the lower right to avoid the top-left inset
    ax.legend(
        loc="lower right", 
        bbox_to_anchor=(1.0, 0.19),
        frameon=True, 
        fancybox=False, 
        edgecolor="black", 
        labelspacing=0.2,
        handletextpad=0.4,
        borderpad=0.25,
        framealpha=1.0,
    )
    
    # Reduce internal padding between data and bounding box
    ax.margins(x=0.03, y=0.03) 
    
    ax.set_xticks([0, 32, 64, 128, 256, 512])
    # Set grid style to dotted so it doesn't clash with the dashed inset lines
    ax.grid(True, linestyle=":", alpha=0.5)

    # Inset: zoomed view for n <= 8
    data_small = stats[stats["n"] <= 8]
    ax_in = ax.inset_axes([0.09, 0.52, 0.38, 0.45])
    
    for tool, group in data_small.groupby("tool"):
        group = group.sort_values("n")
        color = TOOL_COLORS.get(tool)
        ax_in.plot(group["n"], group["median"], marker=TOOL_MARKERS.get(tool), color=color)
        ax_in.fill_between(group["n"], group["min"], group["max"], alpha=0.2, color=color)
    
    ax_in.set_xticks([0, 2, 4, 6, 8])
    ax_in.tick_params(labelsize=6)
    ax_in.grid(True, linestyle=":", alpha=0.5)
    for spine in ax_in.spines.values():
        spine.set_visible(False)

    y0, y1 = ax_in.get_ylim()
    x0, x1 = 0, 8
    xpad = (x1 - x0) * 0.32
    ypad = (y1 - y0) * 0.12
    rx0, rx1 = x0 - xpad, x1 + xpad
    ry0, ry1 = y0 - ypad, y1 + ypad

    ls = dict(linewidth=0.7, linestyle="--", color="black", zorder=10)
    
    # zoom box on main axes
    ax.plot([rx0, rx1, rx1, rx0, rx0], [ry0, ry0, ry1, ry1, ry0], **ls)
    # inset border
    for (xa, ya), (xb, yb) in [((0,0),(1,0)), ((1,0),(1,1)), ((1,1),(0,1)), ((0,1),(0,0))]:
        ax_in.plot([xa, xb], [ya, yb], transform=ax_in.transAxes, clip_on=False, **ls)

    # Connect box corners to inset corners
    from matplotlib.patches import ConnectionPatch
    con1 = ConnectionPatch(xyA=(rx1, ry0), coordsA=ax.transData,
                           xyB=(1, 0), coordsB=ax_in.transAxes,
                           linewidth=0.7, linestyle="--", color="black", alpha=0.3, zorder=9)
    con3 = ConnectionPatch(xyA=(rx0, ry1), coordsA=ax.transData,
                           xyB=(0, 1), coordsB=ax_in.transAxes,
                           linewidth=0.7, linestyle="--", color="black", alpha=0.3, zorder=9)
    fig.add_artist(con1)
    fig.add_artist(con3)

    plt.tight_layout(pad=0.5) 
    plt.savefig(path, dpi=150, bbox_inches="tight", pad_inches=0.02) 
    plt.show()

plot_setup_time(stats, "Setup and cleanup time by tool", out_dir / "setup_time.pdf")

# %%
