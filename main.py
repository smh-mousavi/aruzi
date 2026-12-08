# Native Persian Aruz app (Kivy). No HTML, JavaScript, FastAPI or WebView.
from __future__ import annotations
import html, math, random, re, time, unicodedata, wave, threading
from pathlib import Path
from urllib.parse import quote, urlparse
from array import array
import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None

GANJOOR_BEYT_URL = 'https://c.ganjoor.net/beyt-json.php'
GANJOOR_DATA_BASE = 'https://cdn.jsdelivr.net/gh/ganjoor/ganjoor-data@main'
TIMEOUT = (8, 12)

ARKAN = [
 ('فاعلاتن','— ◡ — —'),('فعلاتن','◡ ◡ — —'),('فاعلن','— ◡ —'),('فعلن','◡ ◡ —'),
 ('مفاعیلن','◡ — — —'),('مفاعلن','◡ — ◡ —'),('فعولن','◡ — —'),('مستفعلن','— — ◡ —'),
 ('مفتعلن','— ◡ ◡ —'),('مفعول','— — —'),('مفاعیل','◡ — —'),('فاعلات','— ◡ —'),
 ('فعلات','◡ ◡ —'),('فعل','◡ —'),('فع','—')]

# Meter catalog copied from the backend project; used to validate the fetched poem rhythm.

