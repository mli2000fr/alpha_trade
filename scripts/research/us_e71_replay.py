"""E71: use E70 settlement unchanged with isolated per-process rule tables."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

from scripts.research import us_e70_replay as engine
from scripts.research.us_e71_rebonds import ARMS, EXCEPTIONS, FLAG, FLAGS, OUT, base, cap, prior, verify


def replay(selection):
    # The archived worker still checks the N and C paths against E69.
    # No settings or files in E70 or the application are changed.
    with patch.multiple(engine, ARMS=ARMS, EXCEPTIONS=EXCEPTIONS, FLAG=FLAG, FLAGS=FLAGS, OUT=OUT):
        return engine.replay(selection)


def main():
    verify()
    cap.engine.replay.base.verify_sources()
    base.verified(prior.DOC, [Path(f) for f in json.loads((prior.DOC / "manifest.json").read_bytes())["sha256"]])
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, (*cap.LISTS, "B29")))


if __name__ == "__main__":
    main()
