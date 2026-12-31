"""E126. Read-only scale diagnostics on each archived US training vintage."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e126_replay import CACHE, sim
from scripts.research.us_virtual30_train import ROOTS

DOC = Path("doc/backtesting/us_e126_audit_20261231")
VINTAGES = ("bc4fd1", "5b9245", "b08fe0", "eb2be4", "9fd354", "7c13c0", "2320eb", "f84316")
ACTIVE = "f84316"
KEY = ["symbol", "date"]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def changes(x, p):
    x = x.sort_values(KEY).reset_index(drop=True)
    assert not x.duplicated(KEY).any()
    x["adj"] = x.adj_close.fillna(x.close)
    x["op"] = x.open * x.adj / x.close
    x["prev"] = x.groupby("symbol").adj.shift()
    x["precedente"] = x.groupby("symbol").date.shift()
    x["ratio"] = x.op / x.prev
    x["ratio_close"] = x.adj / x.prev
    i = p.dates.get_indexer(x.date)
    col = x.symbol.map(p.cols)
    ok = (i >= 0) & col.notna()
    a, b = i[ok], col[ok].astype(int).to_numpy()
    x.loc[ok, "open_rejeu"] = p.open[a, b]
    x.loc[ok, "close_rejeu"] = p.close[a, b]
    x.loc[ok, "split_rejeu"] = p.split[a, b]
    before = x.groupby("symbol").close_rejeu.shift()
    x["ratio_rejeu"] = x.open_rejeu * x.split_rejeu / before
    x["ecart_facteur"] = x.ratio / x.ratio_rejeu

    def outside(v, threshold):
        return v.gt(threshold) | v.lt(1 / threshold)

    x["divergence"] = outside(x.ecart_facteur, 1.15) | outside(
        x.ratio_close / (x.close_rejeu * x.split_rejeu / before), 1.15
    )
    x["saut"] = outside(x.ratio, 1.4) | outside(x.ratio_close, 1.4)
    x["comparable"] = np.isfinite(x.ecart_facteur)
    x["ecart_niveau"] = outside(x.adj / x.close_rejeu, 1.15)
    x["source_change"] = x.data_source.ne(x.groupby("symbol").data_source.shift()) & x.prev.notna()
    x["invalide"] = ~(
        np.isfinite(x[["close", "low", "high", "open", "adj"]]).all(axis=1)
        & x.low.gt(0)
        & x.adj.gt(0)
        & x.low.le(x[["close", "open"]].min(axis=1))
        & x.high.ge(x[["close", "open"]].max(axis=1))
        & x.is_filled.eq(0)
        & x.volume.gt(0)
    )
    return x


def scan():
    CACHE.mkdir(exist_ok=True, parents=True)
    p = sim.b.Prices({c: pd.read_parquet(sim.OUT / f"{c}.parquet") for c in ("open", "low", "close")})
    outputs = []
    summary = []
    files = {}
    for lot in VINTAGES:
        root = ROOTS[lot]
        names = []
        pieces = []
        for path in sorted(root.glob("chunks/*/bars.parquet")):
            info = json.loads(path.with_name("done.json").read_bytes())
            assert digest(path) == info["files"][path.name]
            files[path.as_posix()] = info["files"][path.name]
            names.extend(info["symbols"])
            pieces.append(pd.read_parquet(path))
        assert sorted(names) == sorted(json.loads((root / "protocol.json").read_bytes())["universe"])
        raw = pd.concat(pieces, ignore_index=True)
        del pieces
        z = changes(raw, p)
        del raw
        flag = z.divergence | z.saut | z.invalide | z.split_rejeu.ne(1) & z.split_rejeu.notna()
        fields = [
            *KEY,
            "precedente",
            "prev",
            "op",
            "adj",
            "ratio",
            "ratio_close",
            "open_rejeu",
            "close_rejeu",
            "ratio_rejeu",
            "ecart_facteur",
            "split_rejeu",
            "data_source",
            "source_change",
            "saut",
            "divergence",
            "invalide",
        ]
        out = z.loc[flag, fields].assign(lot=lot)
        outputs.append(out)
        summary.append(
            {
                "lot": lot,
                "debut": z.date.min(),
                "fin": z.date.max(),
                "titres": z.symbol.nunique(),
                "barres": len(z),
                "comparables": z.comparable.sum(),
                "ecarts_niveau": z.ecart_niveau.sum(),
                "invalides": z.invalide.sum(),
                "sauts": z.saut.sum(),
                "divergences": z.divergence.sum(),
                "titres_divergents": z[z.divergence].symbol.nunique(),
            }
        )
        print(summary[-1], flush=True)
        del z
    save(pd.DataFrame(summary), "lots")
    save(pd.concat(outputs, ignore_index=True), "ruptures")
    (DOC / "barres.json").write_text(json.dumps(files, indent=2), encoding="utf-8")


if __name__ == "__main__":
    scan()
