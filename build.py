import json, base64, io, re, os, sys
D = 'data/'
db = {c['id']: c for c in json.load(open(D + 'cards_db.json'))}
u = json.load(open(D + 'me.json'))['userData'] if os.path.exists(D + 'me.json') and '--public' not in sys.argv else None
tm = {m['id']: m for m in json.load(open(D + 'tt_monster.json'))}
leaders, armed = {}, {}
for l in json.load(open(D + 'tt_leader.json')):
    for mid in l['monster']:
        leaders.setdefault(mid, []).append(l)
for a in json.load(open(D + 'tt_armed.json')):
    for mid in a.get('monster', []):
        armed.setdefault(mid, []).append(a)
ATTR = {1: '水', 2: '火', 3: '木', 4: '光', 5: '暗'}
RACE = {1: '人類', 2: '獸類', 3: '妖精類', 4: '龍類', 5: '神族', 8: '魔族', 10: '機械族'}
STYPE = {'normal': '', 'changed': '變身', 'refine': '昇華', 'recall': '回憶', 'combine': '合體', 'refine-changed': '昇華變身'}

def clean(s):
    s = re.sub(r'<br\s*/?>', '\n', s or '')
    s = re.sub(r'</?[a-zA-Z][^>]*>', '', s)
    return '\n'.join(x.strip() for x in s.strip().split('\n') if x.strip())

def tags(ts):
    out = []
    for t in ts or []:
        for n in (t if isinstance(t, list) else [t]):
            if isinstance(n, str) and n and n not in out:
                out.append(n)
    return out

SPECIAL = {'解鎖': ('鎖', '解除'), '防鎖': ('鎖', '防'), '防爆': ('自爆', '防'), '解除自爆': ('自爆', '解除'),
           '黑白還原': ('黑白', '解除'), '防黑白': ('黑白', '防'), '碎裂還原': ('碎裂', '解除'), '防碎裂': ('碎裂', '防')}
SELF = {'鎖', '疲憊', '休眠', '風壓', '麻痺', '沉默', '封脈', '拘束', '毒', '反饋', '觸電', '漆黑', '血量囚錮', '殞命輪迴', '自爆', '反擊', '黑白', '碎裂'}

def counter(tag):
    if tag in SPECIAL:
        key, verb = SPECIAL[tag]
    elif tag.endswith('處理'):
        key, verb = tag[:-2], '處理'
    else:
        mm = re.match(r'^(無視|解除|防)(.+)$', tag)
        if not mm:
            return None
        verb, key = mm.group(1), mm.group(2)
    if key.endswith('盾'):
        cat = '護盾'
    elif '地型' in key:
        cat = '地型'
    elif key in SELF:
        cat = '我方異常'
    elif verb == '處理' or re.search(r'符石|石牢|首消|炸彈|附加消除|紅綠燈|步數|移形換影', key):
        cat = '符石/轉珠限制'
    elif re.search(r'之氣|焚爆|脈流|印記|佑律|永生|減傷|零化|法印|重置|直傷|扣血|消耗|代價|減攻|回復顛倒|腐化', key):
        cat = '敵技/特殊'
    else:
        cat = '敵方狀態'
    return key, cat, verb

MARKS = {'除雷': '雷之氣', '消炎': '炎之氣', '淡化': '陽之氣', '淨化': '陰之氣'}
MARK_RE = re.compile(r'添加為「(除雷|消炎|淡化|淨化)印記」')
BOARD_RE = re.compile(r'(?:(?:移除|引爆)所有符石(?:\([^)除]*\))?掉落|所有符石轉化為)(?:固定版面符石\()?(?:首次|第\d次|所)?點選的(?P<rest>[^)。▋◆⓵⓶⓷IV]{0,25})|點選[^。▋◆]{0,20}將所有符石轉化為該種符石')
def full_board(n):
    for mm in BOARD_RE.finditer(n):
        rest = (mm.group('rest') or '').split('符石)')[0]
        if '以外' in rest or '、' in rest or '及心' in rest or '五屬' in rest:
            continue
        return True
    return False

