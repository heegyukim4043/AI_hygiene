"""Use one type family in both plotting and PDF composition. No font downloads."""
import os
from pathlib import Path


def resolve(mode):
    from matplotlib import get_data_path

    windows_fonts = Path(os.environ.get("WINDIR", str(Path.home()))) / "Fonts"
    folder = Path(os.environ.get("PAPER1_FONTS", windows_fonts))
    paths = [folder / name for name in ("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf")]
    if mode != "portable" and all(p.is_file() for p in paths[:3]):
        return "Times New Roman", [p for p in paths if p.is_file()]
    if mode == "times":
        raise FileNotFoundError("Provide Times New Roman in PAPER1_FONTS or use --font portable.")
    base = Path(get_data_path()) / "fonts" / "ttf"
    return "STIXGeneral", [base / ("STIXGeneral" + s + ".ttf") for s in ("", "Bol", "Italic", "BolIta")]
