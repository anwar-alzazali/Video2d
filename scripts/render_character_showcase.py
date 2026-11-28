"""Bangun lembar uji karakter anatomis dan sepuluh pose untuk artefak CI."""
from __future__ import annotations

import json
from pathlib import Path

from video2d.rendering import render_scene

ROOT = Path("benchmark-output")
ASSETS = ROOT / "character-fixture"
ASSETS.mkdir(parents=True, exist_ok=True)
KULIT = "#d9a27e"
BAJU = "#356a9a"
CELANA = "#34465d"
GELAP = "#292b35"
PUTIH = "#fffaf2"


def svg(nama: str, lebar: int, tinggi: int, isi: str) -> None:
    dokumen = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{lebar}" height="{tinggi}" '
        f'viewBox="0 0 {lebar} {tinggi}">{isi}</svg>'
    )
    (ASSETS / f"{nama}.svg").write_text(dokumen, encoding="utf-8")


# Geometri mengikuti ukuran intrinsik; origin segmen berada di pangkal sendi.
svg("torso", 76, 104, f'<path d="M18 4 Q38 2 58 4 L72 24 L64 96 Q38 106 12 96 L4 24Z" fill="{BAJU}" stroke="#244b70" stroke-width="3"/>')
svg("leher", 24, 24, f'<path d="M4 2 Q12 8 20 2 L19 23 L5 23Z" fill="{KULIT}"/>')
svg("kepala", 68, 76, f'<path d="M34 2 C13 2 4 20 7 43 Q9 66 34 73 Q59 66 61 43 C64 20 55 2 34 2Z" fill="{KULIT}" stroke="#9d6d55" stroke-width="2"/>')
svg("mata", 16, 10, f'<ellipse cx="8" cy="5" rx="7" ry="4.5" fill="{PUTIH}"/>')
svg("iris", 6, 8, f'<ellipse cx="3" cy="4" rx="2.7" ry="3.7" fill="#79543d"/>')
svg("pupil", 3, 5, '<ellipse cx="1.5" cy="2.5" rx="1.4" ry="2.4" fill="#171820"/>')
svg("alis", 18, 6, f'<path d="M1 5 Q8 -1 17 3" fill="none" stroke="{GELAP}" stroke-width="3" stroke-linecap="round"/>')
svg("hidung", 12, 15, f'<path d="M3 2 Q4 10 1 12 Q5 16 11 11" fill="none" stroke="#a56e58" stroke-width="2" stroke-linecap="round"/>')
svg("mulut-netral", 18, 8, f'<path d="M1 3 Q9 6 17 3" fill="none" stroke="#773f43" stroke-width="2.5" stroke-linecap="round"/>')
svg("mulut-senang", 20, 12, f'<path d="M1 2 Q10 15 19 2" fill="none" stroke="#773f43" stroke-width="2.5"/>')
svg("mulut-sedih", 20, 12, f'<path d="M1 10 Q10 -1 19 10" fill="none" stroke="#773f43" stroke-width="2.5"/>')
svg("mulut-takut", 12, 16, '<ellipse cx="6" cy="8" rx="4" ry="7" fill="#773f43"/>')
svg("mulut-marah", 20, 9, f'<path d="M1 7 L19 2" stroke="#773f43" stroke-width="3" stroke-linecap="round"/>')
svg("bahu", 34, 30, f'<path d="M3 16 Q7 1 20 3 Q31 4 31 17 Q20 29 3 16Z" fill="{BAJU}"/>')
svg("lengan-atas", 56, 24, f'<path d="M2 12 Q2 1 14 2 L44 4 Q55 6 54 13 Q52 22 43 21 L12 22 Q2 22 2 12Z" fill="{KULIT}" stroke="#a87860" stroke-width="1.5"/>')
svg("lengan-bawah", 48, 20, f'<path d="M1 10 Q1 1 10 1 L39 2 Q47 3 47 10 Q47 18 39 19 L9 19 Q1 18 1 10Z" fill="{KULIT}" stroke="#a87860" stroke-width="1.5"/>')
svg("telapak", 30, 34, f'<path d="M4 5 Q15 1 26 6 L28 22 Q27 32 16 33 L5 29 Q1 23 4 5Z" fill="{KULIT}" stroke="#a87860" stroke-width="1.2"/>')
svg("ruas-jari", 6, 13, f'<path d="M1 12 L1 3 Q1 1 3 1 Q5 1 5 3 L5 12Z" fill="{KULIT}" stroke="#a87860" stroke-width="0.8"/>')
svg("jari", 9, 23, f'<path d="M1 21 L1 5 Q1 1 4.5 1 Q8 1 8 5 L8 21Z" fill="{KULIT}" stroke="#a87860" stroke-width="1"/>')
svg("ibu-jari", 12, 22, f'<path d="M2 20 Q-1 13 2 5 Q4 0 8 3 L11 15 Q10 21 2 20Z" fill="{KULIT}" stroke="#a87860" stroke-width="1"/>')
svg("paha", 32, 58, f'<path d="M5 2 Q16 -2 27 3 L30 50 Q20 59 4 52Z" fill="{CELANA}"/>')
svg("betis", 26, 54, f'<path d="M4 2 Q13 -1 22 3 L24 45 Q17 54 3 48Z" fill="{CELANA}"/>')
svg("sepatu", 42, 20, f'<path d="M3 2 Q12 7 24 7 L37 12 Q43 17 38 19 L4 19 Q-1 16 3 2Z" fill="#443a37"/>')

