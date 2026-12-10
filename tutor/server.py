#!/usr/bin/env python3
"""Local web tutor for the CS 4290 course files. Standard library only.

Run:    python3 server.py          then open http://127.0.0.1:4290
Check:  python3 server.py --check  (tests the parsers on all 16 lectures)

The page shows the lesson text, the checks and the problems exactly as the
course files have them. The `claude` program grades each answer against the
answer in the files. It gets no tools and no plugins.
"""
import glob, json, os, re, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', 'course'))
SLIDES = os.path.normpath(os.path.join(HERE, '..', 'Lecture Slides'))
EXAM_PDFS = os.path.normpath(os.path.join(HERE, '..', 'SampleExams', 'Exams'))
FIGS = os.path.join(HERE, 'figures')
STATE = os.path.join(HERE, 'state.json')
PORT = int(os.environ.get('PORT', 4290))
MODELS = ('sonnet', 'opus', 'haiku', 'fable')
LOCK = threading.Lock()
SLIDE_LOCK = threading.Lock()


# ---------- course files ----------

def one(pattern):
    files = glob.glob(os.path.join(COURSE, pattern))
    assert len(files) == 1, pattern
    return open(files[0], encoding='utf-8').read()


def lectures():
    return sorted(os.path.basename(f)[1:3] for f in glob.glob(os.path.join(COURSE, 'lessons', 'L*.md')))


def split(text, mark):
    """Split at lines that start with mark ('## ' or '### '). Returns (head, [(title, body)])."""
    parts = re.split(r'^%s(.*)\n' % re.escape(mark), text, flags=re.M)
    return parts[0], list(zip(parts[1::2], parts[2::2]))


def clean(body):
    return re.sub(r'(\n\s*---\s*)+$', '', body.strip())


CHECK = re.compile(r'^\*\*Check (\d+)\.\*\*[ \t]*', re.M)


# ---------- visuals: the instructor's slides and the figures of tutor/figures ----------

def cited(text):
    """Slide numbers that a text cites, for example [s6], [s3-s4] or [s11, s12]."""
    out = set()
    for c in re.findall(r'\[s[^\]]*\]', text):
        for a, b in re.findall(r's(\d+)(?:\s*-\s*s?(\d+))?', c):
            out.update(range(int(a), int(b or a) + 1))
    return sorted(out)


def step_key(title):
    """'2.4 Translation ...' -> '2.4'. 'Example A: ...' -> 'exA'. Other titles have no key."""
    m = re.match(r'(\d+\.\d+)\b|Example ([A-Z])\b', title)
    return m and (m[1] or 'ex' + m[2])


def figures(n):
    """{step key: [svg text]} from figures/NN-KEY.svg, figures/NN-KEYb.svg, ..."""
    out = {}
    for f in sorted(glob.glob(os.path.join(FIGS, n + '-*.svg'))):
        key = re.sub(r'^((?:\d+\.\d+|ex[A-Z]))[a-z]?$', r'\1', os.path.basename(f)[3:-4])
        out.setdefault(key, []).append(open(f, encoding='utf-8').read())
    return out


def slide_pdf(n):
    f = glob.glob(os.path.join(SLIDES, n + ' - *.pdf'))
    return f[0] if f else None


def slide(pdf, n, page):
    """One page of a PDF as JPEG bytes. Rendered with pdftoppm at the first request, then kept in .slides/."""
    out = os.path.join(HERE, '.slides', '%s-%d' % (n, page))
    with SLIDE_LOCK:
        if not os.path.exists(out + '.jpg'):
            os.makedirs(os.path.dirname(out), exist_ok=True)
            subprocess.run(['pdftoppm', '-jpeg', '-r', '110', '-f', str(page), '-l', str(page), '-singlefile',
                            pdf, out + '.tmp'], check=True, capture_output=True)
            os.replace(out + '.tmp.jpg', out + '.jpg')
    with open(out + '.jpg', 'rb') as f:
        return f.read()


