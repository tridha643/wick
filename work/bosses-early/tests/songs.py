"""songs.py boss: trace the music player in a real node, including a saved game."""
from bossroom import *
from importlib import import_module

boss = sys.argv[1]
area = list(ROOM).index(boss) + 1
if area > 3:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../bosses-late/t'))
    os.environ.setdefault('OUT', os.path.join(os.environ['WORK'], 'out'))
    from fight import MothHero, SnufferHero
    hero = MothHero if area == 4 else SnufferHero
else:
    hero = getattr(import_module(boss + '_hero'), boss.capitalize() + 'Hero')

def watch(g):
    events = []
    def log(name):
        m = g.p.memory
        events.append((name, g.logic, g.p.register_file.A, m[SYM['doors_on']], m[SYM['boss_phase']]))
    for name in ('shut_doors', 'music_start', 'music_stop'):
        g.p.hook_register(BANK[name], SYM[name], log, name)
    return events

def quiet(g, events, phase):
    g.step(120)
    assert g.r('boss_phase') == phase and not g.r('mu_wait'), (g.info(),g.r('boss_phase'),events)
    assert events and all(e[0] == 'music_stop' for e in events), events

def load(save, phase):
    h = G(ram=save, boot=1)
    events = watch(h)
    h.step(250)
    assert h.r('room') == room
    quiet(h, events, phase)
    return h, events

def start(g, events):
    g.hold('right' if g.r('px') < 100 else 'left')
    for _ in range(90):
        g.step()
        if g.r('boss_phase') == 2: break
    g.hold()
    g.step(4)
    shut, = [e for e in events if e[0] == 'shut_doors']
    song, = [e for e in events if e[0] == 'music_start']
    assert song[1:] == (shut[1], g.r('bk_song'), 1, 2), events
    assert g.r('mu_wait') and g.r('mu_song') == song[2]
    return song[2]

g = G(boot=150)
g.crossing(area)
# crossing() unlocks the later areas by lighting all the lamps.
# Leave this area's lamp available for the post-fight save.
g.w('lit', g.r('lit') & ~(1 << area))
nodes = g.nodes()
node, = [i for i, (kind, _) in nodes.items() if kind == BOSS]
near = next(i for i, (kind, exits) in nodes.items() if node in exits and kind == LAMPS)
# Enter from the first room. A lamp room entered from below can drop him straight back out.
outside = g.r('mu_song')
assert g.r('mu_wait')
events = watch(g)
g.walk(node)
room = g.r('room')
quiet(g, events, 1)
save = ram(g)
song = start(g, events)
assert song != outside
print(boss, 'room', room, 'area song', outside, 'at shut', song)
g.boss = boss
h = hero(g)
# The trace only needs the last blow. Place him inside the thorns and
# shorten this fight. The win proofs use full health and no immunity.
g.w('px', 100)
g.w('py', 128 if area == 1 else 144)
g.w('vy', 0)
g.step(100)
hp_is(g, 1)
events.clear()
for _ in range(3000):
    g.w('inv', 9)
    h.frame()
    g.step()
    if g.r('boss_phase') == 3: break
assert g.r('boss_phase') == 3 and not g.r('mu_wait'), events
assert [e[2] for e in events if e[0] == 'music_start'] == ([8] if area == 5 else []), events
assert events[-1][0] == 'music_stop'
g.hold()
if area == 5:
    g.step(1600)
    assert g.p.memory[SYM['page_up']] and g.r('mu_song') == 11
    assert [e[2] for e in events if e[0] == 'music_start'] == [8, 11]
    g.press('start', n=4)
    g.step(150)
    assert g.r('run_area') == 0 and g.r('mu_song') == 0
else:
    g.step(420)
    quiet(g, events, 0)
    assert g.find(GREAT)
    g.w('lighting', 1)
    g.step(300)
    assert g.r('lit') & (1 << area)
    quiet(g, events, 0)
    won = ram(g)
    g.walk(near, nodes[node][1].index(near))
    assert g.r('mu_wait') and g.r('mu_song') == outside
    events.clear()
    g.walk(node, nodes[near][1].index(node))
    quiet(g, events, 0)
    restored, _ = load(won, 0)
    restored.p.stop(False)
g.p.stop(False)
g, events = load(save, 1)
assert start(g, events) == song
# A death ends the run. Come back in the next one and check the doors again.
events.clear()
g.w('masks', 1)
g.w('inv', 0)
g.w('smoulder', 0)
for _ in range(3000):
    g.step()
    if g.r('run_area') == 0 and g.r('boss_phase') == 0: break
g.step(120)
assert [e[2] for e in events if e[0] == 'music_start'] == [10, 0], events
g.crossing(area)
node = node_of(g, BOSS)
events.clear()
g.walk(node)
quiet(g, events, 1)
assert start(g, events) == song
g.p.stop(False)
print('PASS', boss)
