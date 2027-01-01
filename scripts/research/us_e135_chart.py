"""Standalone symbol and virtual portfolio comparison, using the audited exports."""
import json
from pathlib import Path

import pandas as pd

DOC = Path("doc/backtesting/us_e135_20270101")


def read(name):
    return pd.read_csv(DOC/f"{name}.csv", sep=";", decimal=",", keep_default_na=False, na_values=[""])


def main():
    curves = {}
    daily = read("courbes")
    dates = sorted(daily.date.unique())
    for (lot, code), frame in daily.groupby(["contexte","essai"]):
        table = frame.drop(columns=["contexte","essai"]).set_index("date").sort_index()
        assert list(table.index) == dates and table.shape == (251,32)
        curves.setdefault(lot,{})[code] = table.round(2).to_dict("list")
    def symbols(name):
        return json.loads(read(name).set_index("symbol").to_json(orient="index"))
    effects = read("attribution").set_index("portefeuille")
    data = dict(curves=curves, effects=effects.T.to_dict("list"),
                names=symbols("par_titre"), snapshot=symbols("comparaison_2027"),
                dates=pd.to_datetime(dates).strftime("%d/%m").tolist())
    template = Path(__file__).with_name("us_e135_template.html").read_text(encoding="utf-8")
    (DOC/"comparaison.html").write_text(template.replace("__DATA__",json.dumps(
        data, separators=(",",":"), allow_nan=False)), encoding="utf-8")


if __name__ == "__main__":
    main()
