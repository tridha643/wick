"""No disk saves. Continue from battery bytes alone, never emulator savestates."""

import io
import sys

from cart import END, START, Cart
from klib import BANK, BOSS, CRAWLER, ROOT, SHRINE, SYM, G, PyBoy

S = SYM


def saved(m):
    return bytes(m[START : S["run_saved_end"]] + [m[S["masks"]], m[S["glow"]]])


def layout(m):
    # All map inputs, including the rolled rooms and both side-door hosts.
    around = list(m[S["run_kind"] : S["run_reward"]])
    if m[S["room"]] == S["sh_room"]:
        # The Shade's hall has one way on. The last room's other exits and signs stay in memory unused.
        for key, n in (("run_leave", 1), ("run_side", 1), ("run_signs", 4)):
            at = S[key] - S["run_kind"]
            around[at : at + n] = bytes(n)
    return bytes(m[S["run_nodes"] : END] + m[S["run_plan"] : S["run_plan"] + 3] + around)


def cold(ram, state, room, graph, doorway=True):
    p = PyBoy(ROOT + ".gbc", window="null", cgb=True, ram_file=io.BytesIO(ram))
    p.set_emulation_speed(0)
    loaded = []
    m = p.memory
    try:
        p.hook_register(BANK["page_open"], S["page_open"], lambda _: loaded.append(saved(m)), None)
        p.tick(95, True)
        assert loaded and loaded[0] == state, (
            "wrong save",
            [i for i, (a, b) in enumerate(zip(state, loaded[0])) if a != b] if loaded else "no title",
        )
        assert m[S["page_up"]] and m[S["pg_id"]] == 12
        p.button("start")
        p.tick(60, True)
        assert not m[S["page_up"]] and m[S["room"]] == room, ("Continue", room, m[S["room"]])
        assert graph == layout(m), (
            "map",
            room,
            [(i, a, b) for i, (a, b) in enumerate(zip(graph, layout(m))) if a != b],
        )
        # The win writes the next run before the ending fades. There is no
        # doorway then, and boot caps the old candle at the new maximum.
        if not doorway:
            assert room == 84 and m[S["run_wins"]]
            return
        # Check the playable state too. The run clock can advance after Continue.
        for key, n in [
            ("masks", 1),
            ("glow", 1),
            ("wax", 4),
            ("blade", 8),
            ("run_state", S["run_saved_end"] - S["run_state"]),
            ("run_area", 1),
            ("run_node", 1),
            ("run_arrive", 1),
            ("abilities", 1),
        ]:
            at = S[key]
            off = {"masks": len(state) - 2, "glow": len(state) - 1}.get(key, at - START)
            assert bytes(m[at : at + n]) == state[off : off + n], (
                room,
                key,
                list(m[at : at + n]),
                state[off : off + n],
            )
    finally:
        p.stop(False)


def cuts():
    cart = Cart()
    m = cart.m
    writes = []

    def before(_):
        regs = cart.p.register_file
        writes.append((regs.D * 256 + regs.E, regs.A))

    try:
        cart.call("blank")
        m[S["masks"]] = 5
        m[S["run_count"]] = 252
        cart.call("save")
        cart.call("save")
        cart.p.hook_register(BANK["rx_poke"], S["rx_poke"], before, None)
        count = 0
        for n in range(4):  # even/odd and 255 -> 0
            old = saved(m)
            m[0] = 10
            image = bytearray(m[0xA000:0xC000])
            # A shower with 54 still to fall, a five-wax bead and a single.
            m[S["rain"]] = 54
            m[S["beads"]], m[S["beads"] + 5], m[S["beads"] + 56] = 12, 4, 1
            m[S["wax"] : S["wax"] + 4] = [0, 0, 0, n + 1]
            m[S["masks"]] = 4 - n
            writes.clear()
            cart.call("save")
            assert m[S["rain"]] == 54 and m[S["wax"] + 2] == 0
            new = bytearray(saved(m))
            new[S["wax"] - START + 2] = 6
            assert len(writes) == S["run_save_bytes"] + 1, len(writes)
            m[0] = 10
            final = bytes(m[0xA000:0xC000])
            for i, (at, value) in enumerate([*writes, (0xA000, 0)]):
                # Replay each prefix, including writes of identical values. Poison
                # the volatile state so a failed load cannot reuse the old bytes.
                m[0] = 10
                m[0xA000:0xC000] = list(image)
                m[START:END] = [0xCC] * (END - START)
                m[S["masks"]] = m[S["glow"]] = 0xCC
                assert cart.call("load") and saved(m) == (new if i == len(writes) else old), (n, i, hex(at))
                count += 1
                if i < len(writes):
                    image[at - 0xA000] = value
            assert image == final
        print(count, "save prefixes loaded exactly, both slots and counter wrap")
    finally:
        cart.close()


