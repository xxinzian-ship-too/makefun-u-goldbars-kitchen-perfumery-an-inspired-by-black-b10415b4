"""Kitchen perfumery formula card, emitted as a single entry.txt line."""

import os
import tempfile
from pathlib import Path

FORMULA = "Black Opium-inspired kitchen perfume, 100g batch (original, notes only): coffee absolute 6g, vanilla absolute 7g, jasmine absolute 3g, orange blossom 2g, pear accord 3g, pink pepper 1g, patchouli 4g, cedarwood 3g, perfumer's alcohol 71g. Weigh resins and absolutes first, warm the bottle in your hands until they loosen, add florals, pear and pepper, then alcohol last; swirl gently, never shake. Keep the coffee bitter and dark against the vanilla so it reads as deep gourmand, not a cafe. Seal and macerate dark and cool 21-28 days, swirling every few days; chill 2 hours, filter through coffee paper, cure 7 more days. Patch-test one drop on the inner elbow for 24 hours; stop if it itches or reddens. Skin-safe materials only; keep from flames, eyes and children."
CAP = 1000  # maximum characters allowed on the formula card


class CardError(RuntimeError):
    pass


def validate(card):
    lines = card.splitlines()
    if len(lines) != 1:
        raise CardError("formula must be exactly one line")
    if len(card) > CAP:
        raise CardError(f"formula is {len(card)} chars, cap is {CAP}")
    return card


def output_path():
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    directory = Path(configured) if configured else Path("/output")
    directory.mkdir(parents=True, exist_ok=True)
    return directory / "entry.txt"


def atomic_write(path, content):
    descriptor, scratch = tempfile.mkstemp(dir=str(path.parent), prefix=".entry-")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(scratch, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(scratch)
        except FileNotFoundError:
            pass
        raise


def run():
    card = validate(FORMULA)
    path = output_path()
    atomic_write(path, card + "\n")
    echoed = path.read_text(encoding="utf-8")
    if echoed.rstrip("\n") != card or echoed.count("\n") != 1:
        raise CardError("verification failed after writing")
    print(f"entry.txt ready: {len(card)}/{CAP} chars -> {path}")


if __name__ == "__main__":
    run()