_RAW_METRES: list[tuple[str, str, str]] = [
    # بحر هزج
    ("hazzaj", "هزج", "مفاعیلن مفاعیلن مفاعیلن مفاعیلن"),
    ("hazzaj", "هزج", "مفعول مفاعیلن مفعول مفاعیلن"),
    ("hazzaj", "هزج", "مفاعیلن مفاعیلن مفاعیلن فعولن"),
    ("hazzaj", "هزج", "مفعولن مفعولن مفعولن مفعولن"),
    ("hazzaj", "هزج", "مفاعلن مفاعلن مفاعلن مفاعلن"),
    ("hazzaj", "هزج", "مفاعیل مفاعیل مفاعیل فعولن"),
    ("hazzaj", "هزج", "مفعول مفاعیل مفاعیل فعل"),
    ("hazzaj", "هزج", "مفعول مفاعیل مفاعیل فعولن"),
    ("hazzaj", "هزج", "مفاعیلن مفاعیلن مفاعیلن"),
    ("hazzaj", "هزج", "مفاعیلن مفاعیلن فعولن"),
    ("hazzaj", "هزج", "مفاعلن مفاعلن مفاعلن"),
    ("hazzaj", "هزج", "مفعول مفاعلن مفاعیلن"),
    ("hazzaj", "هزج", "مفعول مفاعلن فعولن"),
    ("hazzaj", "هزج", "مفاعیلن مفاعیلن"),
    ("hazzaj", "هزج", "مفاعیلن فعولن مفاعیلن فعولن"),
    ("hazzaj", "هزج", "مفاعیل فعولن مفاعیل فعولن"),
    ("hazzaj", "هزج", "مفاعلن فعولن مفاعلن فعولن"),

    # بحر رجز
    ("rajaz", "رجز", "مستفعلن مستفعلن مستفعلن مستفعلن"),
    ("rajaz", "رجز", "مفتعلن مفتعلن مفتعلن مفتعلن"),
    ("rajaz", "رجز", "مفتعلن مفاعلن مفتعلن مفاعلن"),
    ("rajaz", "رجز", "مفتعلن مفتعلن مفتعلن فع"),
    ("rajaz", "رجز", "مستفعلن مستفعلن مستفعلن"),
    ("rajaz", "رجز", "مفتعلن مفتعلن مفتعلن"),
    ("rajaz", "رجز", "مستفعلن مستفعلن فع"),
    ("rajaz", "رجز", "مستفعلن مستفعلن"),

    # بحر رمل
    ("ramal", "رمل", "فاعلاتن فاعلاتن فاعلاتن فاعلاتن"),
    ("ramal", "رمل", "فاعلاتن فاعلاتن فاعلاتن فاعلن"),
    ("ramal", "رمل", "فعلات فاعلاتن فعلات فاعلاتن"),
    ("ramal", "رمل", "فعلاتن فعلاتن فعلاتن فعلاتن"),
    ("ramal", "رمل", "فاعلات فاعلاتن فاعلات فاعلاتن"),
    ("ramal", "رمل", "فعلاتن فعلاتن فعلاتن فعلن"),
    ("ramal", "رمل", "فعلاتن فعلاتن فعلاتن فع"),
    ("ramal", "رمل", "فعلات فاعلاتن فعلات فاعلن"),
    ("ramal", "رمل", "فاعلاتن فاعلاتن فاعلاتن فع"),
    ("ramal", "رمل", "فاعلاتن فاعلاتن فاعلاتن"),
    ("ramal", "رمل", "فاعلاتن فاعلاتن فاعلن"),
    ("ramal", "رمل", "فعلاتن فعلاتن فعلن"),
    ("ramal", "رمل", "فعلاتن فعلاتن فعل"),

    # بحر منسرح
    ("munsareh", "منسرح", "مفتعلن فاعلن مفتعلن فاعلن"),
    ("munsareh", "منسرح", "مفتعلن فاعلات مفتعلن فع"),
    ("munsareh", "منسرح", "مفتعلن فاعلات مفتعلن"),
    ("munsareh", "منسرح", "مفتعلن فع مفتعلن فع"),
    ("munsareh", "منسرح", "مفتعلن فع مفتعلن فع مفتعلن فع مفتعلن فع"),

    # بحر مضارع
    ("mozare", "مضارع", "مفعول فاعلاتن مفعول فاعلاتن"),
    ("mozare", "مضارع", "مفعول فاعلات مفاعیل فاعلاتن"),
    ("mozare", "مضارع", "مفعول فاعلاتن مفعول فاعلن"),
    ("mozare", "مضارع", "مفعول فاعلات مفاعیل فاعلن"),
    ("mozare", "مضارع", "مفعول فاعلات مفاعیل فع"),
    ("mozare", "مضارع", "مفعول فاعلات مفاعیلن"),

    # بحر مقتضب
    ("moqtazab", "مقتضب", "فاعلات مفتعلن فاعلات مفتعلن"),
    ("moqtazab", "مقتضب", "فاعلن مفاعیلن فاعلن مفاعیلن"),

    # بحر مجتث
    ("mojtass", "مجتث", "مستفعلن فاعلاتن مستفعلن فاعلاتن"),
    ("mojtass", "مجتث", "مفاعلن فعلاتن مفاعلن فعلاتن"),
    ("mojtass", "مجتث", "مفاعلن فعلاتن مفاعلن فعلن"),
    ("mojtass", "مجتث", "مستفعلن فعلاتن مستفعلن فعلاتن"),

    # بحر سریع
    ("sari", "سریع", "مفتعلن مفتعلن فاعلن"),

    # بحر قریب
    ("qarib", "قریب", "مفعول مفاعیل فاعلاتن"),
    ("qarib", "قریب", "مفاعیل مفاعیل فاعلن"),
    ("qarib", "قریب", "مفعول مفاعیل فاعلن"),

    # بحر خفیف
    ("khafif", "خفیف", "فعلاتن مفاعلن فعلاتن مفاعلن"),
    ("khafif", "خفیف", "فاعلاتن مفاعلن فاعلاتن مفاعلن"),
    ("khafif", "خفیف", "فعلاتن مفاعلن فعلن"),
    ("khafif", "خفیف", "فعلاتن مفاعلن فعلاتن"),

    # بحر متقارب
    ("motaqarib", "متقارب", "فعولن فعولن فعولن فعولن"),
    ("motaqarib", "متقارب", "فعولن فعولن فعولن فعل"),
    ("motaqarib", "متقارب", "مستفعلن فع مستفعلن فع"),
    ("motaqarib", "متقارب", "مفاعلن فع مفاعلن فع"),
    ("motaqarib", "متقارب", "فعولن فعولن فعولن فعولن فعولن فعل"),
    ("motaqarib", "متقارب", "مفاعلن فع مفاعلن فع مفاعلن فع مفاعلن فع"),

    # بحر متدارک
    ("motadarak", "متدارک", "فاعلن فاعلن فاعلن فاعلن"),

    # بحر طویل
    ("tawil", "طویل", "فعولن مفاعیلن فعولن مفاعیلن"),
    ("tawil", "طویل", "فعولن مفاعلن فعولن مفاعلن"),

    # بحر مدید
    ("madid", "مدید", "فاعلاتن فاعلن فاعلاتن فاعلن"),
    ("madid", "مدید", "فعلاتن فعلن فعلاتن فعلن"),

    # بحر بسیط
    ("basit", "بسیط", "مستفعلن فعلن مستفعلن فعلن"),

    # بحر وافر
    ("vafer", "وافر", "مفاعلتن مفاعلتن مفاعلتن مفاعلتن"),

    # بحر کامل
    ("kamel", "کامل", "متفاعلن متفاعلن متفاعلن متفاعلن"),
    ("kamel", "کامل", "متفاعلن متفاعلن متفاعلن"),
    ("kamel", "کامل", "متفاعلن متفاعلن"),
    ("kamel", "کامل", "متفاعلاتن متفاعلاتن"),

    # اوزان نامتداول ثبت‌شده
    ("uncommon", "اوزان نامتداول", "مستفعلتن مستفعلتن"),
    ("uncommon", "اوزان نامتداول", "فاعلن فاعلاتن فاعلن فاعلاتن"),
    ("uncommon", "اوزان نامتداول", "مستفعلن فع مفاعلن فع"),
    ("uncommon", "اوزان نامتداول", "متفاعلتن متفاعلتن"),
    ("uncommon", "اوزان نامتداول", "متفاعلتن متفاعلتن متفاعلتن متفاعلتن"),
    ("uncommon", "اوزان نامتداول", "مفعول فاعلن مفعول فاعلن"),
    ("uncommon", "اوزان نامتداول", "فاعلات فع فاعلات فع"),
    ("uncommon", "اوزان نامتداول", "مفتعلن مفتعلن فع مفتعلن مفتعلن فع"),
    ("uncommon", "اوزان نامتداول", "مفتعلن فع مفتعلن مفتعلن فع مفتعلن فع"),
    ("uncommon", "اوزان نامتداول", "فاعلن مفعولن فاعلن مفعولن"),
    ("uncommon", "اوزان نامتداول", "فاعلات فع فاعلات فع فاعلات فع فاعلات فع"),
    ("uncommon", "اوزان نامتداول", "مفعولن فع مفعولن فع"),
    ("uncommon", "اوزان نامتداول", "مفاعلن مفعولن مفاعلن مفعولن"),
    ("uncommon", "اوزان نامتداول", "مفاعیل فعولن مفاعلن"),
    ("uncommon", "اوزان نامتداول", "مفتعلن فعولن مفتعلن فعولن"),
    ("uncommon", "اوزان نامتداول", "مستفعلن فعلاتن فع"),
    ("uncommon", "اوزان نامتداول", "فعلات مستفعل فع فعلات مستفعل فع"),
    ("uncommon", "اوزان نامتداول", "مفعول مفاعیل مفتعلن"),
    ("uncommon", "اوزان نامتداول", "مفاعلن فاعلن مفاعلن فاعلن"),
    ("uncommon", "اوزان نامتداول", "فعولن فعولن مفاعلن"),
    ("uncommon", "اوزان نامتداول", "مفعول فاعلات فعل"),
    ("uncommon", "اوزان نامتداول", "مفتعلن مفعولن مفتعلن مفعولن"),
    ("uncommon", "اوزان نامتداول", "مفتعلن فع مفاعلن فع"),
    ("uncommon", "اوزان نامتداول", "فعلات فعلن فعلات فعلن"),
]

