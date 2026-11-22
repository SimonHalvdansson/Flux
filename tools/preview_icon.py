"""Build the offline motion viewer. Pass --sync-android to export the chosen study to Flux."""
import argparse
import base64
import math
from dataclasses import dataclass
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
ANDROID = "http://schemas.android.com/apk/res/android"
AAPT = "http://schemas.android.com/aapt"
A = "{" + ANDROID + "}"
ET.register_namespace("android", ANDROID)
ET.register_namespace("aapt", AAPT)
MARK = ET.parse(RES / "values/icon_paths.xml").find("string[@name='flux_mark_path']").text
ART = ET.parse(RES / "drawable/ic_launcher_foreground.xml").find("group")
INK = ART.find("path").get(A + "fillColor")
TRANSFORM = {k.removeprefix(A): v for k, v in ART.attrib.items()}
DURATION = 620
GLOW_MS = 240
GLOW_START = .14

LEFT = "M61,850 C165,745 211,638 259,489 C302,350 362,120 481,120"
RIGHT = "M481,120 C600,120 660,350 703,489 C751,638 797,745 901,850"
UP_RIGHT = "M901,850 C797,745 751,638 703,489 C660,350 600,120 481,120"
CROSS = "M220,645 C318,522 397,480 481,480 C565,480 644,522 742,645"


@dataclass(frozen=True)
class Stroke:
    path: str
    width: int
    delay: int
    duration: int


@dataclass(frozen=True)
class Study:
    name: str
    caption: str
    strokes: tuple
    fill_rise: bool = False


outer, inner = MARK.split("ZM")
STUDIES = {
    "stroke": Study("Pen stroke", "One stroke climbs over the crown. A second draws the crossbar.", (
        Stroke(LEFT + RIGHT.removeprefix("M481,120"), 154, 10, 440),
        Stroke(CROSS, 106, 270, 250))),
    "converge": Study("Twin currents", "Two strokes rise from the tips and meet at the top.", (
        Stroke(LEFT, 154, 22, 426), Stroke(UP_RIGHT, 154, 60, 402),
        Stroke("M220,645 C318,522 397,480 481,480", 106, 280, 225),
        Stroke("M742,645 C644,522 565,480 481,480", 106, 295, 220))),
    "contour": Study("Contour fill", "The edges trace an outline, then colour rises through it.", (
        Stroke(outer + "Z", 23, 0, 400), Stroke("M" + inner, 22, 100, 285)), True),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {A + k: str(v) for k, v in attrs.items()})


def target(avd, name, prop, start, end, delay, duration):
    animator = ET.SubElement(node(avd, "target", name=name), "{" + AAPT + "}attr",
                             {"name": "android:animation"})
    if delay:
        animator = node(animator, "set", ordering="sequentially")
        node(animator, "objectAnimator", propertyName=prop, valueFrom=start, valueTo=start,
             valueType="floatType", duration=delay)
    node(animator, "objectAnimator", propertyName=prop, valueFrom=start, valueTo=end,
         valueType="floatType", duration=duration, interpolator="@android:interpolator/fast_out_slow_in")


# Elliptical colour fields fitted to the visible area of the launcher background.
# Values are centre, Gaussian standard deviations, angle, opacity and colour in source coordinates.
LIGHTS = (
    (.734, .397, .216, .104, 11.8, 1, "f9cdf8"),
    (.415, .574, .124, .086, 12.6, .951, "cec4f9"),
    (.236, .638, .130, .044, 48.8, .981, "525ffb"),
    (.330, .723, .177, .066, 1.65, .895, "747dfb"),
)


def splash_background(vector, avd):
    node(vector, "clip-path", pathData="M480,160a320,320 0,1 1,0 640a320,320 0,1 1,0 -640Z")
    node(vector, "path", fillColor="#f4f7f7", pathData="M0,0h960v960H0Z")
    for i, (x, y, sx, sy, angle, opacity, rgb) in enumerate(LIGHTS):
        group = node(vector, "group", translateX=round(960*x, 2), translateY=round(960*y, 2),
                     scaleX=round(960*sx*3, 2), scaleY=round(960*sy*3, 2), rotation=angle)
        light = node(group, "path", name=f"light{i}", pathData="M-1,-1H1V1H-1Z")
        fill = ET.SubElement(light, "{" + AAPT + "}attr", {"name": "android:fillColor"})
        gradient = node(fill, "gradient", type="radial", centerX=0, centerY=0, gradientRadius=1)
        for j in range(9):
            fraction = j / 8
            alpha = 0 if j == 8 else round(255 * opacity * math.exp(-4.5*fraction**2))
            node(gradient, "item", offset=fraction, color=f"#{alpha:02x}{rgb}")
        target(avd, f"light{i}", "fillAlpha", GLOW_START, 1, 0, GLOW_MS)


