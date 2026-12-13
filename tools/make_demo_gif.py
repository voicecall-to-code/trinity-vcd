"""Makes assets/demo-ko.gif and assets/demo-en.gif (the picture at the top of README).
usage: python tools/make_demo_gif.py out.gif logo.png ko|en      (needs Pillow; only for the picture, not for Trinity)"""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out, LOGO, LANG = sys.argv[1], sys.argv[2], sys.argv[3]
S = 2; W, H = 960, 540
F = r"C:\Windows\Fonts\malgun.ttf"; FB = r"C:\Windows\Fonts\malgunbd.ttf"
def f(s, b=False): return ImageFont.truetype(FB if b else F, int(s * S))
def P(*v): return tuple(int(x * S) for x in v)
BG1, BG2 = (10, 12, 28), (34, 18, 60)
CARD, CARD2, LINE, TXT, MUT = (24, 28, 52), (16, 19, 38), (58, 66, 104), (240, 243, 252), (146, 156, 190)
BLUE, GREEN, ORANGE, PINK, VIOLET, YEL = (92, 170, 255), (64, 220, 146), (255, 170, 80), (236, 110, 200), (150, 110, 255), (255, 214, 90)

L = {
 "ko": dict(sub="AI 방이 여러 개여도, 새 방은 마지막으로 일한 곳부터 이어서 합니다",
   rooms=("휴대폰 음성 통화", "듀엣(같이 통화)", "클라우드 코드방", "PC 코드방"),
   lines=("통화메모 +1줄", "듀엣메모 +1줄", "작업DB +1줄", "바통: 다음 할 일"),
   hub="GitHub · 내 저장소", new="새 방 열림", chk="최신 자리 찾는 중…",
   latest="← 최신: 여기서 이어서", also="← 1분 안: 같이 보기",
   last="바통 · 다음 할 일", resume="이어서 일하는 중",
   steps=("방마다 일함", "GitHub에 올라감", "새 방 열림", "최신 찾기", "이어서"),
   cap=("통화방·듀엣·클라우드방·PC방 — 각자 일하고 기록을 남깁니다",
        "기록은 전부 GitHub 저장소 한 곳에 올라갑니다",
        "새 방을 열면 Trinity가 저절로 돌아갑니다 (12초 안, 안 막힘)",
        "올라간 순서로 '마지막으로 일한 곳'을 맨 위에 보여 줍니다",
        "어느 방에서 열어도, 마지막 자리부터 이어서 합니다"),
   end="개인·작은 회사 무료 · 파이썬+git만 · 설치는 AI에게 '설치해'"),
 "en": dict(sub="Many AI rooms. A new room picks up exactly where the last one stopped.",
   rooms=("Phone voice call", "Duet call", "Cloud code room", "PC code room"),
   lines=("call notes +1", "duet notes +1", "work log +1", "baton: next step"),
   hub="GitHub · your repo", new="New room opens", chk="finding the latest…",
   latest="<- LATEST: continue here", also="<- within 1 min: check too",
   last="baton · next step", resume="continuing",
   steps=("Rooms work", "Push to GitHub", "New room", "Find latest", "Continue"),
   cap=("Call, duet, cloud and PC rooms each work and leave notes",
        "Every note goes up to one GitHub repo",
        "Open a new room: Trinity runs by itself (max 12 s, never blocks)",
        "It puts the last place anyone worked on top - by upload order",
        "Any room, any computer: continue from the last spot"),
   end="Free for individuals & small companies · Python + git · tell your AI \"install it\""),
}[LANG]

logo = Image.open(LOGO).convert("RGBA")
lw = int((230 if LANG == "ko" else 200) * S); logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)

def make_bg():
    im = Image.new("RGB", (W * S, H * S)); d = ImageDraw.Draw(im)
    for y in range(H * S):
        t = y / (H * S); d.line((0, y, W * S, y), fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3)))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for (cx, cy, r, c) in ((170, 300, 220, BLUE), (800, 260, 230, GREEN), (480, 280, 160, VIOLET)):
        gd.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=c + (20,))
    g = g.filter(ImageFilter.GaussianBlur(40 * S)); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 32): d.line(P(x, 0, x, H), fill=(255, 255, 255, 7), width=S)
    for y in range(0, H, 32): d.line(P(0, y, W, y), fill=(255, 255, 255, 7), width=S)
    return im
BASE = make_bg()
RC = (BLUE, PINK, VIOLET, ORANGE)
ROOMS = [(40, 132 + i * 86, 262, 204 + i * 86) for i in range(4)]
HUB = (350, 190, 560, 430); NEW = (650, 132, 920, 470)

