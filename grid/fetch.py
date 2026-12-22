"""Get the benchmark data and model files. Look at the licence and the sizes first.

python grid/fetch.py card      # licence, files and sizes; downloads the dataset card only
python grid/fetch.py data      # the pinned dataset revision
python grid/fetch.py model small
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

from huggingface_hub import HfApi, hf_hub_download, snapshot_download

from gridlib import DATA, RAW, REVISION

REPO = "OpenSTEF/liander2024-stef-benchmark"
MODELS = "OpenSTEF/chronos-3-onnx"


def main() -> None:
    what = sys.argv[1]
    if what == "card":
        api = HfApi()
        for repo, kind, rev in ((REPO, "dataset", REVISION), (MODELS, "model", None)):
            info = api.repo_info(repo, repo_type=kind, revision=rev, files_metadata=True)
            print(repo, info.sha, getattr(info.card_data, "license", None), info.gated)
            for f in info.siblings:
                print(f"   {(f.size or 0) / 1e6:9.2f} MB  {f.rfilename}")
            p = hf_hub_download(
                repo, "README.md", repo_type=kind, revision=rev, local_dir=DATA / "cards" / kind
            )
            print(Path(p).read_text())
    elif what == "data":
        snapshot_download(
            REPO,
            repo_type="dataset",
            revision=REVISION,
            local_dir=RAW,
            max_workers=4,
            ignore_patterns=[
                "weather_measurements/*",
                "weather_forecasts/*",
            ],  # not used by the test
        )
    else:
        size = sys.argv[2]
        snapshot_download(
            MODELS,
            allow_patterns=[f"chronos-3-{size}/chronos-3-{size}.*"],
            local_dir=DATA / "models",
            max_workers=2,
        )


if __name__ == "__main__":
    main()
