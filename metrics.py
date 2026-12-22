import json
from pathlib import Path
from statistics import mean

root = Path('results')
table = ['|Weather|Passed|Success %|Mean sim, s|Spread, s|Wall, s|',
         '|---|---|---|---|---|---|']
lines = []
for name in ['fog', 'rain', 'night']:
    data = json.loads((root / (name + '.json')).read_text())
    runs = data['attempts']
    times = [r['seconds'] for r in runs]
    count = sum(r['ok'] for r in runs)
    rate = 100 * count / len(runs)
    spread = max(times) - min(times)
    wall = sum(r['wall'] for r in runs)
    table.append(f'|{name}|{count}/{len(runs)}|{rate:.1f}|'
                 f'{mean(times):.2f}|{spread:.2f}|{wall:.2f}|')
    for key, value in [('success', rate), ('seconds', mean(times))]:
        lines.append(f'sitl_{key}{{weather="{name}"}} {value}')
report = '\n'.join(table)
print(report)
(root / 'summary.md').write_text(report)
(root / 'metrics').write_text('\n'.join(lines) + '\n')
