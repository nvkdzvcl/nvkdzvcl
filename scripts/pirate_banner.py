"""30 second, script-free SVG opening. The cover is also the first and last shot."""
from random import Random

from pirate_kit import (GOLD, MONO, NAVY, PAPER, SERIF, WHITE, art, birds, circle, clip,
                        compass, grad, group, insignia, loop, move, path, rect, star, svg, text)

H = 500
DUR = 30
SHOTS = [(0, 'Ra khơi'), (5, 'Cờ Mũ Rơm'), (7, 'Kaido'), (11, 'Zoro'), (14, 'Sanji'),
         (17, 'Shanks'), (20, 'Trăng tròn'), (23, 'Gear 5'), (26, 'Catouis')]


def key(points, kind="opacity"):
    frames = list(points)
    if frames[0][0] > 0:
        frames.insert(0,(0,frames[0][1]))
    if frames[-1][0] < DUR:
        frames.append((DUR,frames[-1][1]))
    times = ";".join(f"{t/DUR:.6f}" for t, _ in frames)
    values = ";".join(str(v) for _, v in frames)
    tag = f'animateTransform attributeName="transform" type="{kind}"' if kind in ("translate","rotate","scale") else f'animate attributeName="{kind}"'
    return f'<{tag} values="{values}" keyTimes="{times}" dur="{DUR}s" repeatCount="indefinite"/>'


def shot(start, end, contents):
    fade = key([(start-.24,0),(start+.11,1),(end+.11,1),(end+.32,0)])
    return group(fade+contents,extra='opacity="0"')


def splash(seed, x, y, color=WHITE, amount=32):
    rnd = Random(seed)
    s = []
    for _ in range(amount):
        dx, dy = rnd.randrange(-80,100), rnd.randrange(-80,-12)
        dur = rnd.choice([.5,.6,.75,1,1.5])
        delay = rnd.random()*dur
        s.append(group(move(f'0 0;{dx/2} {dy};{dx} 5',dur,delay) + loop("opacity","0;.85;0",dur,delay) +
                       circle(rnd.randrange(-16,16),0,rnd.randint(1,4),color)))
    return group("".join(s),f'translate({x} {y})')