nodes: list[dict] = []
connections: list[dict] = []
assets: dict[str, tuple[int, int]] = {}
def visual(nama: str, asset: str, parent: str | None, x: float, y: float,
           w: int, h: int, pivot=(0, 0), anchors=None, order=0, rot=0):
    assets[asset] = (w, h)
    node = {"id": nama, "parent": parent, "asset": asset, "x": x, "y": y,
            "pivot": {"x": pivot[0], "y": pivot[1]}, "rotation_deg": rot,
            "draw_order": order, "geometry": {"width": w, "height": h,
            "anchors": anchors or {"pangkal": {"x": pivot[0], "y": pivot[1]}}}}
    if parent is None:
        node.pop("parent")
    nodes.append(node)
    return nama

def sambung(parent: str, parent_anchor: str, child: str, child_anchor: str):
    connections.append({"parent_node": parent, "parent_anchor": parent_anchor,
                        "child_node": child, "child_anchor": child_anchor})

def joint(nama: str, parent: str, x: float, y: float, anchor="pusat"):
    nodes.append({"id": nama, "parent": parent, "x": x, "y": y,
                  "pivot": {"x": 0, "y": 0}, "draw_order": 0,
                  "geometry": {"width": 1, "height": 1,
                               "anchors": {anchor: {"x": 0, "y": 0}}}})
    return nama

# Torso, leher, dan kepala; komponen wajah memiliki aset mandiri.
visual("torso", "torso", None, 0, 0, 76, 104, pivot=(38, 52),
       anchors={"center": {"x": 38, "y": 52},
                "bahu-kiri": {"x": 7, "y": 20}, "bahu-kanan": {"x": 69, "y": 20},
                "pinggul-kiri": {"x": 20, "y": 96}, "pinggul-kanan": {"x": 56, "y": 96}}, order=20)
visual("leher", "leher", "torso", 26, -19, 24, 24, pivot=(12, 20), order=25)
visual("kepala", "kepala", "leher", -22, -67, 68, 76, pivot=(34, 65),
       anchors={"pusat-wajah": {"x": 34, "y": 40}}, order=40)
