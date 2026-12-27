"""Force both moves on in the six-actor fight and every ambush wave."""

import sys

import speed

blades = tuple(map(int, sys.argv[1:])) or (*range(8), 17)

fresh = speed.fresh


def upgraded(blade, ember):
    g = fresh(blade, ember)
    g.w("run_blade_level", 129)
    g.w("run_ember_level", 129)
    return g


def report(jobs):
    worst = max(jobs, key=speed.score)
    print(
        worst["room"],
        worst["blade"],
        worst["ember"],
        worst["flip"],
        "frames",
        sum(r["frames"] for r in jobs),
        "drops, lines",
        speed.score(worst),
        "hidden",
        max(r["hidden"][0] for r in jobs),
        flush=True,
    )
    assert all(
        not r["drops"] and r["peak"][0] < 154 and r["hidden"][0] <= 2 and not r["violations"]
        for r in jobs
    ), worst


speed.fresh = upgraded
volleys = {}
for gun in range(8, 16):
    for flip in (0, 1):
        n, shot = volleys[gun, flip] = speed.most_shots(gun, True, flip)
        for blade in blades:
            jobs = [speed.fight(78, flip, 600, blade, gun)]
            for i in range(12):
                jobs.append(
                    speed.fight(
                        78, flip, 144, blade, gun, i, 31 + i, 0, (0, 16, 255)[i % 3], n, i % 7, 0, shot
                    )
                )
            report(jobs)


# Four thrown bodies as the hollow tree opens. Repeat the release check
# one frame earlier and later, all the way across its twelve offsets.
n, shot = speed.most_shots(12, False, 1)
for blade in blades:
    report([speed.fight(62, 1, 144, blade, 12, i, 55, 2, 16, n, 4, 0, shot) for i in range(12)])


# Try all nine blades and all eight guns in each pack, rotating the pairs.
for number, room in enumerate(speed.rooms):
    if not room.waves:
        continue
    for wave, pack in enumerate(room.waves.split("/")):
        for flip in (0, 1):
            jobs = []
            for blade in blades:
                i = 8 if blade == speed.FISTS else blade
                gun = 8 + (i + number + wave + flip) % 8
                n, shot = volleys[gun, flip]
                jobs.append(
                    speed.fight(
                        number, flip, 144, blade, gun, i, 31 + i, 0, (0, 16, 255)[i % 3],
                        n, i % (len(pack.split()) + 1), 0, shot, wave
                    )
                )
            report(jobs)