def waves(y, color, seconds, peak=10, width=1200):
    d = f'M-160 0' + (f'q40 -{peak} 80 0t80 0' * (width//160+3))
    return group(group(move("0 0;-160 0",seconds) +
                 path(d + "v180H-160Z",color, "#a3f5fe", 2.5) +
                 path(d,stroke=WHITE,weight=3,extra='transform="translate(22 9)" stroke-dasharray="25 38 6 14" opacity=".65"')),
                 f'translate(0 {y})')


def wordmark():
    def title(word,x,w):
        layers = []
        for dy, fill, edge, weight in [(8,"#7a271b","#02162b",12),(4,"#b9471e","#fff1bd",4),
                                        (0,"url(#gold)","#201828",3)]:
            layers.append(text(word,x,252+dy,119,fill,SERIF,900,'start',-2,
                               f'stroke="{edge}" stroke-width="{weight}" paint-order="stroke" stroke-linejoin="round"',w))
        return "".join(layers)
    top = (path("M112 127H236M456 127H580",stroke=GOLD,weight=2) + star(101,127,9) + star(591,127,9) +
           text("ONE PIECE",346,136,25,WHITE,SERIF,700,tracking=5))
    logo = title("CAT",56,242) + title("UIS",411,221) + group(insignia(352,213,.92),"rotate(-10 352 213)")
    sash = (path("M126 294L74 286L89 311L72 340L166 337V319H526V337L618 340L602 313L620 286L568 294Z",
                 "#9f1c1c","#341b18",4) +
            path("M118 280Q346 266 574 280V332Q346 318 118 332Z","#be2e23","#37161b",4) +
            path("M122 285Q346 271 570 285M122 327Q346 313 570 327",stroke=GOLD,weight=2) +
            text("THE GRAND VOYAGE",346,309,26,PAPER,SERIF,700,tracking=3) +
            star(153,302,9) + star(538,302,9))
    sub = text("VIBE CODING   /   KHÁNH HÒA, VN",346,381,19,WHITE,MONO,700,tracking=2)
    glints = "".join(group(loop("opacity","0;1;0;0;0;0",3,delay)+star(x,y,11,WHITE))
                     for x,y,delay in [(124,175,0),(398,182,1.3),(603,225,2.4)])
    return group(top+logo+sash+sub+glints,"rotate(-3 350 240)",'filter="url(#shadow)"')


def cover():
    water = (art("sea",0,-125,1200,690) + birds(654,79,1.1) + birds(1120,70,.8) +
             rect(0,358,1200,142,"url(#shade)",extra='opacity=".5"'))
    ship = (group(move("0 3;-4 -5;0 3",3) + group(move("-2 770 400;1 770 400;-2 770 400",3,0,"rotate") +
            art("sunny",564,84,416,416))) + splash(1,599,440) + splash(2,931,435))
    sea = water + ship + waves(438,"#0b89b5",3,16) + waves(467,"#074c77",2,19)
    luffy = clip("luffyEdge",rect(730,0,470,H,WHITE),
            group(move("0 0;0 -5;0 0",5) + art("captain",743,-310,465,827)))
    return (sea + luffy + rect(0,0,724,H,"url(#blueCover)") +
            compass(340,244,2.15,"#b6edf7",.13) +
            rect(0,0,575,H,"url(#dots)",extra='opacity=".13"') + wordmark())


def flag():
    # Two edges share a phase while the cloth ripples over the mast.
    cloth = ('M172 -30Q360 -70 590 -10T1250 0V516Q850 468 580 527T172 487Z;'
             'M172 -30Q460 75 690 -20T1250 -48V504Q960 580 660 500T172 487Z;'
             'M172 -30Q360 -70 590 -10T1250 0V516Q850 468 580 527T172 487Z')
    return (art("sea",0,-80,1200,690) + path("M152 -10V510",stroke="#4b2c1c", weight=42) +
            path("M155 -10V510",stroke="#c28b44", weight=14) +
            f'<path fill="url(#cloth)" d="{cloth.split(";")[0]}">{loop("d",cloth,1.5)}</path>' +
            group(move("-5 676 250;5 676 250;-5 676 250",1.5,0,"rotate") + insignia(676,250,3.53)) +
            rect(0,0,1200,H,"url(#sheen)",extra='opacity=".34"'))


def lightning(seed, x, y, dx, dy, color):
    rnd = Random(seed)
    d = f"M{x} {y}"
    for i in range(1,14):
        t = i/13
        d += f"L{x+dx*t+rnd.randint(-27,27):.1f} {y+dy*t+rnd.randint(-12,12):.1f}"
    return path(d,stroke=color,weight=9,extra='filter="url(#light)"') + path(d,stroke=WHITE,weight=2)


def storm():
    rnd = Random(112)
    rain = "".join(path(f"M{rnd.randint(-100,1420)} {rnd.randint(-160,520)}l-16 38",stroke="#c3e8ff",
                        weight=rnd.choice([1,2])) for _ in range(165))
    dragon = (circle(839,210,258,"url(#halo)") +
              group(move("0 4;0 -12;0 4",3) + art("kaido",502,-289,705,1058,
                    'style="mix-blend-mode:multiply"')))
    shine = group(loop("opacity","0;0;.8;.1;0;0;0",2.5) + lightning(37,492,-5,-120,380,"#8fdcff") +
                  lightning(41,996,-8,175,286,"#8fdcff"))
    ship = group(move("0 0;-2 -15;0 0",2) + group(move("-6 308 339;7 308 339;-6 308 339",2,0,"rotate") +
                 art("bow",-87,10,800,450)))
    return (art("storm",0,-78,1200,675) + dragon + shine + ship + splash(3,219,413) +
            waves(425,"#103455",2,22) + waves(459,"#081f40",1.5,18) +
            group(move("0 0;-55 130",.5) + rain,extra='opacity=".26"') +
            text("KAIDO",864,387,85,PAPER,SERIF,900,tracking=6,extra='stroke="#07142b" stroke-width="9" paint-order="stroke"'))


def burst(x, y, color, seed):
    rnd = Random(seed)
    rays = []
    for i in range(65):
        length = rnd.randint(285,730)
        a = rnd.uniform(0,360)
        rays.append(path(f'M{length} 0L1100 -{rnd.randint(2,12)}V7Z',color,extra=f'transform="rotate({a:.2f})"'))
    return group("".join(rays),f"translate({x} {y})",'opacity=".43"')


def duel(start, name, tag, color, image, effect, n):
    bg = rect(0,0,1200,H,NAVY) + rect(0,0,1200,H,color,extra='opacity=".16"') + rect(0,0,1200,H,"url(#dots)")
    face = clip("panel"+str(n),path("M580 -20H1250V530H400Z",WHITE),
                group(key([(start-.2,"84 0"),(start+.28,"10 0"),(start+3,"-8 0")],"translate") +
                      group(group(key([(start-.2,1.18),(start+.34,1),(start+3.15,1.085)],"scale") +
                                  group(image,"translate(-847 -195)")), "translate(847 195)")))
    strokes = path("M587 0L415 500M551 0L379 500",stroke=color,weight=7)
    ink = (path("M0 88L607 59L537 80L635 77L554 102L0 142Z",color) +
           text("GRAND LINE    /    "+n,62,118,23,NAVY,MONO,tracking=3,anchor="start",extra='transform="rotate(-4 62 118)"') +
           text(name,49,288,120,WHITE,SERIF,900,"start",-3,'stroke="#071524" stroke-width="6" paint-order="stroke"',445) +
           text(tag,64,344,25,color,MONO,700,"start",2) +
           path("M60 380H332L310 388H60Z",color))
    return (bg + face + strokes + burst(855,241,color,start) +
            group(key([(start-.25,"-310 0"),(start+.18,"9 0"),(start+.43,"0 0")],"translate") +
            group(ink,"rotate(-5 300 250)")) + effect)


def slash():
    shapes = []
    for i in range(3):
        t = 11.68 + i*.17
        d = 'M0 0Q680 -92 1570 0Q630 -43 0 0'
        shapes.append(group(group(key([(t,"-1700 0"),(t+.37,"-150 0"),(t+.7,"1340 0")],"translate") +
                            path(d,"#b443ff",WHITE,4,'filter="url(#light)"')),
                            f"translate(0 {55+192*i}) rotate({[17,-4,-16][i]})"))
    return "".join(shapes)


def flames():
    bits = []
    for i in range(16):
        x = 665 + i*35
        delay = i*.13
        bits.append(group(group(move("0 55;7 -28;24 -114",1.5,delay) +
                          loop("opacity","0;.94;0",1.5,delay) +
                          path("M0 0Q-20 -16 -8 -39Q-7 -30 -3 -33C-8 -70 25 -52 6 -94Q40 -70 17 -50Q16 -36 24 -46Q30 -11 0 0","#65eafa",WHITE,1)),
                          f"translate({x} {485+(i*23)%54}) scale({.55+(i%4)*.28})"))
    return "".join(bits)

def moonrise():
    sky = rect(0,0,1200,H,"#04091c")
    moon = group(key([(19.8,"0 185"),(20.65,"0 14"),(22.98,"0 -8")],"translate") +
                 art("moon",590,-151,470,836))
    rings = "".join(f'<circle cx="825" cy="250" r="0" stroke="#c3f4ff" stroke-width="4" fill="none">'
                    f'{loop("r","175;435",1.5,delay)}{loop("opacity",".7;0",1.5,delay)}</circle>'
                    for delay in (0,.26,.52))
    stars = "".join(group(loop("opacity",".22;.93;.22",2,i/7)+star(25+i*83%1150,21+i*71%450,2+i%5,WHITE))
                    for i in range(43) if not 563<25+i*83%1150<1088)
    return (sky + moon + rect(567,0,510,H,"url(#moonEdge)") + stars + rings +
            text("NHỊP TRỐNG",301,209,36,PAPER,SERIF,tracking=5) +
            text("TỰ DO",301,314,87,WHITE,SERIF,900,tracking=2) +
            star(301,141,16) + path("M136 141H275M327 141H464",stroke=GOLD,weight=1.6))


def transition(t):
    # The flag opens the voyage. Sword, fire, Haki and moonlight lead into the fast cuts.
    if t in (5,7,26):
        direction = -1 if t==7 else 1
        return group(key([(t-.32,f'{-1500*direction} 0'),(t,'0 0'),(t+.31,f'{1500*direction} 0')],"translate") +
                     path("M180 -10H1410L1070 510H-170Z",NAVY,GOLD,8) + insignia(615,250,1.26))
    if t==20:
        return group(key([(19.56,0),(19.88,1),(20.14,1),(20.52,0)]) + rect(0,0,1200,H,"#04091c"),extra='opacity="0"')
    if t==23:
        flash = circle(0,0,246,"url(#halo)")
        return group(group(key([(22.65,0),(22.99,1),(23.14,1),(23.55,0)]) +
                     key([(22.64,.05),(23.10,8),(23.55,10)],"scale") + flash,extra='opacity="0"'),
                     "translate(825 250)")
    color = {11:"#b96bff",14:"#4cdfff",17:"#e92843"}[t]
    ribbon = (path("M-330 530L94 -30H1560L1140 530Z",NAVY,color,21) +
              path("M-400 530L94 -30L-350 530ZM1460 -30L1068 530L1100 530Z",WHITE) +
              path("M-220 527L260 -30L-188 530ZM98 537L550 -30L115 530Z",color))
    return group(key([(t-.29,"-1660 0"),(t,"0 0"),(t+.29,"1660 0")],"translate") + ribbon)


def banner():
    defs = (grad("cloth",["#162744","#061021","#2a3549","#080e1d","#223448"],True) +
            grad("sheen",["#080f21","#47516d","#0a1120","#556276","#17253a"],True) + """
<linearGradient id="blueCover"><stop stop-color="#031a34"/><stop offset=".45" stop-color="#042441" stop-opacity=".94"/>
<stop offset=".69" stop-color="#09294d" stop-opacity=".75"/><stop offset="1" stop-color="#071631" stop-opacity="0"/></linearGradient>
<linearGradient id="moonEdge"><stop stop-color="#04091c"/><stop offset=".17" stop-color="#04091c" stop-opacity="0"/>
<stop offset=".83" stop-color="#04091c" stop-opacity="0"/><stop offset="1" stop-color="#04091c"/></linearGradient>""")
    shock = group(loop("opacity","0;0;1;.12;0;0",1.5) +
                 lightning(45,655,-5,-186,515,"#ff162c") + lightning(32,1050,500,135,-480,"#f22b41"))
    zoro = rect(388,0,825,H,"#38216a") + art("zoro",458,-99,786,786)
    sanji = art("sanji",456,0,749,997)
    shanks = art("shanks",397,-105,835,1252.5)
    gear = art("gear",391,-108,845,1267.5)
    streaks = "".join(group(group(move(f'-1650 0;{i*25} 0;1400 0',1.5,.16*i) +
                     path("M0 0L613 -6L955 0L688 4Z","#edf6ff")),f"translate(0 {12+i*65}) rotate(-9)")
                     for i in [0,1,7,8])
    cuts = [cover(),shot(5,7,flag()),shot(7,11,storm()),
            shot(11,14,duel(11,"ZORO","TAM KIẾM PHÁI","#d7a0ff",zoro,slash(),"01")),
            shot(14,17,duel(14,"SANJI","HẮC CƯỚC","#60ebff",sanji,flames(),"02")),
            shot(17,20,duel(17,"SHANKS","TÓC ĐỎ","#ff765e",shanks,shock,"03")),
            shot(20,23,moonrise()),
            shot(23,26,duel(23,"LUFFY","GEAR 5   /   THỨC TỈNH","#cfbeff",gear,streaks,"04"))]
    cuts.extend(transition(t) for t,_ in SHOTS[1:])
    return svg("CATOUIS — The Grand Voyage • One Piece",H,"".join(cuts),defs)
