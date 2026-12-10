"""Builds site/heatmap.html from the entry files in content/heatmap/.
Notes and reasons for hidden entries are not published on the page."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIST_TO_LABELS = {"events": "eventLabels", "results": "resultLabels",
                  "waiting": "waitingLabels", "submits": "submitLabels"}


def load_entries(folder):
    """Read one JSON file per entry and rebuild the structure the page expects.
    Each list of {date, label} becomes a date list plus a date->label map."""
    entries = []
    for f in sorted(folder.glob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        c = {}
        for k, v in raw.items():
            if k in LIST_TO_LABELS:
                c[k] = [i["date"] for i in v if i.get("date")]
                labels = {i["date"]: i["label"] for i in v if i.get("date") and i.get("label")}
                if labels:
                    c[LIST_TO_LABELS[k]] = labels
            else:
                c[k] = v
        entries.append(c)
    return entries


DATA = load_entries(ROOT / "content" / "heatmap")
KEEP = ["id","name","org","cat","date","kind","status","played","hidden","url","urlLabel",
        "events","eventLabels","regs","regLabels","submits","submitLabels","waiting","waitingLabels","results","resultLabels","note","result"]
# Hidden entries never reach the page: their names, notes and links would otherwise sit in the page source.
# Entries marked "not-qualified" (did not qualify for the next round) are dropped too, so they vanish from the page.
DATA = [c for c in DATA if not c.get("hidden") and c.get("status") != "not-qualified"]
DATA = [{k: c[k] for k in KEEP if k in c} for c in DATA]
data_js = json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/")

# status colours (same as the original heatmap)
COLOURS = {"out":"#65e6ae","pending":"#17452f","registered":"#4a90d9","due":"#dec23a",
           "upcoming":"#dec23a","missed":"#4a4442","event":"#f0862e","result":"#a78bfa"}
colour_vars = "\n".join(f"  --c-{k}: {v};" for k, v in COLOURS.items())

BASE_CSS = r"""
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 var(--font);min-height:100%}
.wrap{max-width:1100px;margin:0 auto;padding:36px 20px 80px;position:relative;z-index:1}
h1{margin:0;font:700 clamp(28px,5vw,44px)/1.05 var(--display);text-transform:var(--htransform);color:var(--h1);letter-spacing:var(--hls)}
.sub{color:var(--mute);margin:10px 0 0;font-size:15px}
.panel{background:var(--panel);border:var(--panel-border);border-radius:var(--radius);padding:var(--pad);box-shadow:var(--panel-shadow);margin-top:28px}
.bar{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:20px}
.group{display:inline-flex;gap:6px;flex-wrap:wrap;align-items:center}
.btn{font:inherit;font-size:14px;color:var(--ink);background:var(--btn);border:var(--btn-border);border-radius:var(--btn-radius);padding:7px 14px;cursor:pointer;min-height:36px}
.btn[aria-pressed="true"]{background:var(--btn-on);color:var(--btn-on-ink);border-color:var(--btn-on);font-weight:700}
.btn:disabled{opacity:.35;cursor:default}
.btn:focus-visible,.cell:focus-visible{outline:2px dashed var(--sel);outline-offset:2px}
.navlab{min-width:10em;text-align:center;font-weight:700;color:var(--h2);letter-spacing:.04em}
.scroll{overflow-x:auto;padding-bottom:8px}
:root{--cell:14px;--gap:3px}
/* year heatmap */
.yheat{display:inline-flex;flex-direction:column;gap:6px}
.ylabels{display:grid;grid-auto-flow:column;grid-auto-columns:var(--cell);column-gap:var(--gap);grid-template-rows:auto;height:16px;padding-left:calc(var(--cell) + 8px)}
.ylabels span{grid-row:1;font-size:11px;color:var(--mute);white-space:nowrap;cursor:pointer;align-self:end}
.ylabels span:hover{color:var(--h2)}
.ybody{display:flex;gap:8px}
.wdl{display:grid;grid-template-rows:repeat(7,var(--cell));row-gap:var(--gap);font-size:10px;color:var(--mute);line-height:var(--cell);width:28px}
.ygrid{display:grid;grid-template-rows:repeat(7,var(--cell));grid-auto-flow:column;grid-auto-columns:var(--cell);gap:var(--gap)}
/* cells */
.cell{width:var(--cell);height:var(--cell);border:0;padding:0;margin:0;border-radius:var(--cell-r);background:var(--empty);cursor:pointer;color:var(--ink);font:inherit;position:relative;display:block;transition:filter .15s}
.cell:hover{filter:brightness(1.3)}
.cell.off{background:transparent;cursor:default;pointer-events:none}
.cell.future{background-image:repeating-linear-gradient(135deg,transparent 0 4px,rgba(255,255,255,.035) 4px 5px)}
.cell.has{background-image:none}
.cell.today{outline:1px solid var(--ink);outline-offset:1px}
.cell.sel{outline:2px solid var(--sel);outline-offset:2px;z-index:1}
.cell .warn{position:absolute;top:0;right:2px;font-size:9px;font-weight:700;color:#3a2f06;line-height:1}
.cell .n{position:absolute;inset:0;display:grid;place-items:center;font-size:10px;color:var(--mute);pointer-events:none}
.cell.has .n{color:#06070d;font-weight:700}
/* month + calendar */
.mh{margin:0 0 8px;font-size:14px;color:var(--h2);font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.mh.link{cursor:pointer}
.mh.link:hover{text-decoration:underline}
.mgrid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.mgrid .wd{font-size:10px;color:var(--mute);text-align:center;padding-bottom:2px}
.mgrid .cell{width:100%;height:auto;aspect-ratio:1}
.mgrid .blank{aspect-ratio:1}
.cal-year{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:26px 22px}
.cal-year .mgrid{gap:3px}
.cal-year .cell .n{font-size:9px}
.month.big{max-width:720px;margin:0 auto}
.month.big .mgrid{gap:6px}
.month.big .cell .n{font-size:14px}
.month.big .mgrid .wd{font-size:12px}
/* legend */
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:22px;font-size:12px;color:var(--mute)}
.legend span{display:inline-flex;align-items:center;gap:7px}
.sw{display:inline-block;width:12px;height:12px;border-radius:var(--cell-r)}
/* day box */
.day{margin-top:24px;border-top:var(--line-top);padding-top:20px;display:grid;grid-template-columns:minmax(180px,1fr) 2fr;gap:20px}
.day .eyebrow{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
.day h2{margin:6px 0 0;font-size:20px;color:var(--h2)}
.day .count{font:700 34px/1 var(--display);margin-top:10px;color:var(--ink)}
.day .muted{color:var(--mute)}
.day ol{list-style:none;margin:0;padding:0}
.day li{display:grid;grid-template-columns:14px 1fr auto;gap:12px;align-items:start;padding:12px 0;border-top:var(--line-top)}
.day li:first-child{border-top:0;padding-top:0}
.day li i{width:12px;height:12px;border-radius:var(--cell-r);margin-top:5px}
.day li strong{display:block;font-weight:700}
.day li small{color:var(--mute);font-size:13px}
.day li p{margin:8px 0 0;font-size:14px;line-height:1.5;color:var(--ink);opacity:.88}
.day li p.res{font-weight:700;color:var(--c-result);opacity:1}
.day li a{color:var(--h2);font-size:13px;text-decoration:none;white-space:nowrap;padding-top:2px}
.day li a:hover{text-decoration:underline}
@media (max-width:700px){.day{grid-template-columns:1fr}}
.head{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}
.back{display:inline-block;margin-top:8px;color:var(--ink);text-decoration:none;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;border:2px solid var(--h2);padding:9px 16px;white-space:nowrap;background:transparent}
.back:hover,.back:focus-visible{color:#06070d;background:var(--h2);text-decoration:none}
#tip{position:fixed;pointer-events:none;display:none;background:var(--tip);color:var(--ink);border:var(--panel-border);border-radius:var(--radius);padding:8px 10px;font-size:12px;max-width:300px;z-index:20}
#tip b{display:block;margin-bottom:4px}
#tip div{color:var(--mute)}
"""

JS = r"""
(function(){
const DATA = __DATA__;
const DAY = 86400000, WARN = 30, GRACE = 1;
const css = getComputedStyle(document.documentElement);
const COL = {};
['out','pending','registered','due','upcoming','missed','event','result'].forEach(k => COL[k] = css.getPropertyValue('--c-' + k).trim());
const PRI = {out:8, pending:7, registered:6, result:5, event:4, due:3, upcoming:2, missed:1};
const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const MONL = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const WDS = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
const WDL = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
const pad = n => String(n).padStart(2,'0');
const key = d => d.getFullYear() + '-' + pad(d.getMonth()+1) + '-' + pad(d.getDate());
const parse = s => { const p = s.split('-').map(Number); return new Date(p[0], p[1]-1, p[2]); };
const sod = d => new Date(d.getFullYear(), d.getMonth(), d.getDate());
const add = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
const diff = (a, b) => Math.round((sod(b) - sod(a)) / DAY);
const wd = d => (d.getDay() + 6) % 7;
const fmtLong = d => WDL[wd(d)] + ' ' + d.getDate() + ' ' + MONL[d.getMonth()] + ' ' + d.getFullYear();
const TODAY = sod(new Date());
const S = {scope:'year', view:'heat', year:TODAY.getFullYear(), month:TODAY.getMonth(), sel:null};
let BY = new Map();

const hasOcc = c => !!((c.events&&c.events.length)||(c.results&&c.results.length)||(c.waiting&&c.waiting.length)||(c.regs&&c.regs.length));
const hasLife = c => hasOcc(c) || !!c.played;

function deadlineSt(c){
  const s = c.status;
  if (s==='out') return ['out','Participated · result out'];
  if (s==='pending') return ['pending','Participated · awaiting result'];
  if (s==='registered') return ['registered','Registered'];
  if (s==='missed') return ['missed','Backed out'];
  if (hasLife(c) || !c.date) return ['upcoming','Not registered'];
  const d = parse(c.date);
  if (d < TODAY) return ['missed','Missed · not registered'];
  if (diff(TODAY, d) <= WARN) return ['due','Due within 30 days · not registered'];
  return ['upcoming','Not registered'];
}
function itemSt(it){
  const c = it.c, s = c.status, lab = it.label;
  if (s === 'missed') return ['missed', lab || 'Backed out'];
  switch (it.kind){
    case 'deadline': return deadlineSt(c);
    case 'event':
      if (s==='out') return ['out', lab||'Competition day · result out'];
      if (s==='pending') return ['pending', lab||'Competition day · awaiting result'];
      return ['event', lab||'Competition day'];
    case 'registered': return ['registered', lab||'Registered'];
    case 'submit':
      if (s==='out') return ['out', lab||'Submission due'];
      if (s==='pending') return ['pending', lab||'Submission due'];
      return ['event', lab||'Submission due'];
    case 'waiting': return ['pending', lab||'Participated · awaiting result'];
    case 'result': return ['result', lab || (parse(it.date) < TODAY ? 'Result out' : 'Result expected')];
  }
  return ['upcoming',''];
}

function build(){
  const map = new Map();
  const push = (d, it) => { if (!map.has(d)) map.set(d, []); map.get(d).push(it); };
  for (const c of DATA){
    if (c.hidden) continue;   // hidden (fails criteria) entries are not published
    const occ = hasOcc(c);
    if (c.date && !(occ && parse(c.date) < TODAY)) push(c.date, {c, kind:'deadline', date:c.date});
    for (const d of (c.events||[])) push(d, {c, kind:'event', date:d, label:(c.eventLabels||{})[d]});
    for (const d of (c.regs||[])) push(d, {c, kind:'registered', date:d, label:(c.regLabels||{})[d]});
    for (const d of (c.submits||[])) push(d, {c, kind:'submit', date:d, label:(c.submitLabels||{})[d]});
    for (const d of (c.waiting||[])) push(d, {c, kind:'waiting', date:d, label:(c.waitingLabels||{})[d]});
    for (const d of (c.results||[])){
      if (parse(d) < TODAY && diff(parse(d), TODAY) > GRACE) continue;  // old results live as text on the entry
      push(d, {c, kind:'result', date:d, label:(c.resultLabels||{})[d]});
    }
  }
  BY = new Map();
  for (const [d, list] of map){
    const items = list.map(it => { const [cls, text] = itemSt(it); return Object.assign(it, {cls, text}); });
    items.sort((a,b) => PRI[b.cls] - PRI[a.cls]);
    const cols = [...new Set(items.map(i => i.cls))];
    BY.set(d, {items, top: items[0].cls, cols});
  }
}

const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };

function cellBg(rec){
  if (!rec) return null;
  if (rec.cols.length === 1) return COL[rec.top];
  const step = 100 / rec.cols.length;
  return 'conic-gradient(' + rec.cols.map((c,i) => COL[c] + ' ' + (i*step).toFixed(2) + '% ' + ((i+1)*step).toFixed(2) + '%').join(',') + ')';
}
function dayCell(date, opts){
  opts = opts || {};
  const k = key(date), rec = BY.get(k);
  const b = el('button', 'cell');
  b.type = 'button'; b.dataset.k = k;
  if (opts.off){ b.classList.add('off'); b.disabled = true; b.tabIndex = -1; return b; }
  if (rec){
    b.classList.add('has');
    b.style.background = cellBg(rec);
    if (rec.items.some(i => i.cls === 'due')) b.appendChild(el('span', 'warn', '!'));
  } else if (date > TODAY) b.classList.add('future');
  if (+date === +TODAY) b.classList.add('today');
  if (S.sel === k) b.classList.add('sel');
  if (opts.num) b.appendChild(el('span', 'n', String(date.getDate())));
  const names = rec ? rec.items.map(i => i.c.name + ' — ' + i.text).join('; ') : 'nothing scheduled';
  b.setAttribute('aria-label', fmtLong(date) + ': ' + names);
  b.addEventListener('mouseenter', () => showTip(b, date, rec));
  b.addEventListener('mouseleave', hideTip);
  b.addEventListener('focus', () => showTip(b, date, rec));
  b.addEventListener('blur', hideTip);
  b.addEventListener('click', () => { S.sel = (S.sel === k ? null : k); hideTip(); render(); });
  return b;
}

function monthBlock(y, m, big){
  const wrap = el('section', 'month' + (big ? ' big' : ''));
  const h = el('h3', 'mh' + (big ? '' : ' link'), MONL[m] + ' ' + y);
  if (!big) h.addEventListener('click', () => { S.scope = 'month'; S.month = m; S.year = y; render(); });
  const g = el('div', 'mgrid');
  WDS.forEach(w => g.appendChild(el('span', 'wd', w)));
  const lead = wd(new Date(y, m, 1));
  for (let i = 0; i < lead; i++) g.appendChild(el('span', 'blank'));
  const n = new Date(y, m+1, 0).getDate();
  for (let d = 1; d <= n; d++) g.appendChild(dayCell(new Date(y, m, d), {num:true}));
  wrap.append(h, g);
  return wrap;
}

function yearHeat(y){
  const jan1 = new Date(y, 0, 1), dec31 = new Date(y, 11, 31);
  const start = add(jan1, -wd(jan1));
  const end = add(dec31, 6 - wd(dec31));
  const weeks = Math.round((end - start) / DAY + 1) / 7;
  const wrap = el('div', 'yheat');
  const labels = el('div', 'ylabels');
  for (let m = 0; m < 12; m++){
    const col = Math.floor(diff(start, new Date(y, m, 1)) / 7);
    const s = el('span', null, MON[m]);
    s.style.gridColumnStart = (col + 1);
    s.addEventListener('click', () => { S.scope = 'month'; S.month = m; S.year = y; render(); });
    s.title = 'Open ' + MONL[m];
    labels.appendChild(s);
  }
  const body = el('div', 'ybody');
  const wdl = el('div', 'wdl');
  ['','Mon','','Wed','','Fri',''].forEach(t => wdl.appendChild(el('span', null, t)));
  const grid = el('div', 'ygrid');
  for (let w = 0; w < weeks; w++) for (let r = 0; r < 7; r++){
    const dt = add(start, w*7 + r);
    grid.appendChild(dayCell(dt, {off: dt.getFullYear() !== y}));
  }
  body.append(wdl, grid);
  wrap.append(labels, body);
  return wrap;
}

function renderMap(){
  const host = document.getElementById('map');
  host.innerHTML = '';
  const scroll = el('div', 'scroll');
  if (S.scope === 'month') scroll.appendChild(monthBlock(S.year, S.month, true));
  else if (S.view === 'heat') scroll.appendChild(yearHeat(S.year));
  else {
    const g = el('div', 'cal-year');
    for (let m = 0; m < 12; m++) g.appendChild(monthBlock(S.year, m, false));
    scroll.appendChild(g);
  }
  host.appendChild(scroll);
}

function renderBar(){
  document.querySelectorAll('[data-scope]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.scope === S.scope)));
  document.querySelectorAll('[data-view]').forEach(b => {
    b.setAttribute('aria-pressed', String(b.dataset.view === S.view));
    b.disabled = S.scope === 'month';
  });
  document.getElementById('navlab').textContent = S.scope === 'year' ? String(S.year) : MONL[S.month] + ' ' + S.year;
}

function renderDay(){
  const box = document.getElementById('day');
  box.innerHTML = '';
  if (!S.sel){
    box.appendChild(el('p', 'muted', 'Click a coloured square to list that day here.'));
    return;
  }
  const d = parse(S.sel), rec = BY.get(S.sel);
  const left = el('div');
  left.append(el('div', 'eyebrow', 'Selected day'), el('h2', null, fmtLong(d)));
  const items = rec ? rec.items : [];
  left.appendChild(el('div', 'count', String(items.length)));
  left.appendChild(el('div', 'muted', items.length === 1 ? 'entry' : 'entries'));
  const right = el('div');
  if (!items.length) right.appendChild(el('p', 'muted', 'Nothing scheduled on this day.'));
  else {
    const ol = el('ol');
    for (const it of items){
      const li = el('li');
      const sw = el('i'); sw.style.background = COL[it.cls];
      const txt = el('div');
      txt.append(el('strong', null, it.c.name), el('small', null, (it.c.org ? it.c.org + ' · ' : '') + it.text));
      if (it.c.note) txt.appendChild(el('p', 'desc', it.c.note));
      if (it.c.status === 'out' && it.c.result) txt.appendChild(el('p', 'res', it.c.result));
      li.append(sw, txt);
      if (it.c.url){
        const a = el('a', null, (it.c.urlLabel || 'Open').replace(/\s*↗\s*$/, '') + ' ↗');
        a.href = it.c.url; a.target = '_blank'; a.rel = 'noopener';
        li.appendChild(a);
      } else li.appendChild(el('span'));
      ol.appendChild(li);
    }
    right.appendChild(ol);
  }
  box.append(left, right);
}

const tip = document.getElementById('tip');
function showTip(b, date, rec){
  tip.innerHTML = '';
  tip.appendChild(el('b', null, fmtLong(date)));
  if (!rec) tip.appendChild(el('div', null, 'Nothing scheduled'));
  else rec.items.forEach(i => tip.appendChild(el('div', null, i.c.name + ' — ' + i.text)));
  tip.style.display = 'block';
  const r = b.getBoundingClientRect();
  const x = Math.min(r.left, window.innerWidth - 310), y = r.bottom + 8 > window.innerHeight - 120 ? r.top - tip.offsetHeight - 8 : r.bottom + 8;
  tip.style.left = Math.max(8, x) + 'px'; tip.style.top = Math.max(8, y) + 'px';
}
function hideTip(){ tip.style.display = 'none'; }

function render(){ build(); renderBar(); renderMap(); renderDay(); }

document.querySelectorAll('[data-scope]').forEach(b => b.addEventListener('click', () => {
  S.scope = b.dataset.scope; S.sel = null; render();
}));
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => { S.view = b.dataset.view; render(); }));
document.getElementById('prev').addEventListener('click', () => shift(-1));
document.getElementById('next').addEventListener('click', () => shift(1));
function shift(n){
  if (S.scope === 'year') S.year += n;
  else { const t = new Date(S.year, S.month + n, 1); S.year = t.getFullYear(); S.month = t.getMonth(); }
  render();
}
document.addEventListener('keydown', e => { if (e.key === 'Escape' && S.sel){ S.sel = null; render(); } });
render();
})();
"""

def page(title, theme_css, theme_vars):
    js = JS.replace("__DATA__", data_js)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{
{colour_vars}
{theme_vars}
}}
{BASE_CSS}
{theme_css}
</style>
</head>
<body>
<div class="wrap">
  <header class="head">
    <div>
      <h1>Competitions</h1>
      <p class="sub">Deadlines, events and results, by day.</p>
    </div>
    <a class="back" href="index.html">← Back to Portfolio</a>
  </header>
  <section class="panel" aria-label="Competition heatmap">
    <div class="bar">
      <div class="group" role="group" aria-label="Scope">
        <button type="button" class="btn" data-scope="year" aria-pressed="true">Year</button>
        <button type="button" class="btn" data-scope="month" aria-pressed="false">Month</button>
      </div>
      <div class="group" role="group" aria-label="View">
        <button type="button" class="btn" data-view="heat" aria-pressed="true">Heatmap</button>
        <button type="button" class="btn" data-view="cal" aria-pressed="false">Calendar</button>
      </div>
      <div class="group" aria-label="Navigate">
        <button type="button" class="btn" id="prev" aria-label="Previous">‹</button>
        <span class="navlab" id="navlab">—</span>
        <button type="button" class="btn" id="next" aria-label="Next">›</button>
      </div>
    </div>
    <div id="map"></div>
    <div class="legend" aria-label="Legend">
      <span><i class="sw" style="background:var(--c-out)"></i>participated · result out</span>
      <span><i class="sw" style="background:var(--c-pending)"></i>participated · awaiting result</span>
      <span><i class="sw" style="background:var(--c-registered)"></i>registered</span>
      <span><i class="sw" style="background:var(--c-due)"></i>due within 30 days</span>
      <span><i class="sw" style="background:var(--c-upcoming)"></i>upcoming · not registered</span>
      <span><i class="sw" style="background:var(--c-event)"></i>competition day</span>
      <span><i class="sw" style="background:var(--c-result)"></i>result</span>
      <span><i class="sw" style="background:var(--c-missed)"></i>missed</span>
      <span><i class="sw" style="background:conic-gradient(var(--c-out) 0 50%, var(--c-event) 50% 100%)"></i>more than one kind that day</span>
      <span><i class="sw" style="outline:1px solid var(--ink);outline-offset:1px;background:transparent"></i>today</span>
    </div>
    <div class="day" id="day" aria-live="polite"></div>
  </section>
</div>
<div id="tip" role="tooltip"></div>
<script>
{js}
</script>
</body>
</html>
"""

CABINET_VARS = """
  --bg:#06070d; --panel:#0b0e1a; --panel-border:3px solid #37f2ff; --panel-shadow:0 0 0 3px #000,0 0 40px rgba(55,242,255,.22);
  --radius:0px; --pad:26px; --ink:#d9f7e8; --mute:#6b7a99; --line:#1f2a44; --line-top:1px solid #1f2a44;
  --empty:#131a2c; --h1:#37f2ff; --h2:#ffd23f; --hls:.04em; --display:"Courier New",ui-monospace,Menlo,Consolas,monospace; --font:"Courier New",ui-monospace,Menlo,Consolas,monospace;
  --htransform:uppercase; --btn:#080b15; --btn-border:2px solid #1f2a44; --btn-radius:0px; --btn-on:#ff3d8b; --btn-on-ink:#000;
  --sel:#ffd23f; --cell-r:0px; --tip:#0b0e1a;
"""
CABINET_CSS = """
/* full-screen sizing */
html,body{font-size:18px}
.wrap{max-width:none;padding:2.2vw 2.6vw 4vw}
:root{--cell:clamp(12px,min(1.3vw,2.8vh),32px);--gap:clamp(2px,.25vw,5px)}
h1{font-size:clamp(38px,8vw,130px)!important}
@media (max-width:700px){.ygrid,.ylabels{min-width:860px}.wrap{padding:24px 16px 60px}}
.sub{font-size:clamp(16px,1.4vw,22px)}
.panel{padding:clamp(18px,2vw,40px)}
.btn{font-size:clamp(14px,1.1vw,18px);padding:10px 18px}
.navlab{font-size:clamp(16px,1.3vw,22px)}
.mh{font-size:clamp(15px,1.2vw,20px)}
.month.big{max-width:1100px}
.cal-year{grid-template-columns:repeat(auto-fill,minmax(320px,1fr))}
.legend{font-size:clamp(13px,1vw,16px)}
.day h2{font-size:clamp(20px,1.6vw,28px)}
.yheat{display:flex;width:100%}
.ybody{flex:1;min-width:0}
.ylabels{flex:1;grid-auto-columns:minmax(0,1fr);padding-left:36px;margin-left:0}
.ylabels span{min-width:0}
.ygrid{width:100%;grid-auto-columns:minmax(0,1fr);gap:var(--gap)}
.ygrid .cell{width:100%;height:auto;aspect-ratio:1}
.yheat{flex-direction:column}
.ylabels{display:grid}
.day li strong{font-size:clamp(16px,1.2vw,20px)}
.day li small{font-size:clamp(14px,1.05vw,17px)}
.day .count{font-size:clamp(40px,3.4vw,60px)}
h1{text-shadow:3px 3px 0 #ff3d8b,6px 6px 0 #2a0b25}
body::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:50;
  background:repeating-linear-gradient(to bottom,rgba(0,0,0,.28) 0 1px,transparent 1px 3px),radial-gradient(ellipse at center,transparent 60%,rgba(0,0,0,.6) 100%)}
.btn{text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.navlab{color:var(--h2)}
.mh{letter-spacing:.1em}
"""

SCORE_VARS = """
  --bg:#06070d; --panel:#0b0e1a; --panel-border:2px solid #1f2a44; --panel-shadow:0 0 0 1px #06070d,0 0 28px rgba(255,61,139,.12);
  --radius:6px; --pad:24px; --ink:#d9f7e8; --mute:#6b7a99; --line:#1f2a44; --line-top:1px dashed #1f2a44;
  --empty:#121828; --h1:#ff3d8b; --h2:#37f2ff; --hls:.02em; --display:"Courier New",ui-monospace,Menlo,Consolas,monospace; --font:"Courier New",ui-monospace,Menlo,Consolas,monospace;
  --htransform:none; --btn:#0b0e1a; --btn-border:1px solid #1f2a44; --btn-radius:4px; --btn-on:#ffd23f; --btn-on-ink:#06070d;
  --sel:#37f2ff; --cell-r:4px; --tip:#0b0e1a;
"""
SCORE_CSS = """
:root{--cell:15px;--gap:4px}
h1{text-shadow:0 0 18px rgba(255,61,139,.45)}
.panel{box-shadow:0 0 0 1px #06070d,0 0 28px rgba(55,242,255,.10)}
.mh{letter-spacing:.06em}
"""

out = ROOT / "site"
out.mkdir(exist_ok=True)
(out / "heatmap.html").write_text(page("Competitions · heatmap", CABINET_CSS, CABINET_VARS), encoding="utf-8")
print("wrote site/heatmap.html", "entries:", len(DATA))