for sisi, x in (("kiri", 19), ("kanan", 43)):
    visual(f"mata-{sisi}", "mata", "kepala", x, 27, 16, 10, order=42)
    visual(f"iris-{sisi}", "iris", f"mata-{sisi}", 5, 1, 6, 8, order=43)
    visual(f"pupil-{sisi}", "pupil", f"iris-{sisi}", 1, 1, 3, 5, order=44)
    visual(f"alis-{sisi}", "alis", "kepala", x-1, 19, 18, 6, order=45)
visual("hidung", "hidung", "kepala", 28, 37, 12, 15, order=46)
visual("mulut", "mulut-netral", "kepala", 25, 54, 18, 8, order=47)

# Lengan tersegmentasi: bahu -> lengan atas -> siku -> lengan bawah -> pergelangan -> telapak.
for side, shoulder_x, sign in (("kiri", 7, -1), ("kanan", 69, 1)):
    # Lengan kiri berada di belakang torso; lengan kanan berada di depan.
    urutan = (12, 14, 28, 30, 31, 36, 35) if side == "kiri" else (22, 24, 34, 44, 45, 51, 50)
    order_bahu, order_atas, order_bawah, order_telapak, order_jari, order_ruas, order_ibu = urutan
    sh = joint(f"bahu-{side}", "torso", shoulder_x, 20)
    sambung("torso", f"bahu-{side}", sh, "pusat")
    shoulder_visual = visual(f"bahu-visual-{side}", "bahu", sh, -17, -15, 34, 30,
                             pivot=(17,15), order=order_bahu)
    sambung(sh, "pusat", shoulder_visual, "pangkal")
    upper = visual(f"lengan-atas-{side}", "lengan-atas", sh, -3, -12, 56, 24,
                   pivot=(3,12), anchors={"pangkal":{"x":3,"y":12},"ujung":{"x":53,"y":12}},
                   order=order_atas, rot=55 if side=="kanan" else 125)
    sambung(sh, "pusat", upper, "pangkal")
    elbow = joint(f"siku-{side}", upper, 53, 12)
    sambung(upper, "ujung", elbow, "pusat")
    lower = visual(f"lengan-bawah-{side}", "lengan-bawah", elbow, -2, -10, 48, 20,
                   pivot=(2,10), anchors={"pangkal":{"x":2,"y":10},"ujung":{"x":46,"y":10}},
                   order=order_bawah)
    wrist = joint(f"pergelangan-{side}", lower, 46, 10)
    sambung(lower, "ujung", wrist, "pusat")
    palm_anchors = {"pangkal": {"x": 4, "y": 17}, "palm": {"x": 16, "y": 24}}
    palm_anchors.update({finger: {"x": fx + 4, "y": fy + 21} for finger, fx, fy in (("telunjuk",7,-19),("tengah",13,-21),("manis",19,-19),("kelingking",24,-15))})
    palm_anchors["ibu-jari"] = {"x": 0, "y": 14}
    palm = visual(f"telapak-{side}", "telapak", wrist, -4, -17, 30, 34,
                  pivot=(4,17), anchors=palm_anchors, order=order_telapak)
    sambung(wrist, "pusat", palm, "pangkal")
    for idx, (finger, fx, fy) in enumerate((("telunjuk",7,-19),("tengah",13,-21),("manis",19,-19),("kelingking",24,-15))):
        f = visual(f"{finger}-{side}", "jari", palm, fx, fy, 9, 23,
                   pivot=(4,21), anchors={"pangkal":{"x":4,"y":21},"ujung":{"x":4,"y":2}},
                   order=order_jari+idx)
        sambung(palm, finger, f, "pangkal")
        distal = visual(f"{finger}-ruas-distal-{side}", "ruas-jari", f, 1, -10, 6, 13,
                        pivot=(3,12), order=order_ruas+idx)
        sambung(f, "ujung", distal, "pangkal")
    ibu = visual(f"ibu-jari-{side}", "ibu-jari", palm, -7, -4, 12, 22,
                 pivot=(7,18), order=order_ibu, rot=-25 if side=="kanan" else 25)
    sambung(palm, "ibu-jari", ibu, "pangkal")

