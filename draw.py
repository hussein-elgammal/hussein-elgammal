"""Draws the profile cards in img/ from live GitHub data. Run nightly by .github/workflows/redraw.yml."""
import base64, collections, datetime, html, json, os, subprocess, textwrap

USER = "hussein-elgammal"
X_HANDLE = "Husein_Elgamal"
BG, CARD, BD, FG, MUT, DIM = "#0b0d0e", "#13171a", "#262c30", "#eef2f1", "#9aa5a8", "#6b767a"
AC, AC_INK = "#1fd1a0", "#06231b"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

FONT = base64.b64encode(open("fonts/BricolageGrotesque.woff2", "rb").read()).decode()
e = lambda s: html.escape(str(s), quote=True)

def svg(w, h, body, label, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{e(label)}">'
        f"<style>@font-face{{font-family:'BG';src:url(data:font/woff2;base64,{FONT}) format('woff2');font-weight:200 800}}"
        f".s{{font-family:'BG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}.m{{font-family:{MONO}}}"
        ".up{animation:up .7s cubic-bezier(.2,.8,.2,1) both}@keyframes up{from{opacity:0;transform:translateY(10px)}}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:gr 1.1s cubic-bezier(.2,.8,.2,1) .3s both}@keyframes gr{from{transform:scaleX(0)}}"
        ".col{transform-box:fill-box;transform-origin:bottom;animation:gc .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gc{from{transform:scaleY(0)}}"
        ".bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
        f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}{extra}</style>"
        '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1a2024"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{BD}"/>{body}</svg>')

