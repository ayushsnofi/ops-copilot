import json, glob
r = json.load(open(sorted(glob.glob('evals/results/*.json'))[-1]))
for x in r:
    if not x['pass']:
        print(f"\n[{x['id']}] {x['why']}\n  SQL: {x.get('sql')}\n  ANSWER: {x.get('answer')}")