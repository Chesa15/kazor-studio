#!/usr/bin/env python3
"""Generate Kazor Studio Lightroom presets and profiles. Edit LOOKS, then run: python3 build.py"""
import shutil, uuid, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
COLORS = "Red Orange Yellow Green Aqua Blue Purple Magenta".split()
NS = uuid.UUID("6f0d2a52-3d0b-4c0e-9d5f-6b1a7c0e15a1")  # keep: stable IDs across rebuilds

# basic: contrast, highlights, shadows, whites, blacks, texture, clarity, dehaze, vibrance, saturation
# hue/sat/lum (or gray): order of COLORS.  grade: (hue, sat) for shadow, mid, highlight, then balance
LOOKS = [
 dict(name="Clean Natural", desc="Netral dan rapi untuk kerjaan harian",
  basic=(6,-25,18,8,-6,4,3,0,10,0), curve=[(0,0),(64,60),(128,129),(192,197),(255,255)],
  hue=(0,2,-3,5,0,-3,0,0), sat=(-3,-4,-10,-12,-5,-5,-5,-5), lum=(0,5,2,0,0,-4,0,0),
  grade=((220,3),(0,0),(45,3),0), grain=0, vignette=0),
 dict(name="Warm Portrait", desc="Kulit hangat dan lembut untuk portrait",
  basic=(4,-30,22,6,-5,-6,-4,0,8,0), curve=[(0,4),(64,62),(128,132),(192,198),(255,253)],
  hue=(5,3,-6,10,0,-5,0,0), sat=(-6,-6,-15,-25,-15,-15,-10,-8), lum=(4,10,5,-5,0,-5,0,0),
  grade=((30,5),(35,4),(45,7),10), grain=0, vignette=-5),
 dict(name="Moody Earth", desc="Gelap, hijau redup, nuansa tanah",
  basic=(12,-45,10,-10,-12,5,8,4,-5,-5), curve=[(0,12),(64,54),(128,120),(192,188),(255,246)],
  hue=(5,-4,-15,25,10,-10,0,0), sat=(-5,-2,-25,-50,-35,-35,-40,-30), lum=(-4,4,-8,-25,-15,-20,-10,-5),
  grade=((200,7),(35,5),(40,8),-10), grain=12, vignette=-12),
 dict(name="Soft Film", desc="Hitam terangkat dan pudar ala film",
  basic=(-6,-35,20,-6,8,-4,-5,0,5,-6), curve=[(0,20),(64,68),(128,130),(192,193),(255,243)],
  hue=(4,3,-8,15,5,-8,0,-5), sat=(-8,-5,-15,-25,-15,-18,-15,-10), lum=(2,6,3,-5,0,-3,0,0),
  grade=((190,8),(40,3),(48,9),0), grain=22, vignette=0),
 dict(name="Teal Orange", desc="Kontras sinematik, bayangan teal",
  basic=(14,-35,15,6,-10,4,7,4,10,-2), curve=[(0,6),(64,56),(128,127),(192,200),(255,251)],
  hue=(10,2,-15,35,-10,-18,0,0), sat=(-2,6,-20,-35,-5,-8,-35,-30), lum=(0,6,0,-10,-5,-12,0,0),
  grade=((195,16),(30,3),(38,12),5), grain=0, vignette=-8),
 dict(name="Bright Airy", desc="Terang, ringan, warna pastel",
  basic=(-8,-35,38,12,10,-4,-5,0,10,-4), curve=[(0,8),(64,74),(128,143),(192,207),(255,254)],
  hue=(3,2,-5,12,0,-8,0,0), sat=(-5,-6,-20,-30,-18,-15,-12,-8), lum=(5,10,10,12,10,8,5,5),
  grade=((210,4),(0,0),(42,5),10), grain=0, vignette=0),
 dict(name="Golden Hour", desc="Emas hangat untuk sore dan outdoor",
  basic=(8,-32,20,6,-6,0,2,2,14,0), curve=[(0,6),(64,60),(128,130),(192,199),(255,252)],
  hue=(8,-2,-14,-20,0,-5,0,5), sat=(2,6,4,-18,-20,-18,-15,-8), lum=(0,6,6,-4,-5,-8,0,0),
  grade=((25,7),(38,8),(45,16),15), grain=0, vignette=-6),
 dict(name="Mono Contrast", desc="Hitam putih kontras tegas",
  basic=(18,-30,15,12,-15,8,10,3,0,0), curve=[(0,3),(64,52),(128,128),(192,204),(255,254)],
  gray=(8,14,10,-8,-15,-22,-8,0), grade=((0,0),(0,0),(0,0),0), grain=18, vignette=-8),
]
BASIC = "Contrast2012 Highlights2012 Shadows2012 Whites2012 Blacks2012 Texture Clarity2012 Dehaze Vibrance Saturation".split()

