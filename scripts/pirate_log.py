"""Logbook, crew, islands and annual sailing chart for the pirate README."""
from datetime import date
from random import Random

from pirate_kit import (GOLD, INK, MONO, NAVY, PAPER, RUST, SANS, SERIF, WHITE, art,
                        birds, chapter, circle, clip, compass, group,
                        loop, move, path, rect, star, svg, text)


def paper(h):
    return (rect(0,0,1200,h,"url(#paper)") +
            art("chart",0,(h-675)//2,1200,675,'style="mix-blend-mode:multiply" opacity=".125"') +
            rect(0,0,1200,h,"url(#dots)",extra='opacity=".045"'))


def seal(x,y):
    return group(circle(0,0,54,"none",RUST,4) + circle(0,0,48,"none",RUST,1.7) +
                 circle(0,-21,6,"none",RUST,5) +
                 path("M0 -16V29M-18 -10H18M-28 4Q0 48 28 4",stroke=RUST,weight=6) +
                 path("M-31 0L-16 6L-31 14ZM31 0L16 6L31 14Z",RUST) +
                 star(-34,-14,5,RUST) + star(34,-14,5,RUST),
                 f'translate({x} {y}) rotate(22) scale(.76)','opacity=".76"')


def wanted(d):
    # Template coordinates follow the original poster. Keep the photo inside the printed frame.
    bounty = f'{d.total_all*1_000_000:,}'
    photo = clip("wantedPhoto",rect(52,199,519,387,WHITE),art("luffy",.5,9,619,911))
    poster = (art("poster",0,0,635,935) + photo +
              text("CATOUIS",311,754,97,"#332019",SERIF,900,tracking=1,fit=493) +
              rect(98,779,466,63,"#deceba") +
              text(bounty+"–",103,829,51,"#352114",SERIF,400,"start",2,fit=451))
    return group(poster,"translate(103 30) rotate(-5 146 216) scale(.462)",'filter="url(#shadow)"')


def journal(d):
    page = [paper(494), compass(1126,164,1.9,INK,.11), wanted(d),seal(418,362),
            circle(226,40,11,"#733c29","#c79e56",3),circle(223,37,4,"#f5d789"),
            text("01     /     CAPTAIN’S LOG",475,84,19,RUST,MONO,700,"start",3),
            text("Catouis",469,169,89,INK,SERIF,700,"start",-3),
            text(f"@{d.login}",1106,163,26,RUST,MONO,700,"end"),
            path("M475 198H1119M475 203H1119",stroke=INK,weight=1.6),
            text("Khánh Hòa, Việt Nam",475,247,30,INK,SERIF,700,"start"),
            text(f"GITHUB  /  {d.since}",1118,245,20,RUST,MONO,700,"end",1),
            text("Mình viết code cùng AI, bắt đầu từ một ý tưởng nhỏ",475,293,25,INK,SANS,400,"start"),
            text("rồi đưa lên GitHub để thử, học và làm tốt hơn.",475,328,25,INK,SANS,400,"start"),
            path("M475 359H1119",stroke=INK,weight=1.5,extra='stroke-dasharray="6 5"')]
    for i,(v,name) in enumerate([(d.total_all,"ĐÓNG GÓP"),(d.repo_count,"REPO CÔNG KHAI"),(d.stars,"SAO"),(d.followers,"THEO DÕI")]):
        x = [541,724,903,1050][i]
        page.append(text(f"{v:,}",x,414,48,RUST,SERIF) + text(name,x,444,17,INK,SANS,tracking=.7))
        if i:
            page.append(star([0,621,826,971][i],410,6,RUST))
    return svg(f"Catouis • {d.total_all * 1000000:,} Berry · 1.000.000 Berry mỗi đóng góp",494,"".join(page),frame="#885728")


def haki(d):
    parts = [rect(0,0,1200,382,"url(#night)"),chapter(2,"Ba sắc Haki","HAKI")]
    info = [
        (art("robin",36,51,511,511),"#dfb1ff","QUAN SÁT", f"{d.active30}/30", "ngày có đóng góp"),
        (art("ace",446,-162,538,956),"#ffca70","VŨ TRANG", str(d.longest), "ngày liên tiếp tốt nhất"),
        (art("shanks",820,-15,476,714),"#ff8980","BÁ VƯƠNG", f"{d.merged}/{d.prs}", "pull request đã gộp")]
    for i,(photo,color,title,number,label) in enumerate(info):
        x = 35 + 379*i
        content = photo
        content += rect(x-46,161,466,193,"url(#shade)") + rect(x-10,124,385,231,"url(#fade)")
        content += (text(title,x+(63 if i else 23),174,23,color,SANS,700,"start",2) +
                    text(number,x+(44 if i else 23),267,58,WHITE,SERIF,700,"start",-1) +
                    text(label,x+(34 if i else 23),312,23,WHITE,SANS,700,"start"))
        shape = f'M{x+(0 if not i else 49)} 127H{x+(371 if i==2 else 420)}L{x+371} 350H{x}Z'
        parts += [clip("haki"+str(i),path(shape,WHITE),content), path(shape,stroke=color,weight=2),
                  group(loop("opacity",".26;.94;.26",3,i) + star(x+341,323,10,color))]
    return svg("Haki • Hoạt động trong 30 ngày, chuỗi dài nhất và pull request đã gộp",382,"".join(parts))


# Wanted portraits are placed at their original aspect ratio inside portholes.
# The coordinates are the centre of each face and the visible width, as ratios of the poster.
PORTRAITS = {
    "scholar": (.49,.418,.60,1.473), "nami": (.48,.415,.568,1.414),
    "franky": (.405,.392,.664,1.472), "chopper": (.44,.444,.635,1.473),
    "luffy": (.5,.42,.59,1.472), "swordsman": (.5,.403,.58,1.472),
    "cook": (.52,.418,.57,1.414), "usopp": (.493,.418,.65,1.455),
    "brook": (.485,.436,.644,1.49), "jinbe": (.497,.421,.655,1.472)}


def portrait(name, x, y, r, edge):
    cx,cy,frac,ratio = PORTRAITS[name]
    w = 2*r / frac
    p = (circle(x,y,r+9,NAVY,edge,3) + circle(x,y,r+3,edge) +
         clip("face-"+name,circle(x,y,r,WHITE),art(name,x-cx*w,y-cy*w*ratio,w,w*ratio)))
    return p


def allies():
    parts = [rect(0,0,1200,433,"url(#night)"),
             rect(0,0,1200,433,"url(#grid)",extra='opacity=".16"'),
             compass(0,379,2.3,GOLD,.11),compass(1200,379,2.3,GOLD,.11),
             chapter(3,"Đồng đội AI","STRAW HAT CREW")]
    members = [("scholar","ROBIN","Claude","Đọc code, gỡ rối","#cdb3ff"),
               ("nami","NAMI","ChatGPT","Vạch hướng đi","#ffc776"),
               ("franky","FRANKY","Codex","Viết code, chạy test","#71dbff"),
               ("chopper","CHOPPER","Antigravity","Thử nghiệm ý tưởng","#ffa6ac")]
    for i,(face,who,name,role,color) in enumerate(members):
        x = 178+281*i
        if i:
            parts.append(path(f"M{x-140} 175v170",stroke="#4a6573",weight=1.4,extra='stroke-dasharray="5 8"'))
        parts += [group(move("0 1;0 -4;0 1",4,i*.5) + portrait(face,x,209,75,color) +
                        group(group(move("0;360",38,i,"rotate") + circle(0,0,90,"none",color,2,
                              'stroke-dasharray="2 10"')),f'translate({x} 209)')),
                  rect(x-70,275,140,29,color,2),
                  text(who,x,296,17,NAVY,MONO,700,tracking=2),
                  text(name,x,351,42,PAPER,SERIF),text(role,x,390,22,WHITE,SANS,400)]
    return svg("Đồng đội AI • Claude, ChatGPT, Codex và Antigravity",433,"".join(parts))


def fruits(d):
    items = [("fire",130,231,-3),("gum",117,139,0),("heart",124,220,0),
             ("blue",114,203,0),("shadow",137,137,0),("ice",97,141,0)]
    parts = [rect(0,0,1200,392,"url(#paper)"),
             rect(0,0,1200,392,"url(#dots)",extra='opacity=".033"'),
             chapter(4,"Trái ác quỷ","DEVIL FRUITS",False)]
    for i, ((name,share),(fruit,w,h,dy)) in enumerate(zip(d.languages,items)):
        x = 600 + (i-(len(d.languages)-1)/2)*188
        parts += [circle(x,201,77,"#fff8df","#926328",2),circle(x,201,72,"none","#bd9048",1.2),
                  clip("fruit"+str(i),circle(x,201,71,WHITE),group(move("0 3;0 -3;0 3",3,i/2) +
                       art(fruit,x-w/2,201-h/2+dy,w,h,'style="mix-blend-mode:multiply"'))),
                  text(name,x,313,25,INK,SANS,fit=168 if len(name)>12 else None),
                  text(f"{share:.1%}".replace(".",","),x,353,24,RUST,MONO)]
    return svg("Ngôn ngữ theo số byte mã nguồn công khai, không tính fork",392,"".join(parts),frame="#885728")

def island(i, x, y):
    # Distinct islands with beaches, surf, hills, palms, roofs and lighthouses.
    sand,leaves,outline = "#ffdb7d","#40885c","#463328"
    parts = ['<ellipse cy="15" rx="77" ry="19" fill="#58b5b5" stroke="#fffee6" stroke-width="3"/>',
             path("M-67 12Q-48 4 -46 1Q-38 -8 -22 -6Q16 -18 42 1Q62 0 64 14Q54 21 22 22Q-48 30 -67 12",sand,outline,2)]
    if i in (0,1,3,5):
        parts += [path("M-53 5L-18 -39L8 -17L28 -46L51 6Z","#67975c",outline,2),
                  path("M-18 -39L1 -1L-35 7L-7 -1ZM28 -46L29 5L51 6Z","#385e50")]
    if i in (1,2,4):
        parts += [path("M-19 11L-12 -41H7L15 11Z",WHITE,outline,2),
                  path("M-15 -21H10L12 -9H-17ZM-18 -40V-56H13V-40Z","#cc3a24",outline,2),
                  path("M-24 -57L-4 -73L17 -57Z","#a6281d",outline,2),
                  rect(-9,-53,13,9,"#ffee96"),group(loop("opacity","0;.92;0",3,i*.25)+circle(-3,-50,25,"url(#halo)"))]
    if i in (0,3,5):
        for k in range(2 if i==3 else 1):
            parts.append(group(rect(-15,-15,31,25,"#f9e9bc",0,'stroke="#49312a" stroke-width="2"') +
                         rect(-5,-3,9,12,"#74472a") + path("M-22 -15L1 -32L20 -15Z","#af3f29",outline,2),
                         f'translate({k*38-13} 0)'))
    for side in ([-1,1] if i in (0,2,4) else [1]):
        palms = path("M-3 9Q5 -13 13 -27L18 -28Q9 -5 5 10Z","#a56c3d",outline,2)
        palms += group(move("-5 14 -27;5 14 -27;-5 14 -27",4,i/2,"rotate") +
                       path("M13 -29Q-4 -54 -18 -26Q-9 -33 6 -26Q-6 -26 -6 -12Q1 -22 14 -24Q21 -25 33 -12Q32 -25 20 -28Q28 -35 42 -28Q34 -47 18 -36Q21 -50 9 -52Z",
                            leaves,outline,1.5))
        parts.append(group(palms,f'translate({side*35} 0) scale({side*.91} .91)'))
    return group("".join(parts),f'translate({x} {y})')


def chart(d):
    coords = [(130,321),(321,210),(488,365),(694,217),(854,350),(1060,235)][:len(d.projects)]
    parts = [rect(0,0,1200,487,"#a4d6cf"),art("chart",0,-75,1200,675,'opacity=".24" style="mix-blend-mode:multiply"'),
             rect(0,0,1200,487,"url(#grid)",extra='opacity=".48"'),
             compass(111,110,1,"#3f5c53",.63), compass(1107,462,1.38,"#425953",.38),
             chapter(5,"Hải đồ dự án","GRAND LINE",False)]
    rnd = Random(23)
    for _ in range(54):
        x,y = rnd.randrange(52,1158),rnd.randrange(128,460)
        parts.append(path(f"M{x} {y} q7 6 14 0t14 0t14 0",stroke="#1d6a73",weight=1.7,extra='opacity=".4"'))
    route = "M-60 218"
    for i,(x,y) in enumerate(coords):
        route += f"Q{x-86} {y+(-75 if i%2 else 52)} {x} {y}"
    route += "Q1240 294 1082 406"
    parts.append(path(route,stroke=RUST,weight=4,extra='stroke-dasharray="9 9" stroke-linecap="round"'))
    parts += [circle(1082,406,54,"#fff2ca","#663421",2),
              clip("prize",circle(1082,406,51,WHITE),art("treasure",1036,358,92,92)),
              group(loop("opacity",".05;1;.05",2) + star(1114,370,13,WHITE) + star(1048,430,9,GOLD))]
    parts.append(group(f'<animateMotion path="{route}" dur="26s" repeatCount="indefinite" begin="-6s"/>' +
                       group(move("0 0;0 -6;0 0",2) + art("bow",-86,-85,172,97))))
    for i,((x,y),repo) in enumerate(zip(coords,d.projects)):
        name = repo["name"]
        if len(name)>15:
            name = name[:14]+"…"
        w = min(232, max(124,len(name)*13+45))
        parts += [island(i,x,y), rect(x-w/2,y+39,w,39,NAVY,3,'stroke="#ecca87" stroke-width="2"'),
                  text(name,x,y+66,22,PAPER,MONO,700,fit=w-26 if len(name)>13 else None),
                  circle(x-60,y-35,19,RUST,PAPER,2),text(i+1,x-60,y-28,21,WHITE,SERIF)]
    return svg("Hải đồ • "+" · ".join(r["name"] for r in d.projects),487,"".join(parts),frame="#595038")


def project(i, repo):
    face = ["luffy","swordsman","cook","usopp","brook","jinbe"][i]
    accent = ["#ffb264","#95db96","#ffdb82","#f9b885","#d7b7ff","#70e5d8"][i]
    name = repo["name"] if len(repo["name"]) < 21 else repo["name"][:19]+"…"
    parts = [rect(0,0,390,220,"url(#night)"),rect(0,0,390,220,"url(#dots)",extra='opacity=".35"'),
             compass(341,68,1.27,accent,.11),
             portrait(face,86,76,42,accent),
             text(f"0{i+1}",348,80,54,accent,SERIF,anchor="end",extra='opacity=".36"'),
             text(repo["language"],151,68,21,accent,SANS,700,"start",fit=145 if len(repo["language"])>13 else None),
             text(f'{repo["commits"]:,} commits',151,98,18,WHITE,MONO,700,'start'),
             path("M38 139H348",stroke=accent,weight=1.2),
             text(name,194,181,29,PAPER,SANS,700,fit=313 if len(name)>16 else None)]
    return svg(repo["name"]+" • "+str(repo["commits"])+" commits",220,"".join(parts),width=390,frame=accent)


def ocean(d):
    palette = ["#264561","#237a93","#32b9c1","#82edda","#ffcf68"]
    levels = ["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"]
    parts = [rect(0,0,1200,513,"url(#night)"),art("sea",0,-388,1200,690,'opacity=".35"'),
             rect(0,0,1200,302,"url(#shade)"),chapter(6,"Biển đóng góp","CONTRIBUTION OCEAN"),
             birds(896,138,.79),birds(175,127,.65)]
    coast = "M-100 212"
    px = min(20.5,1092/len(d.weeks))
    start = (1200-px*len(d.weeks))/2
    totals = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in d.weeks]
    top = max(1,max(totals))
    last_label = -10
    for i,w in enumerate(d.weeks):
        x = round(start+i*px,1)
        y = round(218-60*(totals[i]/top)**.65)
        coast += f" L{x+8:.1f} {y}"
        for day in w["contributionDays"]:
            k = levels.index(day["contributionLevel"])
            when = date.fromisoformat(day["date"])
            row = (when.weekday()+1)%7
            ty = 249+row*px
            parts.append(rect(x,ty,px-3.1,px-3.1,palette[k],3))
            if k==4:
                parts.append(group(loop("opacity",".12;.88;.12",4,(i%11)/3) +
                             star(x+8.6,ty+8.6,5,WHITE)))
            if when.day==1 and i-last_label>=3 and i<len(d.weeks)-1:
                parts.append(text(f"T{when.month}",x+8,418,18,PAPER,MONO))
                last_label=i
    coast += " L1310 211"
    parts += [path(coast+"V237H-100Z","#28d7e1",extra='opacity=".16"'),
              path(coast,stroke="#7fe2db",weight=2.5),
              group(f'<animateMotion path="{coast}" dur="32s" begin="-11s" repeatCount="indefinite"/>' +
                    group(move("-5 0 0;4 0 0;-5 0 0",2,0,"rotate") + art("sunny",-48,-78,96,96),"scale(-1 1)")),
              text(f"{d.total_year:,} đóng góp trong 12 tháng",63,471,25,WHITE,SANS,700,"start"),
              text(f"Chuỗi hiện tại  /  {d.streak} ngày",596,471,23,GOLD),
              text("Ít",889,471,21,WHITE),text("Nhiều",1102,471,21,WHITE)]
    parts += [rect(915+i*27,453,22,22,col,4) for i,col in enumerate(palette)]
    return svg(f"Biển đóng góp • {d.total_year} lượt · Sóng cao theo tổng đóng góp mỗi tuần",513,"".join(parts))


