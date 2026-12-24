"""Task VII, step 3: puts model.glb, the sky and the painting into one page, model.html, that opens with a double click (it loads three.js from the web).

    python analysis/model3d/make_viewer.py
"""
import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent
b64 = lambda p: base64.b64encode((HERE / p).read_bytes()).decode()      # noqa: E731
t = (HERE / "viewer_template.html").read_text(encoding="utf-8")
for k, p in (("@GLB@", "model.glb"), ("@SKY@", "textures/sky.jpg"), ("@PAINTING@", "textures/painting.jpg")):
    assert t.count(k) == 1, k
    t = t.replace(k, b64(p))
(HERE / "model.html").write_text(t, encoding="utf-8", newline="\n")
print("model.html", round(len(t) / 1e6, 1), "MB")
