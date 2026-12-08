"""Channel art for "Wait, What If?": profile picture (800x800) and banner (2560x1440).
Generic on purpose (the channel covers every kind of topic): a question-mark mascot and a doodle wall of topics.
Usage: python3 what-if/brand/make_brand.py   -> what-if/brand/profile.png, banner.png"""
import asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Pop;src:url('file:///usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf');}
@font-face{font-family:Anton;src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf');}
html,body{margin:0;overflow:hidden} text{font-family:Pop,sans-serif;font-weight:700} .a{font-family:Anton,sans-serif;font-weight:400}
</style></head><body><svg id="s" xmlns="http://www.w3.org/2000/svg"></svg><script>
const INK='#1d1a2e',YEL='#ffd23f',RED='#ff4d4d',BLUE='#4aa3ff',GRN='#7cc96b',PINK='#ff8fa3',W='#f4f6fb';
const o=(w=8)=>`stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
const at=(x,y,s,r,g)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})">${g}</g>`;
// small topic doodles, each drawn around (0,0) about 200 px wide
const D={
 earth:`<circle r="95" fill="${BLUE}" ${o()}/><path d="M-60 -40 q30 -40 70 -10 q20 30 -20 40 q-40 10 -50 -30z M20 30 q40 -10 50 20 q-10 40 -50 30z" fill="${GRN}" ${o(6)}/>`,
 moon:`<path d="M30 -90 a95 95 0 1 0 0 180 a75 75 0 1 1 0 -180z" fill="#fff4c2" ${o()}/><circle cx="-30" cy="-10" r="12" fill="#e8d98f"/><circle cx="-10" cy="40" r="8" fill="#e8d98f"/>`,
 banana:`<path d="M-90 -40 q20 120 180 70 q10 -10 0 -20 q-140 30 -160 -60z" fill="${YEL}" ${o()}/><path d="M-92 -42 l-10 -15" ${o(10)}/>`,
 ant:`<ellipse cx="-55" cy="0" rx="28" ry="24" fill="#3a2a2a" ${o(6)}/><ellipse cx="0" cy="0" rx="22" ry="20" fill="#3a2a2a" ${o(6)}/><ellipse cx="60" cy="5" rx="42" ry="34" fill="#3a2a2a" ${o(6)}/><path d="M-70 -20 l-20 -40 M-50 -22 l0 -45 M-10 15 l-25 50 M5 18 l5 55 M45 30 l20 45" ${o(6)} fill="none"/><circle cx="-62" cy="-4" r="7" fill="#fff"/>`,
 rocket:`<path d="M0 -110 C45 -70 50 10 32 60 L-32 60 C-50 10 -45 -70 0 -110Z" fill="${W}" ${o()}/><circle cy="-30" r="20" fill="${BLUE}" ${o(6)}/><path d="M-32 25 l-34 55 l34 -12Z M32 25 l34 55 l-34 -12Z" fill="${RED}" ${o(6)}/><path d="M-20 64 q20 70 40 0z" fill="#ff7b2c" ${o(6)}/>`,
 cat:`<path d="M-80 -30 l10 -75 l45 45 h50 l45 -45 l10 75 q10 100 -80 100 q-90 0 -80 -100z" fill="#ffb347" ${o()}/><ellipse cx="-35" cy="-5" rx="9" ry="14" fill="${INK}"/><ellipse cx="35" cy="-5" rx="9" ry="14" fill="${INK}"/><path d="M-10 25 l10 8 l10 -8 M0 33 q-15 18 -28 5 M0 33 q15 18 28 5" ${o(5)} fill="none"/><path d="M-60 25 h-45 M-60 35 l-40 12 M60 25 h45 M60 35 l40 12" ${o(4)}/>`,
 pepper:`<path d="M-20 -70 q-60 60 -40 140 q10 20 30 -5 q50 -70 50 -130z" fill="${RED}" ${o()}/><path d="M-18 -72 q10 -30 40 -30 M0 -78 q-5 -15 -20 -20" ${o(8)} fill="none" stroke="#2f7d32"/>`,
 brain:`<path d="M-80 10 q-20 -70 40 -80 q30 -30 70 0 q60 0 50 60 q30 40 -20 70 q-30 40 -80 15 q-60 15 -60 -65z" fill="${PINK}" ${o()}/><path d="M-30 -40 q20 20 0 40 q-20 20 10 40 M30 -40 q-15 25 10 45" ${o(6)} fill="none"/>`,
 bolt:`<path d="M20 -110 L-60 20 H0 L-30 110 L70 -30 H10Z" fill="${YEL}" ${o()}/>`,
 qmark:`<text x="0" y="60" font-size="190" text-anchor="middle" class="a" fill="${RED}" ${o(10)} paint-order="stroke">?</text>`,
 star:`<path d="M0 -60 L16 -18 L60 -18 L24 8 L38 52 L0 26 L-38 52 L-24 8 L-60 -18 L-16 -18Z" fill="${YEL}" ${o(6)}/>`,
};
function mascot(x,y,s){ // a big question mark with surprised eyes and little arms
 return at(x,y,s,-6,`<text x="0" y="250" font-size="660" text-anchor="middle" class="a" fill="${YEL}" ${o(26)} paint-order="stroke">?</text>`
  +`<circle cx="-62" cy="-150" r="44" fill="#fff" ${o(9)}/><circle cx="62" cy="-150" r="44" fill="#fff" ${o(9)}/><circle cx="-55" cy="-142" r="18" fill="${INK}"/><circle cx="69" cy="-142" r="18" fill="${INK}"/>`
  +`<ellipse cx="4" cy="-82" rx="20" ry="25" fill="${INK}"/><circle cx="-100" cy="-100" r="15" fill="${PINK}" opacity=".7"/><circle cx="108" cy="-100" r="15" fill="${PINK}" opacity=".7"/>`);}
window.profile=()=>{let s=`<rect width="800" height="800" fill="#6c5ce7"/>`;
 for(let k=0;k<12;k++){const a=k*Math.PI/6;s+=`<path d="M400 400 L${400+700*Math.cos(a)} ${400+700*Math.sin(a)} L${400+700*Math.cos(a+.26)} ${400+700*Math.sin(a+.26)}Z" fill="#7d6ff0"/>`;}
 s+=mascot(400,365,.95); return [800,800,s];};
window.banner=()=>{let s=`<rect width="2560" height="1440" fill="#6c5ce7"/>`;
 for(let i=0;i<40;i++){s+=`<circle cx="${(i*613)%2560}" cy="${(i*397)%1440}" r="${6+(i%4)*3}" fill="#8577f2"/>`;}
 const P=[['earth',380,560,.9,0],['moon',2260,430,.8,-10],['banana',620,930,.8,-15],['ant',2000,960,.75,8],['rocket',2280,780,.75,20],
  ['cat',300,880,.75,-8],['pepper',2130,640,.6,15],['brain',900,410,.6,6],['bolt',2380,1060,.55,0],['qmark',170,1120,.6,-12],
  ['star',1000,1050,.6,0],['star',1640,1080,.5,0],['qmark',2400,330,.5,14],['star',560,330,.45,0]];
 for(const [k,x,y,sc,r] of P) s+=at(x,y,sc,r,D[k]);
 s+=mascot(690,690,.34);
 s+=`<text x="1450" y="720" font-size="150" text-anchor="middle" class="a" fill="#fff" ${o(20)} paint-order="stroke">WAIT, <tspan fill="${YEL}">WHAT IF?</tspan></text>`;
 s+=`<text x="1450" y="815" font-size="54" text-anchor="middle" fill="#fff" ${o(10)} paint-order="stroke">Silly questions. Real science.</text>`;
 return [2560,1440,s];};
</script></body></html>"""


async def main():
    from playwright.async_api import async_playwright
    page_file = HERE / "_brand.html"; page_file.write_text(HTML)
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
        for c in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
            if Path(c).exists(): kw["executable_path"] = c; break
        b = await p.chromium.launch(**kw)
        for name in ("profile", "banner"):
            pg = await b.new_page(viewport={"width": 800, "height": 800})
            await pg.goto(page_file.as_uri()); await pg.evaluate("document.fonts.ready")
            w, h = await pg.evaluate(f"""(() => {{ const [w,h,s]={name}(); const e=document.getElementById('s');
                e.setAttribute('width',w); e.setAttribute('height',h); e.setAttribute('viewBox',`0 0 ${{w}} ${{h}}`); e.innerHTML=s; return [w,h]; }})()""")
            await pg.set_viewport_size({"width": w, "height": h}); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(HERE / f"{name}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
        await b.close()
    page_file.unlink()

asyncio.run(main())