def tx(x, y, s, size=16, fill=FG, weight=400, cls="m", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{e(s)}</text>'

def write(name, content):
    os.makedirs("img", exist_ok=True)
    open(f"img/{name}.svg", "w").write(content)

# ---------- data ----------
Q = """query($u:String!){user(login:$u){followers{totalCount}
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
raw = subprocess.run(["gh", "api", "graphql", "-f", f"query={Q}", "-F", f"u={USER}"], capture_output=True, text=True, check=True).stdout
user = json.loads(raw)["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
days = [(datetime.date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
total, followers = cal["totalContributions"], user["followers"]["totalCount"]
by_month = collections.OrderedDict()
for d, c in days: by_month[(d.year, d.month)] = by_month.get((d.year, d.month), 0) + c
best_month_key = max(by_month, key=by_month.get)
best_day = max(days, key=lambda x: x[1])
today = datetime.date.today()
MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
stamp = f"redrawn every night · {today.day} {MON[today.month-1]} {today.year}"

# ---------- hero ----------
b = f'<rect x="48" y="52" width="64" height="64" rx="16" fill="{AC}"/>' + tx(80, 98, "H", 40, AC_INK, 800, "s", "middle")
b += tx(136, 98, "Hi, I'm", 64, FG, 800, "s") 
b += f'<rect x="384" y="52" width="296" height="72" rx="14" fill="{AC}"/>' + tx(532, 108, "Hussein", 64, AC_INK, 800, "s", "middle")
b += tx(48, 168, "Senior Software Engineer for AI automation and SaaS. I build systems, APIs and", 18, MUT)
b += tx(48, 194, "integrations, and own the work from requirements to deployment.", 18, MUT)
x = 48
for s in ["rails", "react", "aws", "ai agents + mcp", "programmer"]:
    w = len(s) * 8.4 + 26
    b += f'<rect x="{x}" y="222" width="{w}" height="28" rx="14" fill="none" stroke="{AC}" stroke-opacity=".6"/>' + tx(x + 13, 241, s, 13, AC)
    x += w + 10
b += f'<g transform="rotate(-3 1070 70)"><rect x="960" y="48" width="220" height="40" rx="8" fill="{AC}"/>' + tx(1070, 74, "hussein-elgammal", 15, AC_INK, 700, "m", "middle") + "</g>"
write("hero", svg(1200, 290, b, "Hi, I'm Hussein. Senior Software Engineer for AI automation and SaaS."))

# ---------- stats ----------
b = tx(48, 72, "On GitHub", 34, FG, 800, "s", "start", 'letter-spacing="-1"') + tx(1152, 70, stamp, 14, DIM, 400, "m", "end")
cards = [(f"{total:,}", ["contributions in", "the last year"], True),
         (f"{by_month[best_month_key]:,}", ["my most productive month,", f"{MON[best_month_key[1]-1]} {best_month_key[0]}"], False),
         (f"{best_day[1]:,}", ["my record for a single day,", f"{best_day[0].day} {MON[best_day[0].month-1]} {best_day[0].year}"], False)]
for i, (n, ls, hot) in enumerate(cards):
    x = 48 + i * 376
    b += f'<g class="up" style="animation-delay:{.15+i*.1}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{AC if hot else CARD}" stroke="{AC if hot else BD}"/>'
    b += tx(x + 22, 182, n, 66, AC_INK if hot else FG, 800, "s", "start", 'letter-spacing="-2"')
    for j, l in enumerate(ls): b += tx(x + 22, 220 + j * 22, l, 14, "#0c3d2f" if hot else MUT)
    b += "</g>"
write("stats", svg(1200, 316, b, f"On GitHub: {total:,} contributions in the last year, {by_month[best_month_key]:,} in my most productive month, {best_day[1]} as my record for a single day."))

# ---------- follow cards ----------
FOL = json.load(open("followers.json"))  # LinkedIn and X expose no counts to scripts: edit followers.json by hand
def follow(name, title, key, note, label):
    n = FOL[key]
    b = tx(48, 60, title, 14, MUT, 600, "m", "start", 'letter-spacing=".5"')
    b += f'<g class="up" style="animation-delay:.4s"><rect x="420" y="38" width="112" height="36" rx="10" fill="{AC}"/>' + tx(476, 62, "follow →", 15, AC_INK, 700, "m", "middle") + "</g>"
    if n is None:
        b += tx(46, 132, "X" if key == "x" else "in", 64, FG, 800, "s", "start", 'letter-spacing="-2"')
    else:
        big = f"{n:,}"
        b += tx(46, 132, big, 64, FG, 800, "s", "start", 'letter-spacing="-2"') + tx(46 + len(big) * 34 + 18, 132, "followers", 18, MUT)
        label = f"{n} followers. Follow."
    b += tx(48, 188, note, 14, DIM)
    write(name, svg(580, 220, b, label))
follow("follow-li", "LINKEDIN  HUSSEIN ELGAMMAL", "linkedin", "work, writing and what I'm building", "Follow Hussein Elgammal on LinkedIn.")
follow("follow-x", f"X  @{X_HANDLE.upper()}", "x", "updates, builds and small wins", f"Follow @{X_HANDLE} on X.")

# ---------- heatmap (last 26 weeks) ----------
weeks = cal["weeks"][-26:]
mx = max(max(d["contributionCount"] for d in w["contributionDays"]) for w in weeks) or 1
def shade(c):
    if c == 0: return "#14191c", DIM
    r = c / mx
    return ("#0f5f4a", "#bff5e6") if r < .25 else ("#12886a", "#e6fff8") if r < .5 else ("#17b58b", "#06231b") if r < .75 else (AC, AC_INK)
half = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
b = tx(48, 72, f"{half:,}", 34, AC, 800, "s") + tx(48 + len(f"{half:,}") * 19 + 14, 72, "contributions in the last 6 months", 34, FG, 800, "s", "start", 'letter-spacing="-1"')
cw, ch, gx = 40, 26, 43
last_m = None
for i, w in enumerate(weeks):
    x = 48 + i * gx
    m = datetime.date.fromisoformat(w["contributionDays"][0]["date"]).month
    if m != last_m: b += tx(x, 106, MON[m-1], 12, DIM); last_m = m
    for j, d in enumerate(w["contributionDays"]):
        y = 118 + j * 30; fill, ink = shade(d["contributionCount"])
        if datetime.date.fromisoformat(d["date"]) > today: continue
        b += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="5" fill="{fill}"/>'
        if d["contributionCount"]: b += tx(x + cw/2, y + 17, d["contributionCount"], 11, ink, 600, "m", "middle")
b += tx(48, 352, "contributions per day", 12, DIM)
write("heatmap", svg(1200, 372, b, f"{half} contributions in the last 6 months, per day."))

# ---------- months ----------
keys = list(by_month)[-12:]; vals = [by_month[k] for k in keys]; top = max(vals) or 1
b = tx(48, 72, "Every month", 34, FG, 800, "s", "start", 'letter-spacing="-1"') + tx(1152, 70, "contributions per month, last 12 months", 14, DIM, 400, "m", "end")
bw = 78
for i, (k, v) in enumerate(zip(keys, vals)):
    x = 48 + i * (bw + 14); h = max(6, 190 * v / top); y = 300 - h; hot = v == top
    b += f'<rect class="col" style="animation-delay:{i*.05}s" x="{x}" y="{y}" width="{bw}" height="{h}" rx="8" fill="{AC if hot else "#1c2327"}"/>'
    b += tx(x + bw/2, y - 10, f"{v:,}", 14, AC if hot else MUT, 700, "m", "middle") + tx(x + bw/2, 326, MON[k[1]-1], 13, DIM, 400, "m", "middle")
write("months", svg(1200, 352, b, f"Contributions per month over the last 12 months, best month {by_month[best_month_key]}."))

# ---------- terminal ----------
L = [("$", "whoami", True, AC), ("hussein elgammal  ·  senior software engineer  ·  programmer", None, True, FG),
     ("I build systems people depend on: warehouses, field sales, integrations.", None, False, "#b8c3c6"), None,
     ("$", "now", True, AC), ("at ILLA since Oct 2024, led the WMS that replaced Infor CloudSuite SCE-WM", None, False, "#b8c3c6"),
     ("live in 3 warehouses, building Loadout on the side (coming soon)", None, False, "#b8c3c6"), None,
     ("$", "ask-me-about", True, AC), ("ruby on rails, integrations, mobile backends, cloud, ai agents", None, False, "#b8c3c6")]
b = f'<rect x="24" y="24" width="1152" height="{70+len(L)*34}" rx="14" fill="#101416" stroke="{BD}"/>'
b += ''.join(f'<circle cx="{50+i*20}" cy="52" r="6" fill="{c}"/>' for i, c in enumerate(["#ff6b6b", "#3a444a", AC]))
b += tx(600, 57, "hussein@elgammal: ~", 14, DIM, 400, "m", "middle") + f'<line x1="24" y1="76" x2="1176" y2="76" stroke="{BD}"/>'
y = 112
for n, row in enumerate(L):
    if row:
        p, s, bold, col = row
        if s: b += tx(64, y, p, 18, AC, 700) + tx(90, y, s, 18, FG, 700)
        else: b += tx(64, y, p, 18, col, 700 if bold else 400)
        b = b.replace("", "")
    y += 34
b += f'<rect class="bl" x="64" y="{y-14}" width="10" height="20" fill="{AC}"/>'
H = 70 + len(L) * 34 + 48
write("terminal", svg(1200, H, b, "whoami: Hussein Elgammal, senior software engineer. Now at ILLA, led the WMS live in 3 warehouses, building Loadout."))

# ---------- stack ----------
G = [("languages", "ruby · javascript · typescript · python · go · java · c++ · sql"), ("backend + frontend", "rails · node · graphql · react · hotwire · shopify · sidekiq"),
     ("data + cloud", "postgres · redis · mongodb · supabase · aws · docker · terraform · cloudflare"), ("ai + automation", "claude code · mcp · cursor · ai agents")]
b = tx(48, 72, "What I build with", 34, FG, 800, "s", "start", 'letter-spacing="-1"')
for i, (g, s) in enumerate(G): b += tx(48, 128 + i * 40, g, 15, AC, 700) + tx(280, 128 + i * 40, s, 15, FG)
write("stack", svg(1200, 150 + len(G) * 40, b, "Tech stack"))
print("drew", total, "contributions,", followers, "followers")