def sgn(v): return f"+{v}" if v > 0 else str(v)

def settings(k, profile):
    """Every preset writes the same keys, so switching presets leaves no residue."""
    a = {}
    if not profile:
        a |= {n: sgn(v) for n, v in zip(BASIC, k["basic"])}
        a |= {"GrainAmount": k["grain"], "GrainSize": 25, "GrainFrequency": 50,
              "PostCropVignetteAmount": sgn(k["vignette"]), "PostCropVignetteMidpoint": 40,
              "PostCropVignetteFeather": 80, "PostCropVignetteRoundness": 0,
              "PostCropVignetteStyle": 1, "PostCropVignetteHighlightContrast": 0}
    mono = "gray" in k
    a["ConvertToGrayscale"] = mono
    if mono:
        a |= {f"GrayMixer{c}": sgn(v) for c, v in zip(COLORS, k["gray"])}
    else:
        for p, key in (("Hue","hue"),("Saturation","sat"),("Luminance","lum")):
            a |= {f"{p}Adjustment{c}": sgn(v) for c, v in zip(COLORS, k[key])}
    sh, mid, hi, bal = k["grade"]
    a |= {"SplitToningShadowHue": sh[0], "SplitToningShadowSaturation": sh[1],
          "SplitToningHighlightHue": hi[0], "SplitToningHighlightSaturation": hi[1],
          "SplitToningBalance": sgn(bal), "ColorGradeMidtoneHue": mid[0], "ColorGradeMidtoneSat": mid[1],
          "ColorGradeShadowLum": 0, "ColorGradeMidtoneLum": 0, "ColorGradeHighlightLum": 0,
          "ColorGradeBlending": 60, "ColorGradeGlobalHue": 0, "ColorGradeGlobalSat": 0, "ColorGradeGlobalLum": 0,
          "ToneCurveName2012": "Custom"}
    return a

def xmp(i, k, profile):
    kind = "Look" if profile else "Normal"
    name = f"KZ {i:02d} {k['name']}"
    a = {"PresetType": kind, "Cluster": "", "UUID": uuid.uuid5(NS, kind + k["name"]).hex.upper(),
         "SupportsAmount": True, "SupportsColor": True, "SupportsMonochrome": True,
         "SupportsHighDynamicRange": True, "SupportsNormalDynamicRange": True,
         "SupportsSceneReferred": True, "SupportsOutputReferred": True}
    if profile: a["RequiresRGBTables"] = False
    a |= {"CameraModelRestriction": "", "Copyright": "Kazor Studio", "ContactInfo": "",
          "Version": "13.0", "ProcessVersion": "11.0"}
    a |= settings(k, profile) | {"HasSettings": True}
    attrs = "\n".join(f'   crs:{n}="{escape(str(v))}"' for n, v in a.items())
    alt = lambda t, v: (f"   <crs:{t}>\n    <rdf:Alt>\n     <rdf:li xml:lang=\"x-default\">{escape(v)}</rdf:li>\n"
                        f"    </rdf:Alt>\n   </crs:{t}>\n")
    def seq(t, pts):
        return (f"   <crs:{t}>\n    <rdf:Seq>\n" + "".join(f"     <rdf:li>{x}, {y}</rdf:li>\n" for x, y in pts)
                + f"    </rdf:Seq>\n   </crs:{t}>\n")
    line = [(0,0),(255,255)]
    body = (alt("Name", name) + alt("ShortName", "") + alt("SortName", "")
            + alt("Group", "Kazor Studio Profiles" if profile else "Kazor Studio") + alt("Description", k["desc"])
            + seq("ToneCurvePV2012", k["curve"])
            + "".join(seq(f"ToneCurvePV2012{c}", line) for c in ("Red","Green","Blue")))
    return name, f"""<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
{attrs}>
{body}  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
"""

for folder, profile in (("presets", False), ("profiles", True)):
    out = ROOT / folder
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    with zipfile.ZipFile(ROOT / f"kazor-{folder}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for i, k in enumerate(LOOKS, 1):
            name, text = xmp(i, k, profile)
            f = out / f"{name}.xmp"
            f.write_text(text, encoding="utf-8")
            z.write(f, f.name)