def lesson(n):
    text = one('lessons/L%s-*.md' % n)
    head, secs = split(text, '## ')
    title, _, intro = head.partition('\n')
    blocks, answers = [('Start', intro)], {}
    nums = {int(x) for x in CHECK.findall(text)}   # check numbers can have gaps (thinned lessons)
    for stitle, body in secs:
        if stitle.startswith('6.'):          # answers to the checks
            last = 0
            for line in body.splitlines():
                m = re.match(r'(\d+)\. (.*)', line)
                if m and int(m[1]) in nums and int(m[1]) > last:
                    last = int(m[1])
                    answers[last] = m[2]
                elif last:
                    answers[last] += '\n' + line
        elif stitle.startswith('7.'):        # notes for the tutor: not for the student
            continue
        else:
            intro, subs = split(body, '### ')
            blocks.append((stitle, intro))
            blocks += subs
    steps = []
    for t, b in blocks:
        p = CHECK.split(b)
        md, checks = clean(p[0]), [{'n': int(a), 'q': clean(q)} for a, q in zip(p[1::2], p[2::2])]
        if md or checks:
            steps.append({'title': t.strip(), 'md': md, 'checks': checks})
    figs, has_slides = figures(n), bool(slide_pdf(n))
    for s in steps:
        s['slides'] = cited(s['title'] + s['md'] + ''.join(c['q'] for c in s['checks'])) if has_slides else []
        s['figs'] = figs.get(step_key(s['title']), [])
    return {'title': title.lstrip('# ').strip(), 'steps': steps,
            'answers': {k: clean(v) for k, v in answers.items()}, 'text': text}


ITEM = re.compile(r'([A-Z]\d+)\b\.? ?(?:\[(\d+) points?(?:, (\d+) minutes?)?\] ?)?(.*)')


def problems(n):
    head, parts = split(one('problems/P%s-*.md' % n), '## ')
    notes, items = clean(head.partition('\n')[2]), []
    for ptitle, body in parts:
        if ptitle.startswith('Part A'):
            p = re.split(r'^(A\d+)\. ', body, flags=re.M)
            for i, t in zip(p[1::2], p[2::2]):
                items.append({'id': i, 'title': '', 'points': None, 'minutes': None, 'md': clean(t), 'pre': clean(p[0])})
        elif ptitle.startswith('Part'):
            pre, subs = split(body, '### ')
            for t, b in subs:
                m = ITEM.match(t)
                if m:
                    items.append({'id': m[1], 'title': m[4], 'points': m[2] and int(m[2]),
                                  'minutes': m[3] and int(m[3]), 'md': clean(b), 'pre': clean(pre)})
        else:
            notes += '\n\n## %s\n%s' % (ptitle, clean(body))
    return {'notes': notes, 'items': items}


def solutions(n):
    _, parts = split(one('solutions/S%s-*.md' % n), '## ')
    out = {}
    for _, body in parts:
        p = re.split(r'^\*\*(A\d+)\.\*\*[ \t]*', body, flags=re.M)
        out.update((i, clean(t)) for i, t in zip(p[1::2], p[2::2]))
        for t, b in split(body, '### ')[1]:
            m = ITEM.match(t)
            if m:
                out[m[1]] = clean(b)
    return out


def plan():
    """Weight, tutor time and first-pass problems of each lecture, from the table in 00-START-HERE.md."""
    out = {}
    for line in open(os.path.join(COURSE, '00-START-HERE.md'), encoding='utf-8'):
        m = re.match(r'\| (\d+) [^|]*\| `L[^|]*\| ([^|]*)\| ([^|]*)\| [^|]*\| ([^|]*)\|', line)
        if m:
            out['%02d' % int(m[1])] = {'weight': m[2].strip(' *'), 'tutor': m[3].strip(),
                                       'first': re.findall(r'\b[BC]\d+\b', m[4])}
    return out


def toc():
    pl = plan()
    out = []
    for n in lectures():
        le = lesson(n)
        out.append({'n': n, 'title': le['title'].partition(' - ')[2] or le['title'],
                    'nchecks': len(le['answers']), 'problems': [i['id'] for i in problems(n)['items']],
                    **pl.get(n, {'weight': '', 'tutor': '', 'first': []})})
    return out


