"""Show the gain from reducing purchases separately from that of the six exceptions."""

from matplotlib.figure import Figure


def money(value):
    return f"{value:+,.0f} $".replace(",", " ") if abs(value) >= 0.5 else "0 $"


def plot(pairs, frame, effects, path):
    navy, teal, gray, red = "#163752", "#007869", "#d0dfe9", "#ac4829"
    fig = Figure(figsize=(11, 8), dpi=128, facecolor="white")
    fig.text(
        0.045, 0.932, "E99    |    Que rapportent les exceptions au demi-achat ?", size=17.7, weight="bold", color=navy
    )
    fig.text(
        0.045,
        0.884,
        "Du 3 février au 16 octobre 2026    ·    100 000 $ au départ    ·    Frais de 0,08 % par côté",
        size=11,
        color=navy,
    )
    long = frame[(frame.bp == 8) & (frame.sessions == 178)].set_index("arm").end
    blocks = [
        ("50 % au lieu de 75 %", long.B - long.R),
        ("Exceptions selon les votes", long.A - long.B),
        ("Total face à E96-C", long.A - long.R),
    ]
    for i, (label, v) in enumerate(blocks):
        fig.text(0.045 + i * 0.325, 0.804, label, color=navy, size=11, weight="bold")
        fig.text(0.045 + i * 0.325, 0.745, money(v), color=teal if v > 0 else red, size=20, weight="bold")
    x = effects[effects.bp == 8].sort_values("entry")
    ax = fig.add_axes([0.245, 0.343, 0.67, 0.29])
    ax.set_title(
        "Contribution de chaque exception au solde d’E98-B face à E99 uniforme",
        loc="left",
        pad=16,
        size=11,
        weight="bold",
        color=navy,
    )
    v = x.contribution.values
    ax.barh(range(len(x)), v, color=[teal if t >= 0 else red for t in v], height=0.62)
    ax.axvline(0, color=navy, linewidth=1)
    ax.set_yticks(
        range(len(x)),
        [f"{row.entry[8:]}/{row.entry[5:7]}   {row.symbol}   ·   {row.votes} voix" for row in x.itertuples()],
    )
    w = max(max(abs(v)), 1)
    ax.set_xlim(min(0, min(v)) - 0.22 * w, max(0, max(v)) + 0.22 * w)
    for i, t in enumerate(v):
        ax.text(
            t + (0.025 if t >= 0 else -0.025) * w,
            i,
            money(t),
            ha="left" if t >= 0 else "right",
            va="center",
            color=navy,
            weight="bold",
            size=10,
        )
    ax.set_xticks([])
    ax.tick_params(length=0, pad=12, colors=navy)
    ax.spines[:].set_visible(False)
    ax.invert_yaxis()
    fig.text(
        0.045,
        0.293,
        "Les 64 combinaisons de dates tiennent compte de l’effet sur les achats suivants. Les contributions sont arrondies.",
        size=9.6,
        color=navy,
    )
    pair = pairs.query("bp==8 and sessions==40 and arm=='B' and ref=='A'").iloc[0]
    fig.text(
        0.045,
        0.21,
        "Sur 139 départs de 40 séances, comment se classe E99 uniforme face à E98-B ?",
        color=navy,
        weight="bold",
        size=11.4,
    )
    ax = fig.add_axes([0.045, 0.111, 0.91, 0.068])
    left = 0
    for v, label, color in [
        (pair.wins, "mieux", teal),
        (pair.ties, "à égalité", gray),
        (pair.losses, "moins bien", red),
    ]:
        ax.barh([0], [v], left=left, color=color)
        ax.text(
            left + v / 2,
            0,
            f"{int(v)} {label}",
            ha="center",
            va="center",
            weight="bold",
            size=10,
            color=navy if color == gray else "white",
        )
        left += v
    ax.set_xlim(0, left)
    ax.axis("off")
    fig.text(
        0.045,
        0.048,
        "Les périodes se chevauchent et plusieurs départs peuvent inclure le même achat.",
        size=10,
        color=navy,
    )
    fig.savefig(path)
