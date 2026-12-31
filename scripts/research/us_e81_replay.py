"""Run E80's paired simulator on E81 slates and a separate price archive."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

from scripts.research import us_e80_replay as replay
from scripts.research.us_e81_train import ARMS, DOC, OUT, digest


def run(arm, omit):
    with patch.object(replay, "OUT", OUT):
        return replay.run(arm, omit)


def provenance():
    with patch.multiple(replay, OUT=OUT, DOC=DOC, ARMS=ARMS):
        hashes = replay.provenance()
    for name in ("prices", "replay"):
        f = Path(f"scripts/research/us_e81_{name}.py")
        hashes[f.as_posix()] = digest(f)
    return hashes


def main():
    with patch.multiple(replay, OUT=OUT, DOC=DOC, ARMS=ARMS):
        replay.score()
    hashes = provenance()
    omit = run("A", {})
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(run, ARMS[1:], [omit] * (len(ARMS) - 1)))
    (OUT / "replay.json").write_text(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    main()