METRES: list[dict[str, str]] = []
_seen: set[str] = set()
for category_id, category, pattern in _RAW_METRES:
    normalized = " ".join(pattern.split())
    if normalized in _seen:
        continue
    _seen.add(normalized)
    METRES.append({
        "id": f"{category_id}_{len(METRES) + 1:03d}",
        "category_id": category_id,
        "category": category,
        "pattern": normalized,
    })
METRE_BY_ID = {item["id"]: item for item in METRES}

# Session state is process-local. Run one worker for this demo; use Redis/DB
# if deploying multiple workers or multiple application instances.
_sessions: dict[str, dict] = {}
_sessions_lock = threading.Lock()

def normalize_aruz(text: str) -> str:
    if not isinstance(text, str):
        return ""
    value = unicodedata.normalize("NFKC", text)
    value = (value.replace("ي", "ی").replace("ى", "ی")
                  .replace("ك", "ک").replace("ۀ", "ه").replace("ة", "ه")
                  .replace("ـ", "").replace("\u200c", " "))
    value = re.sub(r"[\u064B-\u065F\u0670]", "", value)
    value = re.sub(r"[،,؛;:!؟?()\[\]{}«»\"']", " ", value)
    return re.sub(r"\s+", " ", value).strip()



# Individual rhythmic feet (arkan), not named metres or complete metre patterns.
# Includes the feet used in the pattern catalogue and common standalone forms.
_EXTRA_FEET = [
    "فعولن", "فعول", "مفاعیلن", "مفاعیل", "مفاعلن", "مفعولن", "مفعول",
    "فاعلاتن", "فاعلات", "فاعلن", "فعلاتن", "فعلات", "فعلن", "فعل",
    "مستفعلن", "مستفعل", "مستفعلتن", "مفتعلن", "متفاعلن", "متفاعلاتن",
    "مفاعلتن", "مفعولات", "فع", "متفاعلتن",
]
FEET: list[str] = []
_seen_feet: set[str] = set()
for _foot in _EXTRA_FEET + [foot for metre in METRES for foot in metre["pattern"].split()]:
    _foot = normalize_aruz(_foot)
    if _foot and _foot not in _seen_feet:
        _seen_feet.add(_foot)
        FEET.append(_foot)

