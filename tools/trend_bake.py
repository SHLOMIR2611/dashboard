"""גרף "הדרכות שבוצעו לפי חודש" במסך UPCOMING: const TRAINING_TREND + const TRAINING_BY_SUBJECT, מקובץ הכשירויות של Datwise.
שימוש: python3 tools/trend_bake.py <index.html> <comp.xlsx> "DD/MM/YYYY"      (tools/dw_bake.py מריץ אותו לבד בסוף כל עדכון)
כשכשירות מתחדשת הביצוע הקודם נעלם מהייצוא, ולכן לכל חודש נשמר המקור (הקיים ב-index.html או הייצוא החדש) שיש בו יותר ביצועים.
נספרים עובדים פעילים, רשומה עם תאריך ביצוע שאינה "נכשל/ה"."""
import json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vp_bake import rd, D, active


def count(comp, ref):
    """{חודש: Counter((קטגוריה, נושא))}"""
    M = defaultdict(Counter)
    for r in active(rd(comp)):
        d = D(r['תאריך'])
        if d and d <= ref and r['סטטוס משתתף'] not in ('נכשל/ה', 'לא קיימת'): M[d.strftime('%Y/%m')][r['קטגוריה'], r['נושא']] += 1
    return M


def merge(T, S, M):
    """מעדכן במקום את T (חודשי + לפי קטגוריה) ואת S (לפי נושא). מחזיר את החודשים שהוחלפו."""
    ch = []
    for m, c in sorted(M.items()):
        n = sum(c.values())
        if n <= T['monthly'].get(m, 0): continue
        ch.append((m, T['monthly'].get(m, 0), n)); T['monthly'][m] = n
        for X in (T['by_category'], S):
            for k in X: X[k].pop(m, None)
        for (cat, subj), v in c.items():
            for X, k in ((T['by_category'], cat), (S, subj)):
                X.setdefault(k, {}); X[k][m] = X[k].get(m, 0) + v
    for X in (T['by_category'], S):
        for k in [k for k in X if not X[k]]: del X[k]
    T['monthly'] = dict(sorted(T['monthly'].items()))
    return ch


if __name__ == '__main__':
    P, COMP, DATE = sys.argv[1:4]
    s = open(P, encoding='utf-8').read(); rx = lambda n: re.compile(r'^const ' + n + r' = (.*);$', re.M)
    T, S = [json.loads(rx(n).search(s).group(1)) for n in ('TRAINING_TREND', 'TRAINING_BY_SUBJECT')]
    ch = merge(T, S, count(COMP, D(DATE)))
    for n, v in (('TRAINING_TREND', T), ('TRAINING_BY_SUBJECT', S)):
        new = 'const ' + n + ' = ' + json.dumps(v, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';'
        s = rx(n).sub(lambda m: new, s, count=1)
    open(P, 'w', encoding='utf-8').write(s)
    print('trend', ' '.join(f'{m}:{a}->{b}' for m, a, b in ch) or 'ללא שינוי')