def skills(mid):
    m = tm.get(mid, {})
    act = [{'n': s['name'], 'k': STYPE.get(s['type'], s['type']), 'c': s['charge'], 'num': s['num'],
            'd': clean(s['description']), 't': tags(s['tag'])} for s in m.get('skill', []) if s.get('name')]
    lead = [{'n': l['name'], 'd': clean(l['description']), 'ch': bool(l.get('changedSkill')),
             't': tags(x['name'] for x in l['tag'] if x)} for l in leaders.get(mid, [])]
    team = [{'d': clean(t['description']), 'act': clean(t['activate']), 't': tags(t['skill_tag'])}
            for t in m.get('teamSkill', []) if clean(t.get('description'))]
    arm = [{'n': a['name'], 'c': a['charge'], 's': [clean(x) for x in a['skill_description']],
            'w': [clean(x) for x in a['armed_description']], 't': tags(a['skill_tag'] + a['armed_tag'])}
           for a in armed.get(mid, [])]
    ctr = {}
    for src, items in (('主動', act), ('隊長', lead), ('隊伍', team), ('龍刻', arm)):
        for it in items:
            for t in it['t']:
                r = counter(t)
                if r:
                    e = ctr.setdefault(r[0], [r[0], r[1], [], []])
                    if r[2] not in e[2]: e[2].append(r[2])
                    if src not in e[3]: e[3].append(src)
                    if src == '隊伍' and r[0] not in it.setdefault('k', []): it['k'].append(r[0])
    def add(key, verb, src, it=None):
        e = ctr.setdefault(key, [key, counter('無視' + key)[1], [], []])
        if verb not in e[2]: e[2].append(verb)
        if src not in e[3]: e[3].append(src)
        if it is not None and key not in it.setdefault('k', []): it['k'].append(key)
    for src, texts in (('主動', [(None, x['d']) for x in act]), ('隊長', [(None, x['d']) for x in lead]), ('隊伍', [(x, x['d']) for x in team]),
                       ('龍刻', [(None, y) for x in arm for y in x['s'] + x['w']])):
        for it, d in texts:
            for mk in MARK_RE.findall(d):
                add(MARKS[mk], mk + '印記', src, it)
            n = re.sub(r'[\s⇒]+', '', d)
            if full_board(n):
                add('五屬焚爆', '全版轉屬', src, it)
    return act, lead, team, arm, m.get('monsterTag', []), list(ctr.values())

own = {}
for c in (u['cards'] if u else []):
    d = db.get(c['id'])
    if d and d['race'] in RACE and d['attribute'] in ATTR and not d['cannotCombat']:
        own[c['id']] = 1
icons = {}
for i in own:
    from PIL import Image
    im = Image.open(f'icons/{str(i).zfill(4)}.jpg').convert('RGB').resize((72, 72), Image.LANCZOS)
    bb = io.BytesIO(); im.save(bb, 'WEBP', quality=72)
    icons[i] = 'data:image/webp;base64,' + base64.b64encode(bb.getvalue()).decode()
RN = {v: k for k, v in RACE.items()}; AN = {v: k for k, v in ATTR.items()}
ALL = []
for mid, m in tm.items():
    if not m.get('name') or m.get('race') not in RN or m.get('attribute') not in AN:
        continue
    act, lead, team, arm, ser, ctr = skills(mid)
    d = db.get(mid, {})
    ALL.append({'id': mid, 'n': m['name'].strip(), 'en': d.get('enName', ''), 'a': AN[m['attribute']], 'r': RN[m['race']], 's': m['star'],
                'mlv': m.get('maxLevel') or d.get('maxLevel', 0), 'msk': m.get('maxSkill') or d.get('maxSkill', 0),
                'mrf': m.get('maxRefine') or d.get('maxRefine', 0), 'g': d.get('groupId', ''), 'ser': ser,
                'act': act, 'lead': lead, 'team': team, 'arm': arm, 'ctr': ctr})
NONCOMBAT = [c['id'] for c in db.values() if c['cannotCombat']]
profile = u and {'name': u['displayName'].strip(), 'uid': u['_id'], 'level': u['level'], 'updated': u['cardsUpdatedAt'][:10],
           'cards': [[c['id'], c['level'], c['skillLevel'], c.get('enhanceLevel', 0)] for c in u['cards']]}
DATAVER = json.load(open(D + 'version.json'))['monster'][:10] if os.path.exists(D + 'version.json') else '2026.12.01'
tpl = open('template.html', encoding='utf8').read()
def out(fn, embed, ic):
    data = ('const EMBED=' + json.dumps(embed, ensure_ascii=False, separators=(',', ':'))
        + ';const DATAVER=' + json.dumps(DATAVER) + ';const NONCOMBAT=' + json.dumps(NONCOMBAT, separators=(',', ':'))
        + ';const ALL=' + json.dumps(ALL, ensure_ascii=False, separators=(',', ':'))
        + ';const ICONS=' + json.dumps(ic, separators=(',', ':')) + ';')
    h = tpl.replace('/*DATA*/', data)
    open(fn, 'w', encoding='utf8').write(h)
    print(fn, len(h) // 1024, 'KB')
if profile:
    out('index.html', profile, icons)
out(sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'tos-team.html', None, {})
print(len(ALL), 'all', len(own), 'owned')