def normalize_metre_pattern(text: str) -> str:
    """Keep the rhythmic feet and remove Ganjoor's parenthesized metre label."""
    if not isinstance(text, str):
        return ""
    text = re.sub(r"\([^)]*\)|（[^）]*）", " ", text)
    return normalize_aruz(text)


def tokens(text: str) -> tuple[str, ...]:
    normalized = normalize_metre_pattern(text)
    return tuple(normalized.split()) if normalized else ()

def clean_poem_text(value: str) -> str:
    if not isinstance(value, str): return ""
    value = html.unescape(value)
    value = re.sub(r"<\s*br\s*/?\s*>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]*>", " ", value)
    value = re.sub(r"[\u200b\u200c\u200d-\u200f\ufeff]", "", value)
    return re.sub(r"\s+", " ", value).strip()

def extract_ganjoor_path(poem_url: str) -> str:
    try:
        parsed = urlparse(poem_url)
    except (TypeError, ValueError):
        return ""
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or not (host == "ganjoor.net" or host.endswith(".ganjoor.net")):
        return ""
    path = parsed.path.strip("/")
    segments = path.split("/") if path else []
    if not segments or any(segment in ("", ".", "..") for segment in segments):
        return ""
    return "/".join(quote(segment, safe="-_") for segment in segments)


_metre_cache: dict[str, tuple[str, float]] = {}
_metre_cache_lock = threading.Lock()



# The only user-selectable feet, as requested in the original interface.
FOOT_PATTERNS = dict(ARKAN)
CHAHARGAH_CENTS = [0, 150, 400, 500, 700, 850, 1100]


def rtl(value: str) -> str:
    if arabic_reshaper and get_display:
        try: return get_display(arabic_reshaper.reshape(str(value)))
        except Exception: pass
    return str(value)


