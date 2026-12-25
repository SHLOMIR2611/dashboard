"""משלב את תצוגת iPhone Duo פתוח בתוך index.html (או מרענן אותה אחרי שינוי ב-tools/duo).
שימוש: python3 tools/duo_build.py <index.html> [הדמיה.html]
אפשר להריץ שוב ושוב: הבלוק הקודם מוחלף. עדכוני נתונים רגילים לא נוגעים בבלוק.
הקובץ השני, אם ניתן, הוא הדמיה בתוך מסגרת מכשיר שנפתחת בכל דפדפן."""
import json, pathlib, re, sys

START, END = '<!-- duo:start -->', '<!-- duo:end -->'
paths = [pathlib.Path(a) for a in sys.argv[1:]]
here = pathlib.Path(__file__).parent / 'duo'
read = lambda p: p.read_text(encoding='utf-8')
s = read(paths[0])
s = re.sub(re.escape(START) + '.*?' + re.escape(END) + '\n?', '', s, flags=re.S)
cut = s.rindex('</body>')


def page(flag=''):
    return (s[:cut] + START + '\n<style id="duoCss">\n' + read(here / 'duo.css') + '</style>\n<script id="duoJs">\n'
            + flag + read(here / 'duo.js') + '</script>\n' + END + '\n' + s[cut:])


paths[0].write_text(page(), encoding='utf-8')
if len(paths) > 1:
    data = json.dumps(page('window.DUO_FORCE=true;\n'), ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    paths[1].write_text(read(here / 'simulator.html').replace('/*PAGE*/', data), encoding='utf-8')
for p in paths:
    print(p, p.stat().st_size)