def android_art(study, splash):
    avd = ET.Element("animated-vector")
    art = ET.SubElement(avd, "{" + AAPT + "}attr", {"name": "android:drawable"})
    size = "432dp" if splash else "108dp"
    vector = node(art, "vector", width=size, height=size, viewportWidth=960, viewportHeight=960)
    if splash:
        splash_background(vector, avd)
    shape = node(vector, "group", **TRANSFORM)
    node(shape, "clip-path", pathData="@string/flux_mark_path")
    for i, stroke in enumerate(study.strokes):
        node(shape, "path", name=f"ink{i}", pathData=stroke.path, strokeColor=INK,
             strokeWidth=stroke.width, strokeLineCap="round", strokeLineJoin="round", trimPathEnd=0)
        target(avd, f"ink{i}", "trimPathEnd", 0, 1, stroke.delay, stroke.duration)
    if study.fill_rise:
        liquid = node(shape, "group", name="liquid", translateY=820)
        node(liquid, "path", fillColor=INK, pathData="M0,75 Q250,10 481,75 T960,75 V920 H0Z")
        target(avd, "liquid", "translateY", 820, -75, 225, 355)
    # Default drawable state is a complete icon, including when Android skips playback.
    node(shape, "path", name="finished", pathData="@string/flux_mark_path", fillColor=INK)
    target(avd, "finished", "fillAlpha", 0, 1, 520, DURATION - 520)
    ET.indent(avd, space="    ")
    return '<!-- Generated by tools/preview_icon.py from the selected motion study. -->\n' + ET.tostring(avd, encoding="unicode") + "\n"


def animate(attribute, start, end, delay, duration):
    return (f'<animate attributeName="{attribute}" from="{start}" to="{end}" begin="{delay}ms" '
            f'dur="{duration}ms" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .2 1"/>')


def svg(key, study):
    strokes = []
    for stroke in study.strokes:
        strokes.append(f'<path d="{stroke.path}" pathLength="1" stroke="{INK}" stroke-width="{stroke.width}" '
                       f'fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1" '
                       f'stroke-dashoffset="1" opacity="0">{animate("opacity", 0, 1, stroke.delay, 12)}'
                       f'{animate("stroke-dashoffset", 1, 0, stroke.delay, stroke.duration)}</path>')
    liquid = ""
    if study.fill_rise:
        liquid = ('<g transform="translate(0 820)"><animateTransform attributeName="transform" type="translate" '
                  'from="0 820" to="0 -75" begin="225ms" dur="355ms" fill="freeze" calcMode="spline" '
                  'keyTimes="0;1" keySplines=".4 0 .2 1"/><path d="M0,75 Q250,10 481,75 T960,75 V920 H0Z" '
                  f'fill="{INK}"/></g>')
    move = f'translate({TRANSFORM["translateX"]} {TRANSFORM["translateY"]}) scale({TRANSFORM["scaleX"]} {TRANSFORM["scaleY"]})'
    return f'''<svg class="icon" viewBox="160 160 640 640" role="img" aria-label="{study.name}">
    <defs><clipPath id="{key}-mask"><circle cx="480" cy="480" r="320"/></clipPath>
    <clipPath id="{key}-mark"><path d="{MARK}"/></clipPath></defs>
    <g clip-path="url(#{key}-mask)"><rect width="960" height="960" fill="#f4f7f7"/>
    <use href="#launcher-light" opacity="{GLOW_START}">{animate("opacity", GLOW_START, 1, 0, GLOW_MS)}</use>
    <g transform="{move}"><g clip-path="url(#{key}-mark)">{''.join(strokes)}{liquid}
    <path fill="{INK}" d="{MARK}" opacity="0">{animate("opacity",0,1,520,DURATION-520)}</path></g></g></g></svg>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync-android", choices=STUDIES, metavar="STUDY",
                        help="export stroke, converge or contour as the native launch animation")
    args = parser.parse_args()
    if args.sync_android:
        for file, splash in [("flux_mark_motion", False), ("flux_splash_motion", True)]:
            (RES / f"drawable/{file}.xml").write_text(android_art(STUDIES[args.sync_android], splash), encoding="utf-8")
    background = base64.b64encode((RES / "mipmap-xxxhdpi/ic_launcher_background.webp").read_bytes()).decode()
    light = (f'<svg width="0" height="0" aria-hidden="true" style="position:absolute"><defs>'
             f'<image id="launcher-light" href="data:image/webp;base64,{background}" width="960" height="960"/>'
             '</defs></svg>')
    cards = [f'<article>{svg(key, study)}<h2>{escape(study.name)}</h2><p>{escape(study.caption)}</p></article>'
             for key, study in STUDIES.items()]
    page = Path(__file__).with_name("icon_motion.html").read_text(encoding="utf-8")
    output = ROOT / "build/icon-motion.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(page.replace("<!-- studies -->", light + "".join(cards))
                      .replace("__DURATION__", str(DURATION)), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
