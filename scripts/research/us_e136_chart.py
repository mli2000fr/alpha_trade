"""Generate the portable dashboard from the audited tables without external assets."""
import json
from pathlib import Path
import pandas as pd

DOC = Path("doc/backtesting/us_e136_20270101")


def read(name):
    return pd.read_csv(DOC/f"{name}.csv",sep=";",decimal=",",keep_default_na=False,na_values=[""])


def main():
    daily = read("suivi")
    stages = read("etapes")
    assert not daily.duplicated(["lot","etape","date"]).any()
    assert daily.groupby(["lot","etape"]).size().eq(251).all()
    data = {"days":json.loads(daily.to_json(orient="records")),
            "stages":json.loads(stages.to_json(orient="records"))}
    template = Path(__file__).with_name("us_e136_template.html").read_text(encoding="utf-8")
    (DOC/"comparaison.html").write_text(template.replace("__DATA__",json.dumps(
        data, separators=(",",":"), allow_nan=False)), encoding="utf-8")


if __name__=="__main__":
    main()
