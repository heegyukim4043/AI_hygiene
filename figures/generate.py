"""Rebuild every plate in an empty temporary directory and check the result before copying."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .inputs import prepare

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["Figure_" + prefix + str(k) for prefix in ("", "S") for k in range(1, 6)]


def generate(data, snapshot, stats, out, mode="auto", full_size=False):
    payload = prepare(data, snapshot, stats)
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as name:
        clean = Path(name)
        (clean / "inputs.json").write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n",
                                           encoding="utf-8")
        env = dict(os.environ, MPLCONFIGDIR=str(clean / "cache"), MPLBACKEND="Agg")
        for module in ("figures.panels", "figures.compose"):
            args = [sys.executable, "-B", "-X", "utf8", "-m", module, str(clean), mode]
            if full_size:
                args.append("--print")
            subprocess.run(args, cwd=ROOT, env=env, check=True)
        expected = {"artwork": ".pdf", "overleaf/figures": ".png", "preview": ".png"}
        files = [clean / "inputs.json", clean / "panel_map.csv"]
        for folder, suffix in expected.items():
            rendered = sorted((clean / folder).glob("*" + suffix))
            if sorted(p.stem for p in rendered) != NAMES:
                raise ValueError(f"Incomplete figure set: {folder}")
            files.extend(rendered)
        panels = sorted((clean / "panels").glob("*.pdf"))
        if len(panels) != 22:
            raise ValueError("Incomplete panel set")
        files.extend(panels)
        digests = {}
        for file in files:
            rel = file.relative_to(clean)
            target = out / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)
            digests[rel.as_posix()] = hashlib.sha256(target.read_bytes()).hexdigest()
        report = {"figure_count": len(NAMES), "panels": len(panels), "font_option": mode,
                  "png_dpi": 1016 if full_size else 230, "sha256": digests}
        (out / "figure_manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return {"plates": len(NAMES), "panels": len(panels), "png_dpi": report["png_dpi"]}