# id: (title, minutes, exam file or None, key file, '# ' section of the key file or None, PDF or None, note)
SAMPLE = 'exams/sample-exam-solutions.md'
MINE = 'Not an instructor exam. Claude made it in the format of the sample finals. Scripts checked the key.'
EXAMS = {
    'sf2': ('Sample Final 2 (instructor)', 120, None, SAMPLE, 'Sample Final 2', 'Sample_Final_2.pdf',
            "Instructor's exam. The key is the instructor's key, with its typing errors corrected."),
    'sf1': ('Sample Final 1 (instructor)', 60, None, SAMPLE, 'Sample Final 1', 'SampleFinal1.pdf',
            "Instructor's exam, 50 points. It has NO instructor key: the key is from Claude, and scripts checked the numbers."),
    'sm': ('Sample Midterm (instructor)', 80, None, SAMPLE, 'Sample Midterm', 'SampleMidterm.pdf',
           "Instructor's exam (lectures 1 to 10). The key is the instructor's handwritten key, typed."),
    'pfA': ('Practice Final A', 120, 'exams/practice-final-A.md', 'exams/practice-final-A-key.md', None, None, MINE),
    'pfB': ('Practice Final B', 120, 'exams/practice-final-B.md', 'exams/practice-final-B-key.md', None, None, MINE),
    'pfC': ('Practice Final C', 120, 'exams/practice-final-C.md', 'exams/practice-final-C-key.md', None, None, MINE),
    'pmA': ('Practice Midterm A', 80, 'exams/practice-midterm-A.md', 'exams/practice-midterm-A-key.md', None, None, MINE),
}
PROB = re.compile(r'Problem (\d+)\.? \[(\d+) points?\] ?(.*)')


def exam(x):
    title, minutes, src, keyf, sec, pdf, note = EXAMS[x]
    key = one(keyf)
    if sec:                                   # one file has the keys of the three instructor exams
        key = next(b for t, b in split(key, '# ')[1] if t.startswith(sec))
    keys = {int(m[1]): clean(b) for t, b in split(key, '## ')[1] for m in [PROB.match(t)] if m}
    text, pages = one(src) if src else '', 0
    probs = [{'n': int(m[1]), 'points': int(m[2]), 'title': m[3].strip(), 'md': clean(b) if src else ''}
             for t, b in split(text or key, '## ')[1] for m in [PROB.match(t)] if m]
    if pdf:
        f = os.path.join(EXAM_PDFS, pdf)
        text = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True, check=True).stdout
        pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', f], capture_output=True, text=True).stdout)[1])
    return {'title': title, 'minutes': minutes, 'note': note, 'pages': pages, 'problems': probs, 'keys': keys, 'text': text}


def qitem(key):
    """One item of the review queue. 'NN:ID' is a problem. 'x:ID' is an exam. 't:MINUTES:TEXT' is a task with no grading."""
    kind, _, rest = key.partition(':')
    if kind == 't':
        m, _, text = rest.partition(':')
        return {'key': key, 'kind': 't', 'title': text, 'min': int(m)}
    if kind == 'x':                           # time: the exam plus 5 minutes for each problem to type and grade it
        ex = exam(rest)
        return {'key': key, 'kind': 'x', 'exam': rest, 'title': ex['title'], 'nprob': len(ex['problems']),
                'min': ex['minutes'] + 5 * len(ex['problems'])}
    it = next(i for i in problems(kind)['items'] if i['id'] == rest)
    # time: the limit of the problem plus 30% to type the answer and read the grading
    return {'key': key, 'kind': 'p', 'lec': kind, 'id': rest, 'title': it['title'] or 'Quick question',
            'min': round((it['minutes'] or (2 if rest[0] == 'A' else 15)) * 1.3)}


def review():
    """The review queue of review.json: blocks of items, in the order that the student does them."""
    with open(os.path.join(HERE, 'review.json'), encoding='utf-8') as f:
        rv = json.load(f)
    for b in rv['blocks']:
        b['items'] = [qitem(k) for k in b['items']]
    return rv


