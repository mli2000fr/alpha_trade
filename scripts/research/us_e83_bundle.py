"""Package the 30 frozen E82 pilot models and their exact shuffled assignments."""

import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import pandas as pd

from scripts.research.us_e82_selection import OUT, model, old


def main():
    hashes = json.loads((OUT / "train.json").read_bytes())

    def checked(path):
        data = path.read_bytes()
        if sha256(data).hexdigest() != hashes[path.as_posix()]:
            raise ValueError(path)
        return data

    profile = pd.read_csv(io.BytesIO(checked(old.DOC / "families.csv")), index_col="symbol")
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        assignments = {}
        for seed in range(81, 86):
            name = f"R{seed}"
            groups = np.random.default_rng(seed).permutation(profile.family)
            assignments[name] = dict(zip(profile.index, groups.tolist(), strict=True))
            for group in range(1, 7):
                archive.writestr(
                    ZipInfo(f"{name}_{group}.txt"), checked(model(seed, group)), compress_type=ZIP_DEFLATED
                )
        archive.writestr(ZipInfo("groups.json"), json.dumps(assignments, sort_keys=True), compress_type=ZIP_DEFLATED)
    path = Path("service/q051_paper/models/e83.zip")
    data = output.getvalue()
    if path.exists() and path.read_bytes() != data:
        raise ValueError("Existing bundle differs")
    if not path.exists():
        path.write_bytes(data)
    print(sha256(data).hexdigest())


if __name__ == "__main__":
    main()