def glow(im, box, color, r=20, a=1.0):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle(P(*box), int(r * S), outline=color + (int(210 * a),), width=int(10 * S))
    g = g.filter(ImageFilter.GaussianBlur(14 * S)); im.paste(g, (0, 0), g)

def ease(t): t = max(0, min(1, t)); return 0.5 - 0.5 * math.cos(math.pi * t)

def frame(st):
    im = BASE.copy(); on = st["active"]; pul = 0.75 + 0.25 * math.sin(st["t"] * 5)
    for i in range(4):
        if i in on: glow(im, ROOMS[i], RC[i], a=pul)
    if "hub" in on: glow(im, HUB, PINK, a=pul)
    if "new" in on: glow(im, NEW, GREEN, a=pul)
    d = ImageDraw.Draw(im, "RGBA")
    d.text(P(40, 26), "Trinity", font=f(30, True), fill=TXT)
    w1 = d.textlength("Trinity", font=f(30, True)) / S
    d.text(P(48 + w1, 26), "VCD", font=f(30, True), fill=GREEN)
    d.text(P(42, 66), L["sub"], font=f(15), fill=MUT)
    im.paste(logo, (int((W - 36) * S - logo.width), int(50 * S - logo.height / 2)), logo)
    x = 40
    for i, nm in enumerate(L["steps"]):
        act = i == st["step"]; past = i < st["step"]
        tw = d.textlength(nm, font=f(12, True)) / S + 34
        d.rounded_rectangle(P(x, 92, x + tw, 114), int(11 * S), fill=(VIOLET + (230,)) if act else ((255, 255, 255, 28) if past else (255, 255, 255, 10)))
        d.text(P(x + 12, 103), f"{i+1}", font=f(11, True), fill=TXT if (act or past) else MUT, anchor="lm")
        d.text(P(x + 24, 103), nm, font=f(12, True), fill=TXT if (act or past) else MUT, anchor="lm")
        x += tw + 8
    # rooms
    for i, box in enumerate(ROOMS):
        d.rounded_rectangle(P(*box), int(16 * S), fill=CARD, outline=RC[i] if i in on else LINE, width=int(2 * S))
        d.ellipse(P(box[0] + 14, box[1] + 15, box[0] + 26, box[1] + 27), fill=RC[i])
        d.text(P(box[0] + 34, box[1] + 21), L["rooms"][i], font=f(13, True), fill=TXT, anchor="lm")
        if st["written"] > i:
            d.text(P(box[0] + 16, box[1] + 50), "+ " + L["lines"][i], font=f(12, True), fill=RC[i], anchor="lm")
        elif i in on:
            for k in range(3):
                a = int(120 + 120 * abs(math.sin(st["t"] * 6 + k)))
                d.ellipse(P(box[0] + 18 + k * 12, box[1] + 46, box[0] + 24 + k * 12, box[1] + 52), fill=RC[i] + (a,))
    # hub
    d.rounded_rectangle(P(*HUB), int(20 * S), fill=CARD, outline=PINK if "hub" in on else LINE, width=int(3 * S))
    d.ellipse(P(366, 206, 380, 220), fill=PINK)
    d.text(P(388, 213), L["hub"], font=f(14, True), fill=TXT, anchor="lm")
    for k in range(min(st["up"], 4)):
        y = 236 + k * 46
        d.rounded_rectangle(P(366, y, 544, y + 38), int(9 * S), fill=CARD2)
        d.ellipse(P(376, y + 14, 386, y + 24), fill=RC[k])
        d.text(P(394, y + 19), L["lines"][k], font=f(12, True), fill=TXT, anchor="lm")
    # flows rooms -> hub
    for i, box in enumerate(ROOMS):
        x1, y1 = box[2], (box[1] + box[3]) / 2; x2, y2 = HUB[0], 250 + i * 46
        for j in range(12):
            t = (j + (st["t"] * 4) % 1) / 12
            d.ellipse(P(x1 + (x2 - x1) * t - 1.4, y1 + (y2 - y1) * t - 1.4, x1 + (x2 - x1) * t + 1.4, y1 + (y2 - y1) * t + 1.4), fill=LINE)
        if st["dot"] and st["dot"][0] == i:
            t = ease(st["dot"][1]); xx, yy = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for r, al in ((16, 45), (9, 110), (5, 255)): d.ellipse(P(xx - r, yy - r, xx + r, yy + r), fill=RC[i] + (al,))
    # hub -> new room
    x1, y1, x2 = HUB[2], 310, NEW[0]
    for j in range(8):
        xa = x1 + (j + (st["t"] * 4) % 1) * (x2 - x1) / 8
        d.ellipse(P(xa - 1.4, y1 - 1.4, xa + 1.4, y1 + 1.4), fill=LINE)
    if st["pull"] is not None:
        xx = x1 + (x2 - x1) * ease(st["pull"])
        for r, al in ((18, 45), (10, 110), (5, 255)): d.ellipse(P(xx - r, y1 - r, xx + r, y1 + r), fill=GREEN + (al,))
    # new room (terminal)
    d.rounded_rectangle(P(*NEW), int(18 * S), fill=CARD, outline=GREEN if "new" in on else LINE, width=int(3 * S))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse(P(668 + i * 16, 148, 678 + i * 16, 158), fill=c)
    d.text(P(724, 153), L["new"] if st["opened"] else "…", font=f(14, True), fill=TXT if st["opened"] else MUT, anchor="lm")
    d.rounded_rectangle(P(666, 172, 904, 454), int(10 * S), fill=(8, 10, 22))
    if st["opened"]:
        y = 188
        d.text(P(678, y), "TRINITY-RESUME", font=f(12, True), fill=MUT); y += 26
        if st["found"] < 0:
            d.text(P(678, y), "> " + L["chk"], font=f(12, True), fill=ORANGE)
            if int(st["t"] * 4) % 2 == 0: d.rectangle(P(678, y + 24, 685, y + 38), fill=TXT)
        else:
            rows = ((3, L["latest"], YEL), (2, L["also"], MUT), (1, "", MUT), (0, "", MUT))
            for n, (k, tag, col) in enumerate(rows[:st["found"] + 1]):
                if n == 0: d.rounded_rectangle(P(672, y - 4, 898, y + 40), int(6 * S), fill=(255, 214, 90, 30))
                d.ellipse(P(680, y + 5, 690, y + 15), fill=RC[k])
                d.text(P(698, y + 10), L["lines"][k], font=f(12, True), fill=TXT if n < 2 else MUT, anchor="lm")
                if tag: d.text(P(698, y + 28), tag, font=f(11, True), fill=col, anchor="lm")
                y += 48 if tag else 30
            if st["resume"]:
                y += 8
                d.text(P(678, y), L["last"], font=f(11, True), fill=MUT); y += 22
                d.text(P(678, y), "> " + L["resume"], font=f(12, True), fill=GREEN)
                if int(st["t"] * 4) % 2 == 0: d.rectangle(P(678, y + 24, 685, y + 38), fill=TXT)
    d.rounded_rectangle(P(40, 488, W - 40, 522), int(17 * S), fill=(255, 255, 255, 18), outline=(255, 255, 255, 40), width=S)
    d.text(P(W / 2, 505), st["cap"], font=f(15, True), fill=TXT, anchor="mm")
    return im.resize((W, H), Image.LANCZOS)