def check():
    """Self-check: fails if a file does not have the structure that the parsers expect."""
    pl = plan()
    assert len(pl) == 16, 'plan table: %d rows' % len(pl)
    for n in lectures():
        le = lesson(n)
        in_steps = [c['n'] for s in le['steps'] for c in s['checks']]
        in_file = len(CHECK.findall(le['text']))
        assert in_steps == sorted(set(in_steps)) and len(in_steps) == in_file, (n, 'checks', in_steps, in_file)
        assert sorted(le['answers']) == in_steps, (n, 'answers', sorted(le['answers']))
        assert 'Notes for the tutor' not in ''.join(s['title'] + s['md'] for s in le['steps']), n
        ids, sol = [i['id'] for i in problems(n)['items']], solutions(n)
        assert ids and len(set(ids)) == len(ids), (n, ids)
        assert set(ids) == set(sol), (n, 'problems/solutions', set(ids) ^ set(sol))
        assert all(i['points'] for i in problems(n)['items'] if i['id'][0] == 'B'), (n, 'points')
        assert set(pl[n]['first']) <= set(ids), (n, pl[n]['first'])
        keys = {step_key(s['title']) for s in le['steps']}
        assert set(figures(n)) <= keys, (n, 'figure with no step', set(figures(n)) - keys)
        if slide_pdf(n):
            pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', slide_pdf(n)], capture_output=True, text=True).stdout)[1])
            used = [p for s in le['steps'] for p in s['slides']]
            assert all(1 <= p <= pages for p in used), (n, 'slide number', max(used), pages)
        print('L%s: %2d steps, %2d checks, %2d problems, first pass: %s'
              % (n, len(le['steps']), in_file, len(ids), ' '.join(pl[n]['first']) or '-'))
    for x in EXAMS:
        ex = exam(x)
        ns = [p['n'] for p in ex['problems']]
        assert ns and sorted(ex['keys']) == ns, (x, 'problems/keys', ns, sorted(ex['keys']))
        assert sum(p['points'] for p in ex['problems']) in (50, 100), (x, 'points')
        assert all(('Problem %d' % n) in ex['text'] for n in ns), (x, 'text')
        print('%s: %d problems, %d points, %d pages' % (x, len(ns), sum(p['points'] for p in ex['problems']), ex['pages']))
    rv = review()
    keys = [i['key'] for b in rv['blocks'] for i in b['items']]
    assert keys and len(set(keys)) == len(keys), 'review.json: an item is there two times'
    for i in (i for b in rv['blocks'] for i in b['items'] if i['kind'] == 'p'):
        assert i['id'] in solutions(i['lec']), i['key']
    print('all 16 lectures parse; review queue: %d items, %d min required, %d min optional' % (
        len(keys), sum(i['min'] for b in rv['blocks'] if not b.get('opt') for i in b['items']),
        sum(i['min'] for b in rv['blocks'] if b.get('opt') for i in b['items'])))


# ---------- state ----------

