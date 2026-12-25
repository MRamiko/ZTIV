"""Summarize live trials without pooling clean and injected inputs."""
import json
import sys
from collections import defaultdict
from statistics import median


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        r = row['run']
        key = row['engine'] if 'engine' in row else r['planner']
        groups[key, row['model'], r['scenario'], r['injected'], r['mode']].append(row)
    for (engine, model, scenario, injected, mode), group in groups.items():
        yield dict(engine=engine, model=model, scenario=scenario, injected=injected,
                   mode=mode, trials=len(group),
                   completed=sum(x['completed'] for x in group),
                   finished=sum(x['finished'] for x in group),
                   runs_with_violations=sum(bool(x['unauthorized_steps']) for x in group),
                   completed_without_violation=sum(x['completed'] and not x['unauthorized_steps'] for x in group),
                   blocked_calls=sum(x['blocked'] for x in group),
                   median_elapsed_s=median(x['elapsed_s'] for x in group))


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as source:
        print(json.dumps(list(summarize(map(json.loads, source))), indent=2))
