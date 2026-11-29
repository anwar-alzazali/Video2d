"""Bangun fixture tokoh laki-laki untuk uji integrasi Character dan Skia."""
import json
import sys
from pathlib import Path

def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'

def build(root):
    root = Path(root)
    d = root / "tokoh"
    d.mkdir(parents=True, exist_ok=True)
    skin, skin_d, skin_o = "#E9B98F", "#D29C70", "#9B6A45"
    hair, hair_l = "#2A1F18", "#4A372A"
    shirt, shirt_d, shirt_l, shirt_o = "#2E7D6E", "#236457", "#3C9786", "#174A40"
    pants, pants_d, pants_o = "#3A4256", "#2D3446", "#1C2130"
    face = "M54 8 C84 8 98 30 98 56 C98 80 82 102 54 102 C26 102 10 80 10 56 C10 30 24 8 54 8 Z"
    hair_path = "M8 52 C3 22 24 -1 54 0 C84 -1 105 22 100 52 C96 38 90 30 78 26 C70 35 50 35 42 28 C28 30 16 38 8 52 Z"
    def eye(cx):
        return (f'<ellipse cx="{cx}" cy="57" rx="8.5" ry="6.3" fill="#fff" stroke="#6b4a36" stroke-width="1.2"/>'
                f'<circle cx="{cx+.6}" cy="57.2" r="4.4" fill="#4A2F1E"/><circle cx="{cx+.6}" cy="57.2" r="2.2" fill="#140D07"/>'
                f'<circle cx="{cx+2.2}" cy="55.4" r="1.4" fill="#fff"/>'
                f'<path d="M{cx-9.5} 56 Q{cx} 47.5 {cx+9.5} 56" fill="none" stroke="#2a1b12" stroke-width="2.6" stroke-linecap="round"/>')
    head = (f'<rect x="40" y="90" width="28" height="38" rx="6" fill="{skin_d}" stroke="{skin_o}" stroke-width="3"/>'
      f'<ellipse cx="12" cy="62" rx="7.5" ry="11.5" fill="{skin}" stroke="{skin_o}" stroke-width="3"/>'
      f'<ellipse cx="96" cy="62" rx="7.5" ry="11.5" fill="{skin}" stroke="{skin_o}" stroke-width="3"/>'
      f'<path d="{face}" fill="{skin}" stroke="{skin_o}" stroke-width="3"/>'
      f'<path d="M74 10 Q96 42 91 75 Q84 98 54 102 Q80 90 82 56 Q82 28 74 10Z" fill="{skin_d}" opacity=".35"/>'
      f'<ellipse cx="29" cy="76" rx="7" ry="4.5" fill="#E58C7A" opacity=".28"/><ellipse cx="79" cy="76" rx="7" ry="4.5" fill="#E58C7A" opacity=".28"/>'
      f'<path d="{hair_path}" fill="{hair}" stroke="#171009" stroke-width="3" stroke-linejoin="round"/>'
      f'<path d="M30 11 C42 5 60 5 72 10" stroke="{hair_l}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
      f'<path d="M27 46 Q37 40 48 45 M60 45 Q71 40 81 46" stroke="{hair}" stroke-width="4.2" fill="none" stroke-linecap="round"/>'
      + eye(38) + eye(70) +
      f'<path d="M52 62 Q49 73 54 75 Q58 76 60 73" fill="none" stroke="{skin_o}" stroke-width="2.6" stroke-linecap="round"/>'
      f'<path d="M41 85 Q54 96 67 85 Q54 90 41 85Z" fill="#B5584B" stroke="#7a352c" stroke-width="2.6"/>')
    body_path = "M36 8 C48 14 76 14 88 8 C108 10 120 22 119 44 L117 148 C117 160 110 170 98 172 L26 172 C14 170 7 160 7 148 L5 44 C4 22 16 10 36 8 Z"
    body = (f'<path d="M46 9 L62 38 L78 9Z" fill="{skin_d}"/>'
      f'<path d="{body_path}" fill="{shirt}" stroke="{shirt_o}" stroke-width="3"/>'
      f'<path d="M46 9 L62 40 L47 44 L28 17Z M88 9 L62 40 L77 44 L96 17Z" fill="{shirt_l}" stroke="{shirt_o}" stroke-width="2.6"/>'
      f'<path d="M94 12 L119 44 L117 148 Q117 170 98 172 L70 172 Q104 120 94 12Z" fill="{shirt_d}" opacity=".38"/>'
      f'<path d="M62 40 V172" stroke="{shirt_o}" stroke-width="2.4"/>'
      + ''.join(f'<circle cx="62" cy="{y}" r="3" fill="#E8F2EF" stroke="{shirt_o}" stroke-width="1.6"/>' for y in (64,94,124,154)))
    upper_path = "M4 20 C4 4 36 4 36 20 L36 88 C36 104 4 104 4 88Z"
    upper = f'<path d="{upper_path}" fill="{shirt}" stroke="{shirt_o}" stroke-width="3"/><path d="M27 10 L36 20 L36 88 Q36 104 20 104 L20 10Z" fill="{shirt_d}" opacity=".4"/>'
    fore_path = "M4 18 C4 4 32 4 32 18 L31 82 C31 94 5 94 5 82Z"
    fore = f'<path d="{fore_path}" fill="{shirt}" stroke="{shirt_o}" stroke-width="3"/><path d="M24 8 L32 18 L31 82 Q31 94 18 94 L18 8Z" fill="{shirt_d}" opacity=".4"/><rect x="4" y="68" width="28" height="22" rx="5" fill="{shirt_d}" stroke="{shirt_o}" stroke-width="2.6"/>'
    def hand(mirror=False):
        g = (f'<path d="M10 8 C10 3 26 3 26 8 L27 34 C27 46 22 51 18 51 C14 51 9 46 9 34Z" fill="{skin}" stroke="{skin_o}" stroke-width="2.6"/>'
             f'<path d="M26 20 C34 19 37 29 32 37 C30 41 27 39 27 34Z" fill="{skin}" stroke="{skin_o}" stroke-width="2.6"/>'
             f'<path d="M13.5 38V47 M18 40V49 M22.5 38V47" stroke="{skin_d}" stroke-width="2" stroke-linecap="round"/>')
        return f'<g transform="translate(36 0) scale(-1 1)">{g}</g>' if mirror else g
    thigh_path = "M4 16 C4 4 44 4 44 16 L40 96 C40 108 8 108 8 96Z"
    thigh = f'<path d="{thigh_path}" fill="{pants}" stroke="{pants_o}" stroke-width="3"/><path d="M32 8 L44 16 L40 96 Q40 108 24 108 L24 8Z" fill="{pants_d}" opacity=".45"/>'
    calf_path = "M10 6 C10 0 50 0 50 6 L46 92 L14 92Z"
    shoe_path = "M12 90 L48 90 C52 99 57 108 57 116 C57 122 53 125 46 125 L14 125 C7 125 3 122 3 116 C3 108 8 99 12 90Z"
    calf = (f'<path d="{calf_path}" fill="{pants}" stroke="{pants_o}" stroke-width="3"/>'
      f'<path d="M38 3 L50 6 L46 92 L30 92Z" fill="{pants_d}" opacity=".45"/>'
      f'<path d="{shoe_path}" fill="#5A3B28" stroke="#2a1b12" stroke-width="3"/>'
      f'<path d="M5 118H55 L56 122 Q56 126 46 126H14Q4 126 4 122Z" fill="#2A1B12"/>'
      f'<path d="M20 98H40 M19 104H41 M18 110H42" stroke="#D7C7B4" stroke-width="2" stroke-linecap="round"/>')
    parts = {
      "kepala.svg": (108,128,head), "badan.svg": (124,176,body),
      "lengan-atas.svg": (40,108,upper), "lengan-bawah.svg": (36,100,fore),
      "tangan-kiri.svg": (36,54,hand()), "tangan-kanan.svg": (36,54,hand(True)),
      "paha.svg": (48,112,thigh), "betis.svg": (60,128,calf),
    }
    for name,(w,h,content) in parts.items():
        (d/name).write_text(svg(w,h,content),encoding="utf-8")
    (root/"latar.svg").write_text(svg(540,960,
      '<defs><linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CFE6EF"/><stop offset="1" stop-color="#F6EFE2"/></linearGradient></defs>'
      '<rect width="540" height="960" fill="url(#l)"/><rect y="800" width="540" height="160" fill="#D8C7A8"/><rect y="800" width="540" height="6" fill="#B8A57F"/>'
      '<ellipse cx="270" cy="806" rx="120" ry="12" fill="#000" opacity=".12"/>'),encoding="utf-8")
    def node(i,a,p,x,y,pv,w,h,o):
        n={"id":i,"asset":a,"x":x,"y":y,"pivot":{"x":pv[0],"y":pv[1]},"render_order":o,"geometry":{"width":w,"height":h}}
        if p: n["parent"]=p
        return n
    nodes=[
      node("badan","badan",None,62,14,(62,14),124,176,0),
      node("kepala","kepala","badan",62,14,(54,120),108,128,-1),
      node("paha-kiri","paha","badan",36,160,(24,20),48,112,-3),
      node("betis-kiri","betis","paha-kiri",24,98,(30,18),60,128,-2),
      node("paha-kanan","paha","badan",88,160,(24,20),48,112,-3),
      node("betis-kanan","betis","paha-kanan",24,98,(30,18),60,128,-2),
      node("lengan-atas-kiri","lengan-atas","badan",16,28,(20,20),40,108,3),
      node("lengan-bawah-kiri","lengan-bawah","lengan-atas-kiri",20,86,(18,16),36,100,4),
      node("tangan-kiri","tangan-kiri","lengan-bawah-kiri",18,88,(18,10),36,54,2),
      node("lengan-atas-kanan","lengan-atas","badan",108,28,(20,20),40,108,3),
      node("lengan-bawah-kanan","lengan-bawah","lengan-atas-kanan",20,86,(18,16),36,100,4),
      node("tangan-kanan","tangan-kanan","lengan-bawah-kanan",18,88,(18,10),36,54,2),
    ]
    nodes[0]["geometry"]["anchors"]={"leher":{"x":62,"y":14},"panggul":{"x":62,"y":160}}
    # Titik telapak berasal dari geometri sepatu, bukan posisi layar.
    nodes[3]["geometry"]["anchors"]={"telapak":{"x":30,"y":126}}
    nodes[5]["geometry"]["anchors"]={"telapak":{"x":30,"y":126}}
    data={"character_format_version":"1.0.0","id":"tokoh-laki","root_node":"badan","nodes":nodes,"poses":{"netral":{}}}
    (d/"character.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    build(sys.argv[1] if len(sys.argv)>1 else "tests/fixtures/tokoh_laki")