def get_official_metre(poem_url: str) -> str:
    path = extract_ganjoor_path(poem_url)
    if not path: return ''
    try:
        response = requests.get(f'{GANJOOR_DATA_BASE}/poets/{path}.json', timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
        metre = data.get('Metre') or data.get('metre') or data.get('Meter') or data.get('meter') or data.get('Behr') or data.get('behr') or {}
        if isinstance(metre, dict): raw = metre.get('Rhythm') or metre.get('rhythm') or metre.get('Name') or metre.get('name') or ''
        elif isinstance(metre, str): raw = metre
        else: raw = ''
        return normalize_metre_pattern(raw)
    except Exception:
        return ''


def similarity_percentage(selected: str, official: str) -> int:
    left, right = tokens(selected), tokens(official)
    if not left or not right: return 0
    previous = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        current = [i]
        for j, b in enumerate(right, 1):
            current.append(min(previous[j] + 1, current[j-1] + 1, previous[j-1] + (a != b)))
        previous = current
    return max(0, round((1 - previous[-1] / max(len(left), len(right))) * 100))


def fetch_random_beyt():
    last_error = 'بیتی دریافت نشد؛ اتصال اینترنت را بررسی کن.'
    for _ in range(3):
        try:
            response = requests.get(GANJOOR_BEYT_URL, timeout=TIMEOUT)
            response.raise_for_status()
            data = response.json()
            first, second, url = data.get('m1'), data.get('m2'), data.get('url') or ''
            if not isinstance(first, str) or not first.strip() or not isinstance(second, str) or not second.strip():
                continue
            official = get_official_metre(url)
            if official:
                return {'m1': clean_poem_text(first), 'm2': clean_poem_text(second),
                        'poet': str(data.get('poet') or 'نامشخص'), 'url': url, 'official': official}
        except Exception as exc:
            last_error = f'خطا در دریافت بیت: {exc}'
    raise RuntimeError(last_error)


def make_audio_file(events, kind: str, speed: str) -> Path:
    unit = {'آرام': .38, 'عادی': .285, 'تند': .20}.get(speed, .285)
    sr = 22050
    durations = [(unit if mark == '◡' else unit*2) for mark, _ in events]
    total = sum(durations) + max(0, len(events)-1)*unit*.05 + 1.0
    count = int(total*sr)
    samples = array('h', [0]) * count
    def add_tone(start, dur, freq, amp, decay=5.0, wave_type='sine'):
        begin = int(start*sr); end = min(count, begin+int(dur*sr))
        for ix in range(begin, end):
            t=(ix-begin)/sr
            env=min(1.0,t/.012)*math.exp(-decay*t)
            value=math.sin(2*math.pi*freq*t)
            samples[ix] += int(max(-1,min(1,value*amp*env))*26000)
    if kind == 'music':
        degree=4; at=.12
        # quiet low drone under the continuous fourgah melody
        add_tone(0,total-0.2,98,.10,decay=.18)
        add_tone(0,total-0.2,147,.045,decay=.16)
        for i,(mark,foot) in enumerate(events):
            if i:
                degree += (-1 if mark=='—' and i%3==1 else (2 if mark=='—' else 1))
                if degree>6: degree-=2
                if degree<0: degree+=2
            degree=max(0,min(6,degree))
            dur=durations[i]
            freq=196*2**(CHAHARGAH_CENTS[degree]/1200)
            add_tone(at,dur+.10,freq,.43,decay=1.7,wave_type='sine')
            add_tone(at,dur+.08,freq*2,.10,decay=2.8,wave_type='sine')
            at += dur + (unit*.2 if i<len(events)-1 and events[i+1][1]!=foot else 0)
    else:
        at=.08
        for i,(mark,foot) in enumerate(events):
            long=mark=='—'
            add_tone(at,.20 if long else .11,155 if long else 205,.8,decay=22,wave_type='sine')
            add_tone(at,.11,520 if long else 760,.38,decay=32,wave_type='sine')
            at += durations[i] + (unit*.22 if i<len(events)-1 and events[i+1][1]!=foot else 0)
    # prevent integer overflow and normalize
    peak=max(1,max(abs(x) for x in samples))
    if peak>30000:
        scale=30000/peak
        samples=array('h',(int(x*scale) for x in samples))
    out=Path(App.get_running_app().user_data_dir)/f'aruz_{kind}.wav'
    with wave.open(str(out),'wb') as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sr); wav.writeframes(samples.tobytes())
    return out