def ending():
    # Display the supplied sideways crew still in landscape orientation.
    crew = group(art("reunion",0,0,453,805),"translate(395 390) rotate(-90)")
    contents = (art("dusk",0,-132,660,496) +
                clip("family",path("M599 0H1200V334H481Z",WHITE),crew) +
                path("M599 0L481 334",stroke=GOLD,weight=6) +
                path("M580 0L462 334",stroke=WHITE,weight=2) +
                rect(0,0,600,334,"url(#fade)") + rect(0,0,555,334,"url(#fade)",extra='opacity=".52"') + birds(389,74,.81) +
                text("TO BE CONTINUED",69,90,21,GOLD,MONO,700,"start",3) +
                text("Hẹn gặp lại",65,162,61,WHITE,SERIF,700,"start") +
                text("trên Grand Line!",65,224,48,WHITE,SERIF,700,"start") +
                path("M69 257H312L301 246L355 259L301 272L312 261H69Z",GOLD))
    surprise = (rect(0,0,1200,334,NAVY) +
                clip("goldPile",path("M601 0H1200V334H481Z",WHITE),art("buggy",477,0,725,725)) +
                compass(102,58,2.4,GOLD,.12) +
                path("M599 0L481 334",stroke=GOLD,weight=6) +
                text("SAU ĐOẠN KẾT",69,87,22,GOLD,MONO,700,"start",3) +
                text("Kho báu đâu?",65,161,60,WHITE,SERIF,700,"start") +
                text("Buggy đến trước rồi!",65,225,41,GOLD,SERIF,700,"start") +
                group(loop("opacity","0;1;0",1.6) + star(670,230,15,WHITE) + star(1008,175,17,WHITE)))
    reveal = ('<animate attributeName="opacity" dur="16s" values="0;0;1;1;0;0" '
              'keyTimes="0;.61;.64;.88;.91;1" repeatCount="indefinite"/>')
    return svg("Hẹn gặp lại trên Grand Line!",334,contents+group(reveal+surprise,extra='opacity="0"'))
