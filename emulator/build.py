#!/usr/bin/env python3
"""Packs the emulator and this project's games into one page, build/arcade.html. Run after `blood run`."""
import base64, json, pathlib

here = pathlib.Path(__file__).parent
build = here.parent / "build"
pack = lambda path: base64.b64encode(path.read_bytes()).decode()
games = [{"id": name, "name": title, "rom": pack(build / f"{name}.gbc")}
         for name, title in [("wick-knight", "Wick"), ("wickfall", "Wickfall"), ("pepper-pop", "Pepper Pop")]]
engine = (
    f"<script>/* {(here / 'binjgb-LICENSE').read_text().replace('*/', '')} */\n"
    + (here / "binjgb.js").read_text().replace("</script", "<\\/script")
    + f"</script>\n<script>const WASM = {json.dumps(pack(here / 'binjgb.wasm'))};\nconst BUILT_IN = {json.dumps(games)};</script>"
)
page = (here / "index.html").read_text()
assert "<!--ENGINE-->" in page
(build / "arcade.html").write_text(page.replace("<!--ENGINE-->", engine))
