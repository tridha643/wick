from edk import Ed
import os
K=Ed(os.environ['WORK']+'/knight.blood')
K.r("""const M_FRESH: u8 = 7
""","""/// What broke it open, while it's open: BLOW_BELL or BLOW_WALL.
pub const M_WHY: u8 = 6
const M_FRESH: u8 = 7
""")
K.r("""const M_KEY: u8 = 0
""","""const M_KEY: u8 = 0
""")
K.r("""priv fn emit_shared(mut p: pepper.sm83.Asm) {
    emit_run(mut p)
""","""/// What kind of blow landed. The first three are `cut_aim`.
pub const BLOW_SLASH: u8 = 0
pub const BLOW_UP: u8 = 1
pub const BLOW_DOWN: u8 = 2
pub const BLOW_SHOT: u8 = 3
pub const BLOW_BODY: u8 = 4
pub const BLOW_BELL: u8 = 5
pub const BLOW_WALL: u8 = 6
pub const BLOW_FINISH: u8 = 7
pub const BLOW_BURN: u8 = 8
pub const BLOW_BACK: u8 = 9
pub const BLOW_CLASH: u8 = 10
/// Moves that count towards something besides the blows they land.
pub const MOVE_THROUGH: u8 = 0
pub const MOVE_BOUNCE: u8 = 1
pub const MOVE_THROW: u8 = 2
pub const MOVE_TURN: u8 = 3
pub const MOVE_JUMP: u8 = 4
pub const MOVE_RETURN: u8 = 5
/// What `page_open` is asked for.
pub const PAGE_START: u8 = 0
pub const PAGE_WEAPON: u8 = 1
pub const PAGE_STALL: u8 = 2
pub const PAGE_FORGE: u8 = 3
pub const PAGE_OILS: u8 = 4
pub const PAGE_CABINET: u8 = 5
pub const PAGE_PRIZE: u8 = 6
pub const PAGE_MIRROR: u8 = 7
pub const PAGE_TITLE: u8 = 8
pub const PAGE_DEATH: u8 = 9
pub const PAGE_ENDING: u8 = 10

/// Where other files join in: the name the engine calls, and the routine it goes to in whatever bank that lives. "" for
/// nobody yet. Values go in C and B, a creature in DE, since `far` keeps those and loses A and HL.
const HOOKS: [(str, str); 13] = [
    ("power_reset", ""), ("power_tick", ""), ("power_hit", ""), ("power_kill", ""), ("power_move", ""),
    ("power_hurt", ""), ("power_wax", ""), ("power_draw", ""), ("page_open", "pause_menu"),
    ("arm_look", ""), ("arm_start", ""), ("arm_active", ""), ("arm_shot", ""),
]

priv fn emit_hooks(mut p: pepper.sm83.Asm) {
    for hook in HOOKS {
        p.label(hook.0)
        if hook.1.len() > 0 {
            p.hl(hook.1)
            p.bank_of(hook.1)
            p.jump("far")
        } else {
            // A blow stays as it was, and critical if its weapon's rule said so. A shot is the engine's to fire.
            if hook.0 == "power_hit" { p.op([0x78, 0x87, 0x79]) }
            if hook.0 == "arm_shot" { p.op([0xAF]) }
            p.ret()
        }
    }

    // The hero rolled through something that would have hurt. Once a roll.
    p.label("rolled_through")
    p.load("roll_seen")
    p.test_a()
    p.ret_if(.NZ)
    p.set("roll_seen", 1)
    p.op([0x0E, MOVE_THROUGH])
    p.jump("power_move")
}

priv fn emit_shared(mut p: pepper.sm83.Asm) {
    emit_run(mut p)
    emit_hooks(mut p)
""")
# variables
K.r('"near_weapon found wound_by was_ready"','"near_weapon found wound_by blow roll_seen was_ready"')
K.r('"shot_life shot_x shot_y shot_vx shot_vy waves','"shot_life shot_x shot_y shot_vx shot_vy shot_back waves')
K.r('for name in ["shot_life", "shot_x", "shot_y", "shot_vx", "shot_vy"] {','for name in ["shot_life", "shot_x", "shot_y", "shot_vx", "shot_vy", "shot_back"] {')
# reset
K.r("""    p.label("load_room")
""","""    p.label("load_room")
    p.op([0x0E, 0])
    p.call("power_reset")
""")
K.r("""    p.label("wake")
    p.assign("run_room", "lamp_room")
""","""    p.label("wake")
    p.op([0x0E, 1])
    p.call("power_reset")
    p.assign("run_room", "lamp_room")
""")
K.r("""    p.call("run_tick")
    call_far(mut p, "beads_update")
""","""    p.call("run_tick")
    p.call("power_tick")
    call_far(mut p, "beads_update")
""")
K.r("""    p.when(.NZ) { p =>
        p.call("pause_menu")
        p.jump("main_loop")
""","""    p.when(.NZ) { p =>
        p.op([0x0E, PAGE_START])
        p.load("near_weapon")
        p.test_a()
        p.when(.NZ) { p => p.op([0x0E, PAGE_WEAPON]) }
        p.call("page_open")
        p.jump("main_loop")
""")
# moves
K.r("""    zero(mut p, "vfrac dashed winged dash_time coyote ground hang")
    p.ret()
""","""    zero(mut p, "vfrac dashed winged dash_time coyote ground hang")
    p.op([0x0E, MOVE_BOUNCE])
    p.jump("power_move")
""")
K.r("""        zero(mut p, "jump_wait bounce vfrac dash_time")
        p.jump("say_wings")
""","""        zero(mut p, "jump_wait bounce vfrac dash_time")
        p.op([0x0E, MOVE_JUMP])
        p.call("power_move")
        p.jump("say_wings")
""")
K.r("""    zero(mut p, "jump_wait coyote ground vfrac dash_time")
    p.jump("say_jump")
""","""    zero(mut p, "jump_wait coyote ground vfrac dash_time")
    p.op([0x0E, MOVE_JUMP])
    p.call("power_move")
    p.jump("say_jump")
""")
K.r("""        p.when(.NZ) { p =>
            p.store("dir")
            p.load("speed")
            p.cp(12)
""","""        p.when(.NZ) { p =>
            p.store("dir")
            p.op([0x0E, MOVE_TURN])
            p.call("power_move")
            p.load("speed")
            p.cp(12)
""")
K.r('"roll_want jump_wait cut cut_wait heavy step_in kindle dash_time"','"roll_want jump_wait cut cut_wait heavy step_in kindle dash_time roll_seen"')
K.r("""    p.label("hurt")
    p.load("roll_time")
""","""    p.label("hurt")
    p.load("roll_time")
    p.test_a()
    p.jump_if(.NZ, "rolled_through")
""")
K.r("""            p.when(.NZ) { p => p.op([0x57]) }
""","""            p.when(.NZ) { p => p.op([0x57]) }
""",0)
a=K.t.index('    p.label("hurt")'); print(K.t[a:a+300])
K.save()
