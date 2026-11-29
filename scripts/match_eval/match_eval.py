"""Job-matching quality check across many fields (cases.json, all invented people).

  uv run python scripts/match_eval/match_eval.py              # real OpenAI calls (~14, a few cents)
  uv run python scripts/match_eval/match_eval.py --grade FILE # grade saved reports {case_id: report}
  options: --only 01,05   --repeat 2   --out results/name.json

Each case lists what a fair recruiter would conclude for key requirements. The script prints every miss and a
summary, and saves the full reports in scripts/match_eval/results/ (ignored by git). Needs OPENAI_API_KEY in the
environment or .env; never prints it.
"""
import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent))


def _find(report: dict, words: list[str]):
    words = [w.lower() for w in words]
    def hit(text: str) -> bool:
        t = (text or '').lower()
        return all(w in t for w in words)
    for r in report.get('requirements') or []:
        if hit(r.get('requirement', '')):
            return 'scored', r.get('status')
    for r in report.get('eligibilityChecks') or []:
        if hit(r.get('requirement', '')):
            return 'eligibility', r.get('status')
    for r in (report.get('excluded') or []) + (report.get('rejected') or []):
        if hit(r.get('text') or r.get('requirement') or ''):
            return 'unscored', None
    return 'absent', None


def grade(case: dict, report: dict) -> dict:
    misses = []
    for e in case['expect']:
        where, status = _find(report, e['find'])
        ok = e['ok']
        if where == 'scored':
            good = status in ok
            got = status
        elif where == 'eligibility':
            good = 'eligibility' in ok or 'unscored' in ok
            got = f'eligibility check ({status})'
        else:
            good = 'eligibility' in ok or 'unscored' in ok
            got = where
        if not good:
            misses.append(f"{'/'.join(e['find'])}: got {got}, expected {'|'.join(ok)}")
    lo, hi = case['score']
    score = report.get('score')
    score_ok = score is not None and lo <= score <= hi
    if not score_ok:
        misses.append(f'score {score} outside {lo}-{hi}')
    return {'checks': len(case['expect']) + 1, 'misses': misses, 'score': score}


def run_case(case: dict) -> dict:
    from app.ai_matching.matching import build_report
    from app.services import ai_matching
    start = time.time()
    result = ai_matching.analyze(case['jobTitle'], case.get('company'), case['jobDescription'], case['cv'])
    report = build_report(result.analysis, case['cv'], case['jobDescription'], result.model)
    report['_seconds'] = round(time.time() - start, 1)
    report['_tokens'] = [result.usage.input_tokens, result.usage.output_tokens]
    report['_raw'] = result.analysis.model_dump()
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--grade')
    ap.add_argument('--only')
    ap.add_argument('--repeat', type=int, default=1)
    ap.add_argument('--out')
    args = ap.parse_args()
    cases = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
    if args.only:
        keep = tuple(args.only.split(','))
        cases = [c for c in cases if c['id'].startswith(keep)]

    runs: list[tuple[dict, dict]] = []
    if args.grade:
        saved = json.loads(Path(args.grade).read_text(encoding='utf-8'))
        runs = [(c, saved[c['id']]) for c in cases if c['id'] in saved]
    else:
        jobs = [c for c in cases for _ in range(args.repeat)]
        with ThreadPoolExecutor(max_workers=5) as pool:
            reports = list(pool.map(run_case, jobs))
        runs = list(zip(jobs, reports))
        out = Path(args.out) if args.out else HERE / 'results' / f'run-{time.strftime("%Y%m%d-%H%M%S")}.json'
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps([{'case': c['id'], 'report': r} for c, r in runs], ensure_ascii=False, indent=1),
                       encoding='utf-8')
        print('saved', out)

    total = passed = 0
    for case, report in runs:
        g = grade(case, report)
        total += g['checks']
        passed += g['checks'] - len(g['misses'])
        mark = 'OK ' if not g['misses'] else 'MISS'
        print(f"{mark} {case['id']:<24} score {g['score']!s:>4}  ({case['field']})")
        for m in g['misses']:
            print('       -', m)
    print(f'\n{passed}/{total} checks passed')


if __name__ == '__main__':
    main()