# Kaki tersegmentasi: pinggul -> paha -> lutut -> betis -> pergelangan kaki -> telapak kaki.
for side, hip_x in (("kiri",20),("kanan",56)):
    hip = joint(f"pinggul-{side}", "torso", hip_x, 96)
    sambung("torso", f"pinggul-{side}", hip, "pusat")
    urutan_kaki = 5 if side == "kiri" else 21
    thigh = visual(f"paha-{side}", "paha", hip, -16, -3, 32, 58,
                   pivot=(16,3), anchors={"pangkal":{"x":16,"y":3},"ujung":{"x":16,"y":54}}, order=urutan_kaki)
    sambung(hip, "pusat", thigh, "pangkal")
    knee = joint(f"lutut-{side}", thigh, 16, 54)
    sambung(thigh, "ujung", knee, "pusat")
    calf = visual(f"betis-{side}", "betis", knee, -13, -2, 26, 54,
                  pivot=(13,2), anchors={"pangkal":{"x":13,"y":2},"ujung":{"x":13,"y":51}}, order=urutan_kaki+1)
    ankle = joint(f"pergelangan-kaki-{side}", calf, 13, 51)
    sambung(calf, "ujung", ankle, "pusat")
    sepatu = visual(f"sepatu-{side}", "sepatu", ankle, -4, -5, 42, 20,
                     pivot=(4,5),
                     anchors={"pangkal": {"x": 4, "y": 5}, "sole": {"x": 22, "y": 18}},
                     order=urutan_kaki+2)
    sambung(ankle, "pusat", sepatu, "pangkal")

# Pose hanya mengubah sendi; geometri dan kontrak proyek tetap sama.
poses = {
 "berdiri-netral": {},
 "berjalan": {"bahu-kanan":{"rotation_deg":-35},"bahu-kiri":{"rotation_deg":35},
              "pinggul-kanan":{"rotation_deg":-22},"pinggul-kiri":{"rotation_deg":22}},
 "duduk": {"pinggul-kiri":{"rotation_deg":-75},"pinggul-kanan":{"rotation_deg":-75},
           "lutut-kiri":{"rotation_deg":95},"lutut-kanan":{"rotation_deg":95}},
 "melambaikan-tangan": {"bahu-kanan":{"rotation_deg":-115},"siku-kanan":{"rotation_deg":-35},
              "telunjuk-kanan":{"rotation_deg":-8},"tengah-kanan":{"rotation_deg":-4},
              "manis-kanan":{"rotation_deg":5},"kelingking-kanan":{"rotation_deg":12}},
 "menunjuk": {"bahu-kanan":{"rotation_deg":-95},"siku-kanan":{"rotation_deg":-15},
              "telunjuk-kanan":{"rotation_deg":-12},
              "tengah-kanan":{"rotation_deg":160},"manis-kanan":{"rotation_deg":160},
              "kelingking-kanan":{"rotation_deg":160},
              "tengah-ruas-distal-kanan":{"rotation_deg":110},
              "manis-ruas-distal-kanan":{"rotation_deg":110},
              "kelingking-ruas-distal-kanan":{"rotation_deg":110},
              "ibu-jari-kanan":{"rotation_deg":-32}},
 "mengepal": {"telunjuk-kanan":{"rotation_deg":165},"tengah-kanan":{"rotation_deg":165},
              "manis-kanan":{"rotation_deg":165},"kelingking-kanan":{"rotation_deg":165},
              "telunjuk-ruas-distal-kanan":{"rotation_deg":100},
              "tengah-ruas-distal-kanan":{"rotation_deg":100},
              "manis-ruas-distal-kanan":{"rotation_deg":100},
              "kelingking-ruas-distal-kanan":{"rotation_deg":100},
              "ibu-jari-kanan":{"rotation_deg":115}},
 "tangan-dekat-wajah": {"bahu-kanan":{"rotation_deg":-130},"siku-kanan":{"rotation_deg":-90}},
 "tangan-menyilang": {"bahu-kanan":{"rotation_deg":125},"bahu-kiri":{"rotation_deg":-125},
                      "siku-kanan":{"rotation_deg":-180},"siku-kiri":{"rotation_deg":180}},
 "torso-mencondong": {"torso":{"rotation_deg":-18},"bahu-kanan":{"rotation_deg":-35},
                      "bahu-kiri":{"rotation_deg":20}},
 "condong-menyilang": {"torso":{"rotation_deg":-12},
                       "bahu-kanan":{"rotation_deg":125},"bahu-kiri":{"rotation_deg":-125},
                       "siku-kanan":{"rotation_deg":-10},"siku-kiri":{"rotation_deg":10}},
 "ekstrem-sendi": {"bahu-kanan":{"rotation_deg":-150},"siku-kanan":{"rotation_deg":145},
                   "pinggul-kiri":{"rotation_deg":-100},"lutut-kiri":{"rotation_deg":125}},
}
# Ekspresi modular tersedia sebagai aset wajah terpisah untuk validasi visual berikutnya.
assets["ruas-jari"] = (6, 13)
for name in ("mulut-senang", "mulut-sedih", "mulut-takut", "mulut-marah"):
    assets[name] = (20, 12) if name != "mulut-takut" else (12, 16)

