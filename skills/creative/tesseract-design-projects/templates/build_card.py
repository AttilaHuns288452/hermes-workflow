import json, os

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root (.tesseract-work/build_*.py)
lay = json.load(open(os.path.join(D, ".tesseract-work/layout.json")))
lay["dimensions"] = {"width": 1080, "height": 1080}
lay["duration"] = 3.0

# Registered family names come from the project's fonts.json, never from CSS.
fonts = json.load(open(os.path.join(D, ".tesseract-work/fonts.json")))["fonts"]
addr = {f["assetId"]: f["properties"]["faces"][0]["familyName"] for f in fonts}
FONT_TITLE = "font-<asset-id-1>"
FONT_BODY = "font-<asset-id-2>"
FONT_MONO = "font-<asset-id-3>"


def hexc(h):
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)] + [1.0]


BK = hexc("#eaf2fc")
INK = hexc("#15385e")
ACCENT = hexc("#1d4ed8")


def xf(x=0, y=0):
    return {"anchorPoint": [0, 0], "opacity": 100.0, "orientation": [0, 0, 0], "position": [x, y],
            "rotation": 0.0, "rotationX": 0.0, "rotationY": 0.0, "scale": [100, 100],
            "skew": 0.0, "skewAxis": 0.0}


def rect(lid, name, x, y, w, h, color, roundness=0.0):
    return {"activeRange": {"start": 0, "duration": 3000}, "blendMode": "normal", "id": lid, "name": name,
            "rect": {"fillColor": color, "fillEnabled": True, "position": [0, 0], "roundness": roundness,
                     "size": [w, h], "strokeEnabled": False, "strokeWidth": 0.0},
            "transform": xf(x, y), "type": "Rect"}


def text(lid, name, box, content, size, color, font, axes=None, leading=None,
         tracking=0.0, just="left", caps=False, boxfit=None):
    st = {"fillColor": color, "fillEnabled": True, "fontAssetId": font,
          "fontFamily": addr.get(font, font), "fontSize": size, "fontStyle": "Regular",
          "justification": just, "strokeOverFill": False, "strokeWidth": 0.0,
          "tracking": tracking, "boxText": True,
          "boxPosition": [box[0], box[1]], "boxSize": [box[2], box[3]],
          "allCaps": caps, "text": content}
    if leading:
        st["leading"] = leading
    if axes:
        st["fontVariations"] = {"id": 2000 + lid, "axes": axes}
    if boxfit:
        st["boxFit"] = boxfit
    return {"activeRange": {"start": 0, "duration": 3000}, "blendMode": "normal", "id": lid,
            "name": name, "sourceText": st, "transform": xf(0, 0), "type": "Text"}


def image(lid, name, asset, x, y, w, h, fit="cover", radius=None):
    # radius is a FRACTION of layer size: 0.08 ~= 10px corner on a 436px layer; >=1 = pill
    d = {"activeRange": {"start": 0, "duration": 3000}, "blendMode": "normal", "id": lid, "name": name,
         "source": {"assetId": asset, "fit": fit, "sourceRect": {"x": 0, "y": 0, "width": w, "height": h}},
         "transform": xf(x, y), "type": "Image"}
    if radius is not None:
        d["cornerRadius"] = radius
    return d


HEAD = chr(10).join(["Line one of the headline", "line two."])

# layers[0] is FRONTMOST: front labels/buttons first, background rect LAST.
layers = [
    text(12, "cta-label", (64, 816, 352, 40), "Get started", 26, [1.0, 1.0, 1.0, 1.0], FONT_BODY,
         {"wght": 600}, just="center", boxfit="shrink"),
    rect(11, "cta-bg", 64, 800, 352, 64, ACCENT, roundness=10),
    text(17, "headline", (64, 152, 952, 220), HEAD, 88, INK, FONT_TITLE,
         {"wght": 700, "opsz": 24, "wdth": 100}, leading=96),
    text(21, "site-url", (64, 928, 420, 30), "example.com", 19, INK, FONT_MONO, {"wght": 500}),
    image(10, "photo", "<asset-id>", 580, 398, 436, 516, fit="cover", radius=0.08),
    rect(30, "bg", 0, 0, 1080, 1080, BK),
]
lay["composition"]["layers"] = layers
json.dump(lay, open(os.path.join(D, ".tesseract-work/layout.json"), "w"), indent=1)
print("layers", len(layers))
