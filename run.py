import json, sys, subprocess, time
from pathlib import Path

weather, mode = sys.argv[1:]
out = Path('/out')
out.mkdir(exist_ok=True)
scene = {
    'fog': '<fog><type>exp</type><density>0.3</density></fog>',
    'rain': '<ambient>0.4 0.4 0.4 1</ambient>',
    'night': '<ambient>0.03 0.03 0.03 1</ambient>'
}
world = Path('world.sdf').read_text().replace('SCENE', scene[weather])
Path('case.world').write_text(world)
drag = 1.5 if weather == 'rain' else 0
limit = {'fog': .75, 'rain': 1., 'night': .6}[weather]


def trial(speed, label):
    start = time.monotonic()
    result = subprocess.run(['./drive', str(speed), str(drag)],
                            capture_output=True, text=True, timeout=60)
    wall = time.monotonic() - start
    log = result.stdout + result.stderr
    (out / f'{weather}-{label}.log').write_text(log)
    print(log)
    result.check_returncode()
    line = next(s for s in result.stdout.splitlines()
                if s.startswith('RESULT '))
    t, x = map(float, line.split()[1:])
    ok = 5 <= x <= 5.1 and t <= 10
    print(weather, label, 'speed=', speed, 'time=', t,
          'x=', x, 'PASS' if ok else 'FAIL')
    return dict(seconds=t, x=x, ok=ok, wall=round(wall, 3))


slow = mode == 'slow' and weather == 'night'
attempts = [trial(.3 if slow else limit, str(i)) for i in range(3)]
success = sum(a['ok'] for a in attempts)
rollback = None
if success < 3:
    print('ROLLBACK: restoring stable speed', limit)
    rollback = trial(limit, 'rollback')
data = dict(weather=weather, attempts=attempts, success=success,
            rollback=rollback)
(out / f'{weather}.json').write_text(json.dumps(data, indent=2))
sys.exit(0 if success == 3 else 1)