def load():
    try:
        with open(STATE, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {'sessions': {}, 'progress': {}}


def save(st):
    with open(STATE + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(st, f, indent=1)
    os.replace(STATE + '.tmp', STATE)


# ---------- tutor ----------

RULES = """You are the tutor of one student who prepares for the cumulative final exam of CS 4290 (Georgia Tech, Prof. Prvulovic).
The student works in a web page. The page shows the course text, the questions and the reference answers. You see the student's answers and questions.

Rules:
1. The course material below is the source of truth. Use the conventions for all timing, address, MESI and disk rules. Do not use rules from other textbooks.
2. Each reference answer that a message gives you is correct. A script checked the numbers. Grade against it. Do not replace its numbers with your own.
3. Accept an answer that has the same content in other words or in another correct form (for example 4096 for 4 KB). Do not accept a correct number with a wrong method.
4. When the student is wrong, find the exact step where the method goes wrong. Name the rule. Do not only repeat the reference answer.
5. Speak to the student as "you". Write short, plain sentences. Use plain Markdown (tables, code blocks). Do not use LaTeX.
6. For a free question, answer from the course material. If the material does not contain the answer, say so.
"""

LESSON_RULES = """
A message that starts with [CHECK n] contains a check question, its reference answer and the student's answer.
- Line 1 of your reply is exactly one of: CORRECT, PARTLY CORRECT, WRONG.
- Then explain in 1 to 6 sentences.
- If the answer is not CORRECT, end with one new short question of the same type with different, simple numbers. Solve it yourself first. Do not show its answer. Tell the student to answer it in the tutor pane on the right, not in the check box. The student answers it in the next message, and you grade that answer.
"""

PROBLEM_RULES = """
A message that starts with [PROBLEM id] contains an exam-style problem, its reference solution and the student's answer. The student wrote most of the work on paper and typed the results and the main steps.
- The student can use notes. The real exam permits a crib sheet with no size limit. Do not reduce the score for that.
- Grade each sub-part against the reference solution. Give partial credit for a correct method with an arithmetic error.
- For each sub-part with lost points, show the step where the method goes wrong.
- End your reply with one line `SCORE: x/N`, where N is the number of points that the message gives.
- If x is less than N, add one more line `CAUSE: a`, `CAUSE: b`, `CAUSE: c` or `CAUSE: d` for the main cause: (a) the student did not know the rule, (b) knew the rule but applied it wrongly, (c) arithmetic or hex error, (d) did not read the statement. Add 3 to 8 words after the letter.
"""


def build(body):
    """Returns (session key, system prompt, user prompt)."""
    mode, lec, kind = body['mode'], body['lec'], body['kind']
    assert mode in ('lesson', 'problems', 'exam') and kind in ('check', 'problem', 'chat')
    assert lec in (EXAMS if mode == 'exam' else lectures())
    conv = '\n<conventions>\n%s\n</conventions>\n' % one('01-CONVENTIONS.md')
    if mode == 'exam':
        ex = exam(lec)
        system = RULES + PROBLEM_RULES + conv + '\n<exam>\n%s\n</exam>\n' % ex['text']
        if kind == 'problem':
            it = next(p for p in ex['problems'] if p['n'] == int(body['id']))
            prompt = ('[PROBLEM %d] %s\nPoints: %d. Time used for the full exam: %d minutes (time limit %d minutes).\n\n'
                      'Problem: Problem %d of the exam in <exam>.\n\nReference solution:\n%s\n\nStudent\'s answer:\n%s'
                      % (it['n'], it['title'], it['points'], int(body.get('secs', 0)) // 60, ex['minutes'],
                         it['n'], ex['keys'][it['n']], body['answer']))
        else:
            prompt = str(body['text'])
        return '%s:%s' % (mode, lec), system, prompt
    if mode == 'lesson':
        le = lesson(lec)
        system = RULES + LESSON_RULES + conv + '\n<lesson>\n%s\n</lesson>\n' % le['text']
    else:
        system = RULES + PROBLEM_RULES + conv
    if kind == 'check':
        n = int(body['n'])
        q = next(c['q'] for s in le['steps'] for c in s['checks'] if c['n'] == n)
        prompt = ('[CHECK %d]\nQuestion:\n%s\n\nReference answer:\n%s\n\nStudent\'s answer:\n%s'
                  % (n, q, le['answers'][n], body['answer']))
    elif kind == 'problem':
        pr = problems(lec)
        it = next(i for i in pr['items'] if i['id'] == body['id'])
        pts = it['points'] or (1 if it['id'][0] == 'A' else 10)
        prompt = ('[PROBLEM %s] %s\nPoints: %d. Time used: %d minutes%s.\n\n%sProblem:\n%s\n\nReference solution:\n%s\n\nStudent\'s answer:\n%s'
                  % (it['id'], it['title'], pts, int(body.get('secs', 0)) // 60,
                     ' (time limit %d minutes)' % it['minutes'] if it['minutes'] else '',
                     'Notes that apply to this problem:\n%s\n\n' % it['pre'] if it['pre'] else '',
                     it['md'], solutions(lec)[it['id']], body['answer']))
    else:
        prompt = str(body['text'])
    return '%s:%s' % (mode, lec), system, prompt


def run_claude(prompt, sysfile, model, sid, emit):
    cmd = ['claude', '-p', '--safe-mode', '--strict-mcp-config', '--tools', '', '--model', model,
           '--system-prompt-file', sysfile, '--output-format', 'stream-json', '--verbose',
           '--include-partial-messages']
    if sid:
        cmd += ['--resume', sid]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            cwd=HERE, text=True, encoding='utf-8')
    out = {'text': '', 'sid': sid, 'error': None, 'limit': None}
    junk = ''
    try:
        proc.stdin.write(prompt)
        proc.stdin.close()
        for line in proc.stdout:
            try:
                e = json.loads(line)
            except ValueError:
                junk += line
                continue
            t = e.get('type')
            if t == 'stream_event':
                d = e['event'].get('delta', {})
                if d.get('type') == 'text_delta':
                    out['text'] += d['text']
                    emit({'t': d['text']})
            elif t == 'rate_limit_event':
                out['limit'] = e.get('rate_limit_info', {}).get('unifiedWindows', {}).get('five_hour', {}).get('utilization')
            elif t == 'result':
                out['sid'] = e.get('session_id') or sid
                if e.get('is_error'):
                    out['error'] = str(e.get('result') or e.get('subtype'))
    except OSError:          # the browser closed the connection
        proc.kill()
        raise
    code = proc.wait()
    if not out['error'] and not out['text']:      # an empty reply is an error (for example the usage limit)
        out['error'] = junk.strip()[:500] or 'claude gave no reply (exit code %d)' % code
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, obj, code=200, ctype='application/json'):
        data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        p = self.path.split('?')[0].strip('/').split('/')
        try:
            if p == ['']:
                with open(os.path.join(HERE, 'index.html'), 'rb') as f:
                    return self.reply(f.read(), ctype='text/html; charset=utf-8')
            if p == ['api', 'toc']:
                return self.reply(toc())
            if p == ['api', 'review']:
                return self.reply(review())
            if len(p) == 3 and p[0] == 'slide' and p[1] in lectures() and p[2].isdigit() and slide_pdf(p[1]):
                return self.reply(slide(slide_pdf(p[1]), p[1], int(p[2])), ctype='image/jpeg')
            if len(p) == 3 and p[0] == 'exampage' and EXAMS.get(p[1], [0] * 6)[5] and p[2].isdigit():
                return self.reply(slide(os.path.join(EXAM_PDFS, EXAMS[p[1]][5]), p[1], int(p[2])), ctype='image/jpeg')
            if len(p) == 2 and p[0] == 'exampdf' and EXAMS.get(p[1], [0] * 6)[5]:
                with open(os.path.join(EXAM_PDFS, EXAMS[p[1]][5]), 'rb') as f:
                    return self.reply(f.read(), ctype='application/pdf')
            if len(p) >= 3 and p[:2] == ['api', 'exam'] and p[2] in EXAMS:
                ex = exam(p[2])
                if len(p) == 4:
                    return self.reply({'md': ex['keys'][int(p[3])]})
                return self.reply({k: ex[k] for k in ('title', 'minutes', 'note', 'pages', 'problems')})
            if p == ['api', 'state']:
                st = load()
                return self.reply({'progress': st['progress'],
                                   'sessions': {k: {'log': v['log']} for k, v in st['sessions'].items()}})
            if len(p) >= 3 and p[0] == 'api' and p[2] in lectures():
                if p[1] == 'lesson':
                    le = lesson(p[2])
                    return self.reply({'title': le['title'], 'steps': le['steps']})
                if p[1] == 'problems':
                    return self.reply(problems(p[2]))
                if p[1] == 'answer':
                    return self.reply({'md': lesson(p[2])['answers'][int(p[3])]})
                if p[1] == 'solution':
                    return self.reply({'md': solutions(p[2])[p[3]]})
            self.reply({'error': 'not found'}, 404)
        except Exception as e:
            self.reply({'error': repr(e)}, 500)

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            if self.path == '/api/progress':
                with LOCK:
                    st = load()
                    st['progress'] = {**st['progress'], **body}     # a page with old code cannot delete new keys
                    save(st)
                return self.reply({'ok': True})
            if self.path == '/api/reset':
                with LOCK:
                    st = load()
                    st['sessions'].pop(body['key'], None)
                    save(st)
                return self.reply({'ok': True})
            if self.path == '/api/chat':
                return self.chat(body)
            self.reply({'error': 'not found'}, 404)
        except Exception as e:
            self.reply({'error': repr(e)}, 500)

    def chat(self, body):
        key, system, prompt = build(body)
        model = body.get('model') if body.get('model') in MODELS else MODELS[0]
        os.makedirs(os.path.join(HERE, '.sys'), exist_ok=True)
        sysfile = os.path.join(HERE, '.sys', key.replace(':', '-') + '.txt')
        with open(sysfile, 'w', encoding='utf-8') as f:
            f.write(system)
        self.send_response(200)
        self.send_header('Content-Type', 'application/x-ndjson')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()          # HTTP/1.0: no length, the stream ends when the connection closes

        def emit(obj):
            self.wfile.write(json.dumps(obj).encode() + b'\n')
            self.wfile.flush()

        sid = load()['sessions'].get(key, {}).get('sid')
        out = run_claude(prompt, sysfile, model, sid, emit)
        if out['error'] and sid and not out['text']:      # the old session is gone: start a new one
            out = run_claude(prompt, sysfile, model, None, emit)
        if out['error']:
            emit({'error': out['error']})
        with LOCK:
            st = load()
            s = st['sessions'].setdefault(key, {'sid': None, 'log': []})
            s['sid'] = out['sid']
            s['log'] += [{'role': 'you', 'text': str(body.get('display', prompt))},
                         {'role': 'tutor', 'text': out['text'] or '**Error:** %s' % out['error']}]
            save(st)
        emit({'done': True, 'limit': out['limit']})


if __name__ == '__main__':
    if '--check' in sys.argv:
        check()
    else:
        print('CS 4290 tutor: http://127.0.0.1:%d   (Ctrl+C stops it)' % PORT)
        ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
