"""Build the standalone E134 chart from the reconciled books."""
import json
from pathlib import Path

import pandas as pd

DOC = Path("doc/backtesting/us_e134_20270101")
WORK = Path("artifacts/research/us_e134")


def main():
    q = pd.read_csv(DOC/"qualite.csv", sep=";", decimal=",")
    q = q[q.etape.eq("LONG") & q.periode.str.contains("Q")]
    paths = pd.read_parquet(WORK/"trajectoires.parquet")
    curves = {}
    dates = pd.DatetimeIndex(sorted(paths.date.unique()))
    for (context, arm), frame in paths.groupby(["contexte","variante"]):
        table = frame.pivot(index="date", columns="portefeuille", values="capital")
        assert table.index.equals(dates) and table.shape == (251,32)
        curves.setdefault(context, {})[arm] = table.round(2).to_dict("list")
    data = dict(dates=dates.strftime("%d/%m").tolist(), curves=curves,
                scores=json.loads(q.to_json(orient="records")))
    template = Path(__file__).with_name("us_e134_template.html").read_text(encoding="utf-8")
    (DOC/"comparaison.html").write_text(template.replace("__DATA__",json.dumps(
        data, separators=(",",":"), allow_nan=False)), encoding="utf-8")


if __name__ == "__main__":
    main()
