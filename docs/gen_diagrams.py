"""docs/img/*.svg 를 만든다. README.md 와 docs/index.html 이 같은 그림을 쓴다.

실행: python3 docs/gen_diagrams.py docs/img
"""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONT = "'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic','Nanum Gothic',sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
INK, MUTED, LINE = "#1B2230", "#5B6578", "#CBD3DE"
CONN, CONN_SOFT = "#2D6CDF", "#E3ECFB"
REDIS, REDIS_SOFT = "#C42B3F", "#FBE7EA"
PANEL = "#F7F9FB"


def svg(name, w, h, label, body):
    doc = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}" font-family="{FONT}">
<title>{label}</title>
<style>
text {{ fill: {INK}; }}
.m {{ fill: {MUTED}; }}
.r {{ fill: {REDIS}; }}
.b {{ fill: {CONN}; }}
.w {{ fill: #FFFFFF; }}
.code {{ font-family: {MONO}; }}
.halo {{ paint-order: stroke; stroke: #FFFFFF; stroke-width: 6px; stroke-linejoin: round; }}
.halo-panel {{ paint-order: stroke; stroke: {PANEL}; stroke-width: 6px; stroke-linejoin: round; }}
</style>
<defs>
{marker("a-ink", INK)}
{marker("a-muted", MUTED)}
{marker("a-red", REDIS)}
{marker("a-blue", CONN)}
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="#FFFFFF" stroke="#E2E7EE"/>
{body}
</svg>
'''
    with open(os.path.join(OUT, name), "w") as f:
        f.write(doc)


def marker(mid, color):
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker>')


def text(x, y, s, size=15, weight=400, anchor="start", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{c}{extra}>{s}</text>'


STYLES = {
    "plain": ("#FFFFFF", LINE, ""),
    "conn": (CONN_SOFT, CONN, ""),
    "redis": (REDIS_SOFT, REDIS, ""),
    "ghost": (PANEL, REDIS, ' stroke-dasharray="5 4"'),
}


def box(x, y, w, h, title, sub=None, kind="plain", title_size=15, sub_cls="m", sub_code=False):
    fill, stroke, dash = STYLES[kind]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>']
    cx = x + w / 2
    if sub:
        out.append(text(cx, y + h / 2 - 3, title, title_size, 700, "middle"))
        cls = sub_cls + (" code" if sub_code else "")
        out.append(text(cx, y + h / 2 + 17, sub, 12.5, 400, "middle", cls))
    else:
        out.append(text(cx, y + h / 2 + 5, title, title_size, 700, "middle"))
    return "\n".join(out)


def arrow(d, color="a-muted", stroke=MUTED, width=1.5, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}"{da} marker-end="url(#{color})"/>'


# 1. 첫 화면: 접속·해제가 몇 건이든 Redis 쓰기는 1초에 한 번
def hero():
    seconds = [(30, 10, 120), (25, 25, 120), (12, 30, 102), (40, 22, 120)]
    left, right, axis = 130, 975, 290
    span = (right - left) / len(seconds)
    seed = [7]

    def rnd():
        seed[0] = (seed[0] * 16807) % 2147483647
        return seed[0] / 2147483647

    body = [
        text(40, 76, "접속이 몇 번이든, Redis에는 1초에 한 번", 40, 900),
        text(40, 112, "접속·해제는 메모리에만 적고, Redis에는 1초마다 인스턴스의 현재 인원만 씁니다.", 17, 400, cls="m"),
        f'<circle cx="46" cy="147" r="4.5" fill="{CONN}"/>', text(58, 152, "접속", 14, cls="m"),
        f'<circle cx="110" cy="147" r="4.2" fill="#FFFFFF" stroke="{CONN}" stroke-width="1.6"/>', text(122, 152, "해제", 14, cls="m"),
        f'<rect x="172" y="141" width="12" height="12" rx="3" fill="{REDIS}"/>', text(192, 152, "Redis 쓰기", 14, cls="m"),
        text(1000, 152, "4초 동안 접속·해제 194건, Redis 쓰기 4번", 14, 700, "end"),
        text(40, 234, "접속 · 해제", 14, cls="m"),
        text(40, 351, "Redis", 14, cls="m"),
        f'<line x1="{left}" y1="{axis}" x2="{right}" y2="{axis}" stroke="{INK}" stroke-width="1.5"/>',
    ]
    for i in range(len(seconds) + 1):
        x = left + span * i
        body.append(f'<line x1="{x:.1f}" y1="{axis - 6}" x2="{x:.1f}" y2="{axis + 6}" stroke="{INK}" stroke-width="1.5"/>')
        body.append(text(f"{x:.1f}", axis + 24, f"{i}초", 12, anchor="middle", cls="m"))
    for i, (connected, disconnected, count) in enumerate(seconds):
        for is_connected in [True] * connected + [False] * disconnected:
            x = left + span * i + 10 + rnd() * (span - 20)
            y = 186 + rnd() * 84
            if is_connected:
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{CONN}"/>')
            else:
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#FFFFFF" stroke="{CONN}" stroke-width="1.6"/>')
        x = left + span * (i + 1)
        body.append(f'<line x1="{x:.1f}" y1="{axis + 30}" x2="{x:.1f}" y2="332" stroke="{REDIS}" stroke-width="1.5" stroke-dasharray="3 3"/>')
        body.append(f'<rect x="{x - 52:.1f}" y="334" width="104" height="28" rx="6" fill="{REDIS}"/>')
        body.append(text(f"{x:.1f}", 353, f"{count}명 기록", 13, 700, "middle", "w"))
    svg("hero.svg", 1040, 384, "접속이 몇 번이든 Redis에는 1초에 한 번: 4초 동안 접속과 해제 194건이 들어와도 Redis 쓰기는 1초마다 현재 인원을 한 번씩, 모두 4번", "\n".join(body))


# 2. 한눈에 보는 흐름
def flow():
    items = [
        ("접속 / 해제", "WebSocket, SSE", "conn"),
        ("현재 접속 목록", "메모리에만 기록", "plain"),
        ("1초마다 기록", "내 인원 그대로", "plain"),
        ("Redis 해시", "인스턴스별 인원", "redis"),
        ("합계", "모든 인스턴스 더하기", "plain"),
        ("현재 인원 전송", "접속한 모두에게", "conn"),
    ]
    w, gap, x0, y, h = 146, 24, 25, 46, 70
    body = []
    for i, (title, sub, kind) in enumerate(items):
        x = x0 + i * (w + gap)
        body.append(box(x, y, w, h, title, sub, kind))
        if i < len(items) - 1:
            color = ("a-red", REDIS) if i == 2 else ("a-muted", MUTED)
            body.append(arrow(f"M{x + w + 2} {y + h / 2} H{x + w + gap - 2}", color[0], color[1]))
    cx = lambda i: x0 + i * (w + gap) + w / 2
    body += [
        text(cx(1), 146, "Redis 호출 없음", 13, anchor="middle", cls="m"),
        text(cx(2), 146, "1초에 1번", 13, 700, "middle", "r"),
        text(cx(3), 146, "5초 안에 다시 안 쓰면", 13, anchor="middle", cls="m"),
        text(cx(3), 164, "자동 삭제", 13, anchor="middle", cls="m"),
        text(cx(4), 146, "HVALS 한 번", 13, anchor="middle", cls="m"),
    ]
    svg("flow.svg", 1040, 186, "접속과 해제는 메모리의 현재 접속 목록에만 기록하고, 1초마다 인스턴스의 현재 인원을 Redis 해시에 5초 만료로 쓴 뒤, 모든 인스턴스의 합계를 접속한 모두에게 보내는 흐름", "\n".join(body))


# 3. 1초 주기 순서
def sequence():
    xs = {"client": 90, "router": 300, "scheduler": 510, "consumer": 720, "redis": 930}
    body = [
        f'<rect x="190" y="166" width="830" height="306" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-dasharray="5 4"/>',
        f'<rect x="190" y="166" width="78" height="26" rx="8" fill="{INK}"/>',
        text(229, 184, "1초마다", 13, 500, "middle", "w"),
        text(282, 184, "실패하면 로그만 남기고 다음 주기에 다시", 13, cls="m"),
    ]
    for key, x in xs.items():
        body.append(f'<line x1="{x}" y1="60" x2="{x}" y2="586" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    heads = [("client", "접속자", "conn"), ("router", "라우터", "plain"), ("scheduler", "스케줄러", "plain"),
             ("consumer", "이벤트 컨슈머", "plain"), ("redis", "Redis", "redis")]
    for key, label, kind in heads:
        body.append(box(xs[key] - 70, 16, 140, 44, label, kind=kind))

    def msg(y, a, b, label, color="ink", sub=None, label_cls="", weight=400):
        marker_id, stroke = {"ink": ("a-ink", INK), "red": ("a-red", REDIS), "blue": ("a-blue", CONN)}[color]
        x1, x2 = xs[a], xs[b]
        end = x2 - 4 if x2 > x1 else x2 + 4
        out = [arrow(f"M{x1} {y} H{end}", marker_id, stroke)]
        mid = (x1 + x2) / 2
        halo = "halo-panel" if 166 < y < 472 else "halo"
        out.append(text(mid, y - 8, label, 14, weight, "middle", f"{label_cls} {halo}".strip()))
        if sub:
            out.append(text(mid, y + 20, sub, 12.5, anchor="middle", cls=f"m {halo}"))
        return "\n".join(out)

    def self_msg(y, who, label):
        x = xs[who]
        return "\n".join([
            arrow(f"M{x} {y} h34 v18 h-30", "a-ink", INK),
            text(x + 42, y + 15, label, 14, cls="halo-panel" if 166 < y < 472 else "halo"),
        ])

    body += [
        msg(100, "client", "router", "접속", "blue"),
        self_msg(124, "router", "현재 접속 목록에 추가"),
        self_msg(210, "scheduler", "내 인원 = WebSocket + SSE 연결 수"),
        msg(266, "scheduler", "redis", "내 필드에 내 인원 쓰기, 5초 TTL", "red", "HSET + HEXPIRE 를 Lua 스크립트 한 번으로", "r", 500),
        msg(320, "scheduler", "consumer", "이벤트 발행"),
        msg(362, "consumer", "redis", "HVALS 로 합계"),
        msg(404, "consumer", "router", "연결마다 최신 합계 하나만 보관"),
        msg(446, "router", "client", "concurrentUserCount: N", "blue"),
        msg(526, "client", "router", "접속 종료", "blue"),
        self_msg(550, "router", "현재 접속 목록에서 제거"),
    ]
    svg("sequence.svg", 1040, 600, "접속, 1초 주기의 기록과 합계 전송, 접속 종료까지의 순서", "\n".join(body))


# 4. 인스턴스별 현재 인원 + 5초 TTL
def instances():
    rows = [("서버 A", "120", "5초", 118), ("서버 B", "80", "5초", 174), ("서버 C", "50", "만료 → 삭제", 230)]
    body = [
        text(330, 44, "concurrent_user:instances", 15, 700, extra=' class="code"'),
        text(568, 44, "Redis 해시", 13, cls="m"),
        f'<rect x="330" y="56" width="340" height="202" rx="8" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>',
        f'<rect x="330.75" y="202" width="338.5" height="55.25" fill="{REDIS_SOFT}"/>',
        f'<line x1="330" y1="90" x2="670" y2="90" stroke="{INK}" stroke-width="1.5"/>',
        f'<line x1="330" y1="146" x2="670" y2="146" stroke="{LINE}"/>',
        f'<line x1="330" y1="202" x2="670" y2="202" stroke="{LINE}"/>',
        text(350, 78, "필드", 13, 500, cls="m"), text(500, 78, "인원", 13, 500, cls="m"), text(570, 78, "만료까지", 13, 500, cls="m"),
    ]
    for name, count, ttl, cy in rows:
        crashed = name == "서버 C"
        body.append(box(40, cy - 26, 170, 52, name, "강제 종료" if crashed else f"접속 {count}명",
                        "ghost" if crashed else "plain", sub_cls="r" if crashed else "m"))
        body.append(text(350, cy + 5, name, 15, 500))
        body.append(text(500, cy + 5, count, 15, 700, cls="r" if crashed else ""))
        body.append(text(570, cy + 5, ttl, 14, 700 if crashed else 400, cls="r" if crashed else "m"))
        if crashed:
            body.append(arrow(f"M212 {cy} H326", "a-muted", LINE, dash=True))
            body.append(text(270, cy - 9, "기록 멈춤", 12.5, 700, "middle", "r"))
        else:
            body.append(arrow(f"M212 {cy} H326", "a-ink", INK))
            body.append(text(270, cy - 9, "1초마다 다시 씀", 12.5, anchor="middle", cls="m"))
    body += [
        arrow("M672 118 C 712 118, 712 112, 756 112", "a-ink", INK),
        text(714, 104, "HVALS 합", 12.5, anchor="middle", cls="m"),
        f'<rect x="760" y="72" width="240" height="80" rx="10" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>',
        text(880, 100, "지금 합계", 13, anchor="middle", cls="m"),
        text(880, 136, "250명", 28, 900, "middle"),
        arrow("M880 154 V 194", "a-red", REDIS),
        text(868, 180, "서버 C 필드가 5초 뒤 만료", 12.5, 500, "end", "r"),
        f'<rect x="760" y="198" width="240" height="80" rx="10" fill="{CONN_SOFT}" stroke="{CONN}" stroke-width="1.5"/>',
        text(880, 226, "5초 뒤 합계", 13, anchor="middle", cls="m"),
        text(880, 262, "200명", 28, 900, "middle", "b"),
    ]
    svg("instances.svg", 1040, 300, "인스턴스마다 Redis 해시의 자기 필드에 현재 인원을 1초마다 다시 쓰고, 강제 종료된 서버 C의 필드는 5초 뒤 만료되어 합계가 250명에서 200명으로 바로잡히는 그림", "\n".join(body))


# 5. Redis 부하 비교
def load():
    body = [
        text(30, 36, "연결마다 INCR / DECR", 17, 700),
        text(560, 36, "1초에 한 번 현재 인원 기록", 17, 700),
        f'<line x1="520" y1="22" x2="520" y2="252" stroke="{LINE}"/>',
    ]
    servers = [(70, "서버 1"), (140, "서버 2"), (216, "서버 100")]
    for offset, redis_x in ((0, 370), (540, 910)):
        for y, label in servers:
            body.append(f'<rect x="{30 + offset}" y="{y - 20}" width="110" height="40" rx="8" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>')
            body.append(text(85 + offset, y + 5, label, 14, 500, "middle"))
        body.append(text(85 + offset, 186, "⋮", 14, anchor="middle", cls="m"))
        body.append(f'<rect x="{redis_x}" y="113" width="110" height="54" rx="10" fill="{REDIS_SOFT}" stroke="{REDIS}" stroke-width="1.5"/>')
        body.append(text(redis_x + 55, 145, "Redis", 15, 700, "middle"))
    for y, _ in servers:
        for n in range(9):
            sy = y - 14 + n * 3.5
            ey = 123 + n * 4.2
            body.append(f'<path d="M140 {sy:.1f} C 255 {sy:.1f}, 255 {ey:.1f}, 368 {ey:.1f}" fill="none" stroke="{REDIS}" stroke-width="1" opacity="0.55"/>')
        body.append(f'<path d="M680 {y} C 795 {y}, 795 140, 908 140" fill="none" stroke="{REDIS}" stroke-width="1.8"/>')
    body += [
        text(425, 200, "초당 2,000,000회", 16, 900, "middle", "r"),
        text(425, 222, "접속·해제 100만 TPS", 12.5, anchor="middle", cls="m"),
        text(965, 200, "초당 100회", 16, 900, "middle", "r"),
        text(965, 222, "서버 100대 × 1초 1번", 12.5, anchor="middle", cls="m"),
    ]
    svg("load.svg", 1040, 268, "연결마다 호출하면 초당 200만 번의 명령이 Redis 하나로 몰리고, 1초에 한 번 현재 인원을 기록하면 서버 100대 기준 초당 100번이라는 비교", "\n".join(body))


# 6. 종료
def shutdown():
    rows = [
        ("정상 종료", 70, [("종료 신호", "ApplicationStopPreparing", "plain", True), ("스케줄러 정지", "지운 필드를 다시 안 쓰게", "plain", False),
                       ("내 필드 삭제", "HDEL", "redis", True), ("합계에서 바로 빠짐", None, "conn", False)]),
        ("강제 종료", 170, [("강제 종료", "kill -9, 장애", "ghost", False), ("기록 멈춤", "TTL 갱신 없음", "plain", False),
                       ("필드 만료", "5초 뒤", "redis", False), ("5초 안에 합계에서 빠짐", None, "conn", False)]),
    ]
    body = []
    w, gap, x0, h = 190, 30, 170, 60
    for label, cy, steps in rows:
        body.append(text(40, cy + 5, label, 16, 700))
        for i, (title, sub, kind, code) in enumerate(steps):
            x = x0 + i * (w + gap)
            body.append(box(x, cy - h / 2, w, h, title, sub, kind, sub_code=code))
            if i < len(steps) - 1:
                body.append(arrow(f"M{x + w + 2} {cy} H{x + w + gap - 2}"))
    body.append(f'<line x1="40" y1="120" x2="1000" y2="120" stroke="{LINE}" stroke-dasharray="4 4"/>')
    svg("shutdown.svg", 1040, 220, "정상 종료 시에는 스케줄러를 멈추고 자기 필드를 지워 합계에서 바로 빠지고, 강제 종료 시에는 기록이 멈춘 뒤 5초 뒤 필드가 만료되어 합계에서 빠지는 그림", "\n".join(body))


# 7. API
def api():
    rows = [
        ("GET", "/", [("받음", "healthy", "헬스 체크")]),
        ("WS", "/ws", [("받음", "concurrentUserCount: N", "1초마다"), ("보냄", "bye", "정상 종료 코드로 닫힘")]),
        ("SSE", "/events", [("받음", "data: concurrentUserCount: N", "1초마다"), ("받음", "data: heartbeat", "15초마다")]),
    ]
    body = []
    y = 24
    for method, path, lines in rows:
        h = 34 * len(lines) + 16
        body.append(f'<rect x="30" y="{y}" width="200" height="{h}" rx="10" fill="{CONN_SOFT}" stroke="{CONN}" stroke-width="1.5"/>')
        body.append(text(50, y + h / 2 + 5, method, 15, 900, cls="b"))
        body.append(text(100, y + h / 2 + 5, path, 15, 700, extra=' class="code"'))
        body.append(arrow(f"M232 {y + h / 2} H274"))
        for i, (direction, message, note) in enumerate(lines):
            ly = y + 8 + i * 34
            incoming = direction == "받음"
            body.append(f'<rect x="280" y="{ly}" width="48" height="26" rx="6" fill="{CONN if incoming else "#FFFFFF"}" stroke="{CONN if incoming else LINE}" stroke-width="1.5"/>')
            body.append(text(304, ly + 18, direction, 12.5, 700, "middle", "w" if incoming else "m"))
            body.append(text(342, ly + 18, message, 14, 500, extra=' class="code"'))
            body.append(text(1000, ly + 18, note, 13, anchor="end", cls="m"))
        y += h + 14
    svg("api.svg", 1040, y + 10, "API: GET / 헬스 체크, WS /ws 는 1초마다 접속자 수를 받고 bye 를 보내면 닫힘, SSE /events 는 1초마다 접속자 수와 15초마다 heartbeat 를 받음", "\n".join(body))


# 8. 알아둘 점
def limits():
    cards = [("최대 1초 지연", "기록과 전송 모두 1초 주기"), ("강제 종료 몫은 최대 5초", "TTL 이 지나야 합계에서 빠짐"),
             ("Redis 7.4 이상", "필드별 만료(HEXPIRE) 사용")]
    body = []
    for i, (title, sub) in enumerate(cards):
        x = 24 + i * 339
        body.append(box(x, 22, 314, 72, title, sub))
    svg("limits.svg", 1040, 116, "알아둘 점: 최대 1초 지연, 강제 종료된 인스턴스 몫은 최대 5초 남음, Redis 7.4 이상 필요", "\n".join(body))


hero()
flow()
sequence()
instances()
load()
shutdown()
api()
limits()
print("written:", sorted(os.listdir(OUT)))
