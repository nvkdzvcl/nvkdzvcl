"""Write a portable local preview. The player exists only in this HTML file."""
from base64 import b64encode
from pathlib import Path
import re
import sys
from pirate_banner import SHOTS, DUR
from profile_pirate import ROOT

PAGE = """<!doctype html>
<html lang="vi"><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Catouis · The Grand Voyage</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--gold:#fbd079;--fg:#e7edf5}
body{background:#0d1117;color:var(--fg);font:14px system-ui,sans-serif;margin:0}
main,header{width:min(100% - 24px,948px);margin:0 auto}
header{display:flex;align-items:center;gap:10px;padding:20px 0 13px 4px;font:13px Consolas,monospace}
header b{font-weight:600}header span{color:#a5adb9} header small{margin-left:auto;font:600 11px system-ui;color:var(--gold);letter-spacing:1.3px}
main{border:1px solid #30363d;border-radius:8px;padding:clamp(10px,2.3vw,28px);margin-bottom:40px}
p{margin:0 0 13px;font-size:0;line-height:0}
p:last-child{margin-bottom:0}
p:has(a:nth-child(2)){display:flex;justify-content:space-between;gap:1.2%}
p:has(a:nth-child(2)) a{flex:1}
p:has(a:nth-child(2)) img{width:100%}
svg,img{height:auto;width:100%;vertical-align:top}
a img{transition:filter .2s}a:hover img{filter:brightness(1.12)}
section{margin:4px 0 18px;background:#111c28;border-radius:9px;padding:10px 13px}
div{display:flex;align-items:center;gap:9px}
button{font:600 13px system-ui,sans-serif;color:#c8d8e6;border:1px solid transparent;background:transparent;
border-radius:5px;cursor:pointer;padding:5px 8px;white-space:nowrap}
button:hover,button:focus-visible{color:white;background:#283b50}
#play{display:flex;align-items:center;justify-content:center;background:var(--gold);color:#1b212b;height:29px;width:32px;font:bold 15px Arial}
#time{font:13px Consolas,monospace;white-space:nowrap}
#seek{flex:1;min-width:50px;height:4px;accent-color:var(--gold);cursor:pointer}
nav{display:flex;justify-content:space-between;gap:3px;flex-wrap:wrap;padding-top:8px}
nav [aria-pressed=true]{color:var(--gold);border-color:#967235;background:#292723}
@media(max-width:650px){main,header{width:100%}main{border:none;padding:6px}header{padding:10px}header small{font-size:9px}
nav{justify-content:flex-start}nav button{font-size:11px;padding:4px 6px}section{padding:8px}p{margin-bottom:8px}}
</style>
<header><b>nvkdzvcl</b><span>/</span> README.md <small>XEM THỬ · ONE PIECE</small></header>
<main>__BODY__</main>
<script>
const film=document.querySelector("main svg"),seek=document.getElementById("seek"),play=document.getElementById("play"),
 time=document.getElementById("time"),shots=[...document.querySelectorAll("nav button")],duration=Number(seek.max);
function update(){
 const t=film.getCurrentTime()%duration, paused=film.animationsPaused();
 seek.value=t;
 time.textContent="0:"+String(Math.floor(t)).padStart(2,"0")+" / 0:"+duration;
 play.textContent=paused?"▶":"Ⅱ";
 play.setAttribute("aria-label",paused?"Phát":"Tạm dừng");
 const current=shots.filter(b=>Number(b.dataset.t)<=t).at(-1)||shots[0];
 for(const b of shots)b.setAttribute("aria-pressed",b===current);
}
function jump(t){film.setCurrentTime(t);update()}
play.onclick=()=>{if(film.animationsPaused())film.unpauseAnimations();else film.pauseAnimations();update()};
document.getElementById('again').onclick=()=>{film.unpauseAnimations();jump(0)};
seek.oninput=()=>jump(Number(seek.value));
for(const b of shots)b.onclick=()=>jump(Number(b.dataset.t)+.58);
addEventListener('keydown',e=>{if(e.code==='Space'&&e.target===document.body){e.preventDefault();play.click()}});
setInterval(update,90);
if(matchMedia('(prefers-reduced-motion: reduce)').matches)film.pauseAnimations();
update();
</script></html>"""


def preview(target):
    body = (ROOT/"themes/pirate/README.md").read_text(encoding="utf-8")
    banner = (ROOT/"assets/pirate/banner.svg").read_text(encoding="utf-8")
    buttons = "".join(f'<button data-t="{t}">{name}</button>' for t,name in SHOTS)
    player = ('<section aria-label="Điều khiển bản xem thử"><div><button id="play" aria-label="Tạm dừng">Ⅱ</button>'
              f'<input id="seek" aria-label="Tua" type="range" min="0" max="{DUR}" value="0" step=".01">'
              '<span id="time"></span><button id="again">↶ Từ đầu</button></div>'
              f'<nav aria-label="Chọn cảnh">{buttons}</nav></section>')
    body = body.replace(body[:body.index("</p>")+4],banner + player,1)

    def embed(match):
        raw = (ROOT / match[1]).read_bytes()
        return 'src="data:image/svg+xml;base64,'+b64encode(raw).decode("ascii")+'"'
    body = re.sub('src="(assets/pirate/[-a-z0-9]+[.]svg)"',embed,body)
    target.write_text(PAGE.replace("__BODY__",body),encoding="utf-8")


if __name__ == "__main__":
    preview(Path(sys.argv[1] if len(sys.argv)>1 else "Grand-Voyage.html"))
