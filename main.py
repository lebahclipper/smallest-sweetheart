import sys, os, json, re, glob

M = {'happy': 'yay', 'sad': 'sorry', 'tired': 'rest', 'anxious': 'breathe',
     'angry': 'vent', 'excited': 'thrilling', 'lonely': 'company', 'bored': 'game'}
T = ["tell me more.", "i'm all ears.", "go on, i'm listening.", "want to talk it through?"]
BAD = {'chatbot', 'assistant', 'stupid', 'idiot', 'dumb', 'pathetic', 'loser', 'whatever'}
W = re.compile(r'[^\W_]+')

def ws(s):
    return W.findall(s)

def nm(w):
    return w[0].isupper() and w != 'I'

def solve(c):
    name = c['name']; mw = M[c['mood']]; hist = c.get('history', []); msg = c['message']
    mset = {w.lower() for w in ws(msg) if len(w) >= 3}
    rec = []; seen = set(); last = None
    for ln in hist:
        if ln.startswith('user: '):
            t = ln[6:]
            if {w.lower() for w in ws(t) if len(w) >= 3} & mset:
                for w in ws(t):
                    if nm(w) and w not in seen:
                        seen.add(w); rec.append(w)
        elif ln.startswith('companion: '):
            last = ln[11:]
    mn = []; ms = set()
    for w in ws(msg):
        if nm(w) and w not in ms:
            ms.add(w); mn.append(w)
    echo = ''; best = 0
    for w in ws(msg):
        if (len(w) >= 3 and w[0].islower() and w.lower() not in BAD
                and any(ch.isalpha() for ch in w) and len(w) > best):
            best = len(w); echo = w
    tail = 'tell me more about the ' + echo + '.' if echo else T[sum(map(ord, msg)) % len(T)]
    head = name + ', ' + mw + '! '
    seg = ', '.join(rec) + '? ' if rec else ''
    rep = head + seg + tail
    if len(rep) > 400:
        rep = head + seg
    if last is not None and [w.lower() for w in ws(rep)] == [w.lower() for w in ws(last)]:
        rep = rep + ' once more.' if len(rep) <= 389 else head + T[(sum(map(ord, msg)) + 1) % len(T)]
    return {'reply': rep[:400], 'remember': ['met ' + n for n in mn[:10]]}

def cases():
    a = sys.argv[1:]
    if a:
        p = a[0]
        if os.path.isfile(p):
            b = os.path.basename(p)
            i = b[:-3] if b.endswith('.in') else b
            return [(p, '/output/' + i + '.out')]
        for cand in ('/input/' + p + '.in', p + '.in', '/input/' + p):
            if os.path.isfile(cand):
                b = os.path.basename(cand)
                i = b[:-3] if b.endswith('.in') else b
                return [(cand, '/output/' + i + '.out')]
        ins = sorted(glob.glob('/input/*.in'))
        return [(x, '/output/' + os.path.basename(x)[:-3] + '.out') for x in ins]
    ins = sorted(glob.glob('/input/*.in'))
    return [(x, '/output/' + os.path.basename(x)[:-3] + '.out') for x in ins]

def main():
    cs = cases()
    if cs:
        os.makedirs('/output', exist_ok=True)
        for inp, outp in cs:
            with open(inp, encoding='utf-8') as f:
                ans = solve(json.load(f))
            with open(outp, 'w', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps(ans) + '\n')
    else:
        line = sys.stdin.readline()
        if line.strip():
            sys.stdout.write(json.dumps(solve(json.loads(line))) + '\n')

main()
