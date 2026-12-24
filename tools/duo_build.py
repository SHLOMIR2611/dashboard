"""בונה את גרסת iPhone Duo פתוח מתוך index.html, בלי לשנות את הקובץ המקורי.
שימוש: python3 tools/duo_build.py <index.html> <פלט.html> [הדמיה.html]
הקובץ השלישי הוא הדמיה בתוך מסגרת מכשיר, שנפתחת בכל דפדפן.
מריצים שוב אחרי כל עדכון נתונים."""
import json, pathlib, sys

paths = [pathlib.Path(a) for a in sys.argv[1:]]
here = pathlib.Path(__file__).parent / 'duo'
read = lambda p: p.read_text(encoding='utf-8')
s = read(paths[0])
cut = s.rindex('</body>')


def page(flag=''):
    return (s[:cut] + '<style id="duoCss">\n' + read(here / 'duo.css') + '</style>\n<script id="duoJs">\n'
            + flag + read(here / 'duo.js') + '</script>\n' + s[cut:])


paths[1].write_text(page(), encoding='utf-8')
if len(paths) > 2:
    data = json.dumps(page('window.DUO_FORCE=true;\n'), ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    paths[2].write_text(read(here / 'simulator.html').replace('/*PAGE*/', data), encoding='utf-8')
for p in paths[1:]:
    print(p, p.stat().st_size)
