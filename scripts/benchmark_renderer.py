"""Benchmark Pillow/CairoSVG versus Skia on a shared vector-raster workload."""
from __future__ import annotations
import argparse, hashlib, json, os, resource, subprocess, sys, tempfile, time, tracemalloc
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, ITERATIONS, WARMUP = 1280, 720, 30, 3

def fixture(folder):
    (folder / "shape.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="260">'
        '<path d="M30 220 C20 80 120 10 180 40 C280 -10 350 100 330 220 Z" '
        'fill="#ffb000" stroke="#5d1717" stroke-width="12"/></svg>', encoding="utf-8")
    Image.new("RGBA", (500, 360), (25, 115, 190, 210)).save(folder / "texture.png")

def pillow(folder):
    from video2d.rendering import render_scene
    project = {"project":{"width":WIDTH,"height":HEIGHT,"fps":30,"background":"#202938"},
      "assets":[{"id":"v","type":"vector","source":"shape.svg"},{"id":"r","type":"raster","source":"texture.png"}]}
    scene = {"id":"benchmark_scene","duration_frames":1,"instances":[
      {"id":"shape","asset":"v","layer":1,"transform":{"x":470,"y":340,"scale_x":1.2,"scale_y":1.2}},
      {"id":"texture","asset":"r","layer":2,"transform":{"x":850,"y":400,"scale_x":1.1,"scale_y":1.1,"rotation_deg":-8,"opacity":0.72}}]}
    return render_scene(project, scene, folder)

def skia_render(folder):
    import skia
    surface = skia.Surface(WIDTH, HEIGHT)
    canvas = surface.getCanvas()
    canvas.clear(skia.Color(32, 41, 56))
    path = skia.Path()
    path.moveTo(30,220); path.cubicTo(20,80,120,10,180,40)
    path.cubicTo(280,-10,350,100,330,220); path.close()
    canvas.save(); canvas.translate(254,184); canvas.scale(1.2,1.2)
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.Color(255,176,0)))
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.Color(93,23,23), Style=skia.Paint.kStroke_Style, StrokeWidth=12))
    canvas.restore()
    image = skia.Image.open(str(folder / "texture.png"))
    canvas.save(); canvas.translate(850,400); canvas.rotate(-8); canvas.scale(1.1,1.1)
    canvas.drawImage(image,-250,-180,skia.SamplingOptions(),skia.Paint(Alphaf=0.72,AntiAlias=True))
    canvas.restore()
    return surface.makeImageSnapshot()

def run(backend, folder):
    fixture(folder)
    render = pillow if backend == "pillow" else skia_render
    for _ in range(WARMUP): output = render(folder)
    tracemalloc.start(); start = time.perf_counter()
    for _ in range(ITERATIONS): output = render(folder)
    elapsed = time.perf_counter()-start
    _, peak_python = tracemalloc.get_traced_memory(); tracemalloc.stop()
    if backend == "pillow":
        pixels = output.tobytes()
    else:
        pixels = output.toarray(colorType=__import__("skia").kRGBA_8888_ColorType).tobytes()
    outdir = ROOT/"benchmark-output"; outdir.mkdir(exist_ok=True)
    preview = outdir/f"{backend}.png"
    output.save(preview) if backend == "pillow" else output.save(str(preview),__import__("skia").kPNG)
    return {"backend":backend,"iterations":ITERATIONS,"warmup":WARMUP,"canvas":[WIDTH,HEIGHT],
      "total_seconds":round(elapsed,4),"average_ms":round(elapsed*1000/ITERATIONS,3),
      "peak_rss_mb":round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
      "peak_python_alloc_mb":round(peak_python/1048576,2),
      "pixel_sha256":hashlib.sha256(pixels).hexdigest(),"preview":str(preview.relative_to(ROOT))}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--backend",choices=["pillow","skia"])
    args=parser.parse_args()
    if args.backend:
        with tempfile.TemporaryDirectory() as temp: print(json.dumps(run(args.backend,Path(temp))))
        return
    results=[]
    for backend in ("pillow","skia"):
        proc=subprocess.run([sys.executable,__file__,"--backend",backend],cwd=ROOT,text=True,
          capture_output=True,env={**os.environ,"PYTHONPATH":str(ROOT/"src")})
        if proc.returncode:
            print(f"Backend {backend} gagal:\\n{proc.stdout}\\n{proc.stderr}", file=sys.stderr)
            raise SystemExit(proc.returncode)
        results.append(json.loads(proc.stdout.strip().splitlines()[-1]))
    report={"runner":os.environ.get("RUNNER_NAME","GitHub Actions ubuntu-latest"),"results":results}
    out=ROOT/"benchmark-output"/"report.json"; out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