def death(area):
    g = G(boot=150, ram=bytes(8192))
    try:
        g.crossing(area)
        assert g.r("run_area") == area
        g.clear()
        for key, value in {
            "masks": 1,
            "inv": 0,
            "smoulder": 0,
            "glow": 5,
            "blade": 1,
            "ember": 9,
            "run_met": 255,
            "abilities": 15,
            "run_blade_level": 2,
            "run_ember_level": 3,
            "run_blade_temper": 4,
            "run_ember_temper": 8,
            "run_flare": 3,
            "run_flare_time": 100,
            "run_oils": 2,
            "run_streak": 4,
            "run_points": 1,
        }.items():
            g.w(key, value)
        g.w("wax", 4, 2)
        g.w("wax", 3, 3)
        g.w("run_bank", 7, 3)
        g.step(2)
        old = g.r("run_seed"), g.r("run_seed", 1)
        lit = g.r("lit")
        g.put(0, CRAWLER, g.r("px"), g.r("py"), 30, 1)
        m = g.p.memory
        for _ in range(180):
            g.step()
            if not m[S["masks"]]:
                break
        assert not m[S["masks"]], "no lethal hit"
        start = g.t
        pressed = False
        x = None
        while g.t - start <= 120:
            g.step()
            if not pressed and m[S["page_up"]] and m[S["pg_id"]] == 13:
                g.p.button("a")
                pressed = True
            if pressed and not m[S["page_up"]] and g.r("room") == 84 and g.r("shade_bg") == 3:
                if x is None:
                    x = g.r("px")
                    g.hold("left")
                elif g.r("px") < x:
                    break
        assert x is not None and g.r("px") < x and g.t - start <= 120, ("restart", area, g.info())
        assert (g.r("run_seed"), g.r("run_seed", 1)) != old
        assert (g.wax(), g.wax("run_bank"), g.wax("smoke_wax")) == (0, 60, 43), g.info()  # the cabinet tops 7 up to its cheapest step
        assert (g.r("run_smoke_area"), g.r("lit"), g.r("abilities"), g.r("run_shelf")) == (
            area,
            lit,
            15,
            area * 16,
        )
        assert [g.r("smoke_blade", i) for i in range(8)] == [1, 2, 4, 0, 9, 3, 8, 0]
        assert [g.r("blade", i) for i in range(8)] == [0, 1, 0, 0, 8, 1, 0, 0]
        assert g.r("masks") == g.r("masks_max") and all(g.r("run_oils", i) == 255 for i in range(3))
        assert g.r("run_flare") == 255 and not any(
            g.r(k)
            for k in (
                "run_flare_time",
                "run_streak",
                "glow",
                "run_visited",
                "run_step",
                "run_area",
                "run_branch",
            )
        )
        assert not any(g.r("run_points", i) for i in range(3))
        print("area", area, "lethal hit to left movement", g.t - start, "frames")
    finally:
        g.p.stop(False)


def doors():
    # A deterministic fixture independent of the player's tape. Supply the
    # fight results, but let change_room, run_go and autosave run normally.
    g = G(boot=150, ram=bytes(8192))
    copies = []
    m = g.p.memory

    def capture(_):
        copies.append((bytes(m[0xA000:0xC000]), saved(m), m[S["room"]], layout(m)))

    g.p.hook_register(BANK["rx_battery_off"], S["rx_battery_off"], capture, None)
    areas = set()
    try:
        for i in range(70):
            area, kind = g.r("run_area"), g.r("run_kind")
            areas.add(area)
            if kind == BOSS and area == 5:
                break
            side = g.r("run_leave")
            if area == 6 and side >= 4:
                side = next(j for j in range(4) if g.r("run_exits", j) == 128)
            if kind == SHRINE:
                g.w("abilities", g.r("abilities") | 1 << (area - 1))
            if kind == BOSS or area == 6:
                g.w("lit", g.r("lit") | (1 << area if area != 6 else 1))
            assert side < 4 and g.r("run_exits", side) != 255, (i, area, kind, g.info())
            g.w("doors_on", 0)
            g.w("leave", side + 1)
            g.w("inv", 150)
            g.w("masks", 3)
            g.w("blade", 1)
            g.w("ember", 9)
            g.w("wax", i % 10, 3)
            old = len(copies)
            coats = g.r("run_outfits")
            for _ in range(90):
                g.step()
                if len(copies) > old and not g.r("leave") and g.r("shade_bg") == 3:
                    break
            # A newly earned coat commits both rotating slots at this door.
            expected = 2 if g.r("run_outfits") != coats else 1
            assert len(copies) - old == expected and all(
                copy[2] == g.r("room") for copy in copies[old:]
            ), (i, area, kind, len(copies) - old, expected, g.info())
        assert areas == set(range(7)) and kind == BOSS and area == 5
        doors_crossed = i
    finally:
        g.p.stop(False)
    errors = []
    for i, copy in enumerate(copies):
        try:
            cold(*copy)
        except AssertionError as e:
            errors.append((i, copy[2], str(e)))
    print("fixture doors", doors_crossed, "cold boots", len(copies), "errors", len(errors), errors[:4])
    assert not errors


if __name__ == "__main__":
    import traceback

    failed = False
    for test in [cuts, doors, *[lambda i=i: death(i) for i in range(1, 6)]]:
        try:
            test()
        except AssertionError:
            traceback.print_exc()
            failed = True
    sys.exit(failed)
