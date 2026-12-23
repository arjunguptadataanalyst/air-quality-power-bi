"""Draw the README chart from the saved snapshot. Run: python python/chart.py"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from kpis import DATA, LIMIT, WORKING_HOURS, load


def main() -> None:
    hours = load()
    by_hour = hours.groupby(["city", "hour"])["pm2_5"].mean()
    order = hours.groupby("city")["pm2_5"].mean().sort_values(ascending=False).index
    fig, axes = plt.subplots(2, 3, figsize=(11, 5.8), sharex=True, sharey=True)
    for ax, city in zip(axes.flat, order):
        line = by_hour[city]
        working = line.loc[list(WORKING_HOURS)]
        best = working.idxmin()
        ax.axvspan(6, 21, color="#F4F4F4", zorder=0)
        ax.axhline(LIMIT, color="#C2C2C2", linewidth=1, linestyle="--", zorder=1)
        ax.plot(line.index, line.values, color="#257DE0", linewidth=2)
        ax.plot(best, working[best], "o", color="#257DE0", markersize=8,
                markeredgecolor="white", markeredgewidth=2)
        ax.annotate(f"{best:02d}:00, {working[best]:.0f}", (best, working[best]),
                    xytext=(0, -17), textcoords="offset points", ha="center",
                    color="#191919", fontsize=9)
        ax.set_title(city, loc="left", fontsize=11, fontweight="bold", color="#191919")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#C2C2C2")
        ax.tick_params(colors="#666666", length=0, labelsize=9)
        ax.set_xticks([0, 6, 12, 18, 23])
        ax.set_ylim(0, 120)
        ax.set_yticks([0, 60, 120])
    for ax in axes[1]:
        ax.set_xlabel("Hour of day", color="#666666", fontsize=9)
    fig.suptitle("15:00 is the cleanest working hour in four of six cities. Mumbai peaks in the afternoon.",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color="#191919")
    fig.text(0.01, 0.915, "Average PM2.5 in µg/m³, Dec 2025 to Nov 2026. Dot: cleanest working hour. "
             "Grey band: working hours. Dashed line: 60 µg/m³.", color="#666666", fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(DATA.parent / "docs" / "india-pm25-by-hour-six-cities.png", dpi=150)


if __name__ == "__main__":
    main()