rig = {"character_format_version":"1.0.0","id":"pemeran-anatomis","root_node":"torso",
       "nodes":nodes,"poses":poses,"connections":connections}
(ASSETS / "pemeran.json").write_text(json.dumps(rig, ensure_ascii=False, indent=2), encoding="utf-8")
project = {"project":{"width":480,"height":480,"fps":24,"background":"#f2f4f7"},
           "assets":[{"id":key,"type":"vector","source":f"character-fixture/{key}.svg"} for key in assets] +
                    [{"id":"pemeran","type":"rig","source":"character-fixture/pemeran.json"}]}
# Satu instance dipakai ulang di sepuluh pose; output PNG berada pada resolusi target 480x480.
scene = {"id":"lembar-uji-karakter","duration_frames":1,
         "instances":[{"id":"pemeran-1","asset":"pemeran","layer":0,
                       "transform":{"x":202,"y":210,"scale_x":1.0,"scale_y":1.0}}]}
for nama, pose in poses.items():
    frame = render_scene(project, scene, ROOT, character_poses={"pemeran-1":nama})
    frame.save(ROOT / f"pose-{nama}.png")

    print(f"Bukti render tersimpan: benchmark-output/pose-{nama}.png")

# Lima ekspresi dibuktikan dengan mengganti aset mulut modular pada rig.
for ekspresi, asset_mulut in (("netral", "mulut-netral"), ("senang", "mulut-senang"),
                             ("sedih", "mulut-sedih"), ("takut", "mulut-takut"),
                             ("marah", "mulut-marah")):
    rig_ekspresi = json.loads(json.dumps(rig))
    next(n for n in rig_ekspresi["nodes"] if n["id"] == "mulut")["asset"] = asset_mulut
    nama_rig = f"pemeran-{ekspresi}.json"
    (ASSETS / nama_rig).write_text(json.dumps(rig_ekspresi, ensure_ascii=False, indent=2), encoding="utf-8")
    project_ekspresi = json.loads(json.dumps(project))
    project_ekspresi["assets"].append({"id": f"pemeran-{ekspresi}", "type": "rig",
                                       "source": f"character-fixture/{nama_rig}"})
    scene_ekspresi = json.loads(json.dumps(scene))
    scene_ekspresi["instances"][0]["asset"] = f"pemeran-{ekspresi}"
    frame = render_scene(project_ekspresi, scene_ekspresi, ROOT)
    frame.save(ROOT / f"ekspresi-{ekspresi}.png")