frames, durs = [], []; T = [0.0]
def add(ms=70, **k):
    T[0] += 0.07
    st = dict(active=set(), written=0, up=0, dot=None, pull=None, opened=False, found=-1, resume=False,
              step=0, cap="", t=T[0]); st.update(k)
    frames.append(frame(st)); durs.append(ms)
C = L["cap"]
for i in range(4):
    for _ in range(7): add(active={i}, written=i, up=i, step=0, cap=C[0])
    for j in range(9): add(active={i, "hub"}, written=i + 1, up=i, dot=(i, j / 8), step=1 if i else 0, cap=C[1] if i else C[0])
    add(active={"hub"}, written=i + 1, up=i + 1, step=1, cap=C[1])
for _ in range(8): add(active={"hub"}, written=4, up=4, step=1, cap=C[1])
for _ in range(8): add(active={"new"}, written=4, up=4, opened=True, step=2, cap=C[2])
for j in range(11): add(active={"hub", "new"}, written=4, up=4, opened=True, pull=j / 10, step=2, cap=C[2])
for n in range(4):
    for _ in range(5): add(active={"new"}, written=4, up=4, opened=True, found=n, step=3, cap=C[3])
for _ in range(14): add(active={"new"}, written=4, up=4, opened=True, found=3, step=3, cap=C[3])
for _ in range(26): add(active={"new"}, written=4, up=4, opened=True, found=3, resume=True, step=4, cap=C[4])
for _ in range(22): add(active={"new"}, written=4, up=4, opened=True, found=3, resume=True, step=5, cap=L["end"])
durs[-1] = 1500
sheet = Image.new("RGB", (W, H * 6))
for j, i in enumerate((0, 30, 70, 100, -1)): sheet.paste(frames[i], (0, H * j))
big = Image.new("RGB", (W, H), (255, 255, 255)); lg2 = Image.open(LOGO).convert("RGBA"); lg2 = lg2.resize((W, int(lg2.height * W / lg2.width))); big.paste(lg2, (0, 0), lg2); sheet.paste(big, (0, H * 5))
pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
q = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
q[0].save(out, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
frames[-1].save(out.replace(".gif", "_cover.png"))
print("frames", len(q))
