#!/usr/bin/env python3
"""Packs the emulator and this project's games into one page, build/arcade.html. Run after `blood run`."""
import base64, json, pathlib

here = pathlib.Path(__file__).parent
build = here.parent / "build"
pack = lambda path: base64.b64encode(path.read_bytes()).decode()
# `jump` is the button the space bar presses. Wickfall is the bigger build under the old id, so best scores stay.
# What each button does, for thumbs. `dash` marks a game where a double tap on the pad dashes.
touch = {
    "wick-knight": {"A": "slash", "B": "jump", "dash": True,
                    "how": "Tap left or right twice to dash. Hold A to shoot. Down + B rolls. Up picks up. Hold down + A to heal. B kicks off walls."},
    "wickfall": {"A": "jump", "B": "gift", "how": "A jumps, and shoots down when you're in the air. B takes a gift at a camp."},
}
games = [{"id": name, "touch": touch.get(name, {}), "name": title, "jump": jump, "rom": pack(build / f"{rom}.gbc")}
         for name, rom, title, jump in [("wick-knight", "wick-knight", "Wick", "B"), ("wickfall", "wickfall-more", "Wickfall", "A"),
                                        ("pepper-pop", "pepper-pop", "Pepper Pop", "A")]]
engine = (
    f"<script>/* {(here / 'binjgb-LICENSE').read_text().replace('*/', '')} */\n"
    + (here / "binjgb.js").read_text().replace("</script", "<\\/script")
    + f"</script>\n<script>const WASM = {json.dumps(pack(here / 'binjgb.wasm'))};\nconst BUILT_IN = {json.dumps(games)};</script>"
)
page = (here / "index.html").read_text()
assert "<!--ENGINE-->" in page
(build / "arcade.html").write_text(page.replace("<!--ENGINE-->", engine))