class AruzApp(App):
    def build(self):
        self.title='وزن‌یاب عروض'
        self.selected=[]; self.current=None; self.official=''; self.sounds=[]; self.speed='عادی'
        root=BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        self.status=Label(text=rtl('وزن‌یاب عروض | ارکان را انتخاب کن و وزن بیت را بساز'), size_hint_y=None, height=dp(52), font_size='18sp', halign='center')
        root.add_widget(self.status)
        sc=ScrollView(do_scroll_x=False)
        body=BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(9), padding=(0,0,0,dp(15)))
        body.bind(minimum_height=body.setter('height'))
        self.poem=Label(text=rtl('برای دریافت بیت، دکمهٔ «بیت جدید» را بزن.'), size_hint_y=None, height=dp(105), font_size='20sp', halign='center', valign='middle')
        self.poem.bind(size=lambda w,v:setattr(w,'text_size',(v[0]-dp(12),None)))
        body.add_widget(self.poem)
        self.poet=Label(text='',size_hint_y=None,height=dp(28),font_size='14sp')
        body.add_widget(self.poet)
        row=BoxLayout(size_hint_y=None,height=dp(48),spacing=dp(8))
        row.add_widget(self.btn('بیت جدید',self.load_beyt))
        row.add_widget(self.btn('پاک‌کردن ارکان',self.clear_feet))
        body.add_widget(row)
        body.add_widget(self.label('ارکان عروضی'))
        grid=GridLayout(cols=3, spacing=dp(6), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        for foot,pattern in ARKAN:
            b=Button(text=rtl(foot+'\n'+pattern),font_size='15sp',size_hint_y=None,height=dp(66),background_normal='',background_color=(.16,.29,.40,1))
            b.bind(on_release=lambda inst,f=foot:self.toggle_foot(f))
            grid.add_widget(b)
        body.add_widget(grid)
        body.add_widget(self.label('وزن انتخاب‌شده'))
        self.selection=Label(text=rtl('هنوز رکنی انتخاب نشده است.'),size_hint_y=None,height=dp(55),font_size='18sp')
        body.add_widget(self.selection)
        body.add_widget(self.btn('بررسی وزن',self.check_answer,height=52))
        self.result=Label(text='',size_hint_y=None,height=dp(50),font_size='17sp')
        body.add_widget(self.result)
        speedrow=BoxLayout(size_hint_y=None,height=dp(46),spacing=dp(6))
        for speed in ('آرام','عادی','تند'):
            speedrow.add_widget(self.btn(speed,lambda s=speed:self.set_speed(s)))
        body.add_widget(self.label('سرعت پخش'))
        body.add_widget(speedrow)
        self.weight_label=Label(text='',size_hint_y=None,height=dp(44),font_size='16sp')
        body.add_widget(self.weight_label)
        audio=BoxLayout(size_hint_y=None,height=dp(50),spacing=dp(8))
        audio.add_widget(self.btn('پخش چهارگاه',lambda:self.play_audio('music')))
        audio.add_widget(self.btn('پخش ضربه',lambda:self.play_audio('rhythm')))
        body.add_widget(audio)
        body.add_widget(self.btn('توقف صدا',self.stop_audio))
        self.audio_status=Label(text='',size_hint_y=None,height=dp(38),font_size='14sp')
        body.add_widget(self.audio_status)
        sc.add_widget(body); root.add_widget(sc)
        return root

    def label(self, text):
        return Label(text=rtl(text),size_hint_y=None,height=dp(35),font_size='18sp',bold=True)

    def btn(self,text,callback,height=46):
        b=Button(text=rtl(text),font_size='16sp',size_hint_y=None,height=dp(height),background_normal='',background_color=(.12,.38,.48,1))
        b.bind(on_release=lambda *_:callback())
        return b

    def set_status(self,text): self.status.text=rtl(text)
    def set_speed(self,s): self.speed=s; self.audio_status.text=rtl('سرعت پخش: '+s)
    def toggle_foot(self,foot):
        if foot in self.selected: self.selected.remove(foot)
        else: self.selected.append(foot)
        self.selection.text=rtl('   '.join(self.selected) if self.selected else 'هنوز رکنی انتخاب نشده است.')

    def clear_feet(self):
        self.selected=[]; self.selection.text=rtl('هنوز رکنی انتخاب نشده است.'); self.result.text=''

    def load_beyt(self):
        self.set_status('در حال دریافت بیت از گنجور…')
        threading.Thread(target=self._load_beyt_worker,daemon=True).start()

    def _load_beyt_worker(self):
        try: data=fetch_random_beyt()
        except Exception as e:
            Clock.schedule_once(lambda dt:self.set_status(str(e)),0); return
        def update(_):
            self.current=data; self.official=data['official']; self.clear_feet()
            self.poem.text=rtl(data['m1']+'\n'+data['m2'])
            self.poet.text=rtl('شاعر: '+data['poet'])
            self.weight_label.text=''; self.set_status('بیت آماده است؛ ارکان را انتخاب کن.')
        Clock.schedule_once(update,0)

    def check_answer(self):
        if not self.current:
            self.set_status('ابتدا یک بیت جدید دریافت کن.'); return
        if not self.selected:
            self.set_status('ابتدا دست‌کم یک رکن انتخاب کن.'); return
        selected=' '.join(self.selected)
        percent=similarity_percentage(selected,self.official)
        if percent==100:
            self.result.text=rtl('آفرین، درست حدس زدی!')
            self.weight_label.text=rtl('وزن درست: '+self.official)
        else:
            self.result.text=rtl(f'درصد مطابقت: {percent}٪')
            self.weight_label.text=rtl('وزن درست: '+self.official)

    def play_audio(self,kind):
        if not self.official:
            self.audio_status.text=rtl('ابتدا بیت را دریافت و وزن آن را بررسی کن.'); return
        events=[]
        for i,foot in enumerate(self.official.split()):
            pattern=FOOT_PATTERNS.get(foot)
            if pattern:
                events.extend((mark,i) for mark in pattern.split() if mark in ('◡','—'))
        if not events:
            self.audio_status.text=rtl('الگوی هجایی این وزن در فهرست موجود نیست.'); return
        self.stop_audio()
        self.audio_status.text=rtl('در حال آماده‌سازی صدا…')
        threading.Thread(target=self._make_and_play,args=(events,kind),daemon=True).start()

    def _make_and_play(self,events,kind):
        try: path=make_audio_file(events,kind,self.speed)
        except Exception as e:
            Clock.schedule_once(lambda dt:setattr(self.audio_status,'text',rtl('خطا در ساخت صدا: '+str(e))),0); return
        def play(_):
            sound=SoundLoader.load(str(path))
            if not sound:
                self.audio_status.text=rtl('پخش‌کنندهٔ صوت در این دستگاه آماده نیست.'); return
            self.sounds=[sound]; sound.play()
            self.audio_status.text=rtl('در حال پخش نغمهٔ چهارگاه…' if kind=='music' else 'در حال پخش ضربه‌ها…')
        Clock.schedule_once(play,0)

    def stop_audio(self):
        for sound in self.sounds:
            try: sound.stop()
            except Exception: pass
        self.sounds=[]
        if hasattr(self,'audio_status'): self.audio_status.text=rtl('پخش متوقف شد.')

    def on_pause(self):
        self.stop_audio(); return True


if __name__ == '__main__':
    AruzApp().run()
