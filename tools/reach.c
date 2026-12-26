// Where the candle can get to in one room. Loaded by solve_rooms.py; the numbers come from MOVEMENT.md.
//
// Two answers, wrong in opposite directions on purpose:
//   explore() is careful. It plays real button presses with a slower run and a lower jump than the game has, and
//     treats any touch of spikes or wax as failure. A lantern bounces it once a flight, from right above. What it
//     reaches, a player reaches. Used for "can be crossed".
//   flood() is generous. Best jump, kill rush, last coyote frame, pogo off anything that can be pogoed.
//     What it can't reach, nobody reaches. Used for "is really locked" and for every place someone may end up.
//
// A place is a node: standing at (px, row * 16) is row << 8 | px; crouched in a one-cell gap is that + LOW;
// holding a wall is CLING + side * 65536 + py * 256 + px; the four doorways are EXIT + side.
#include <stdlib.h>
#include <string.h>

typedef unsigned char u8;
enum { AIR, LEDGE, HAZARD, WATER, STICKY, ROCK, SLICK };
enum { LOW = 4096, CLING = 8192, EXIT = CLING + 131072, NODES = EXIT + 4 };
enum { DASH = 1, HOLD = 2, WINGS = 4, SHORT = 8 };
enum { LEFT, RIGHT, UP, DOWN };

// In the pocket check he can finish a roll already in progress but cannot start another.
static int W, H, can, quick, onfoot;
static u8 cell[16][16], mark[16][16];  // mark: bit 0 can be pogoed, bit 1 is a lantern
static int run_cap, jump_v, wing_v, careful_dash, slow_cap;

static int at(int x, int y) {
    if (y < 0) y = 0;
    x >>= 4; y >>= 4;
    if (x < 0) x = 0; if (x >= W) x = W - 1; if (y >= H) y = H - 1;
    return cell[y][x];
}
static int solid(int x, int y) { return at(x, y) >= ROCK; }
static int side_blocked(int px, int py, int dir, int low) {
    int x = dir > 0 ? px + 13 : px + 2;
    return (!low && solid(x, py - 6)) || solid(x, py + 5) || solid(x, py + 15);
}
static int fits(int px, int py, int low) {
    for (int x = px + 3; x <= px + 12; x += 9)
        if ((!low && solid(x, py - 6)) || solid(x, py) || solid(x, py + 8) || solid(x, py + 15)) return 0;
    return 1;
}
static int head_blocked(int px, int py, int low) { int y = low ? py - 1 : py - 7; return solid(px + 4, y) || solid(px + 11, y); }
// 0 nothing, 1 a ledge that can be dropped through, 2 firm ground.
static int feet(int px, int py) {
    if (py >= (H - 1) * 16) return 0;
    int a = at(px + 4, py + 16), b = at(px + 11, py + 16);
    if (a >= ROCK || b >= ROCK) return 2;
    return (py & 15) == 0 && (a == LEDGE || b == LEDGE);
}
// As in by_wall: the chest and feet both need ordinary rock. Gates and
// unused doors are solid but slick, and the edge of the map is no wall.
static int wall(int px, int py, int d, int reach) {
    int x = px + (d > 0 ? 13 : 2) + d * reach;
    return x >= 0 && x < W * 16 && at(x, py + 5) == ROCK && at(x, py + 15) == ROCK;
}
static int near_floor(int x, int y) {
    return feet(x, y) || ((y & 15) >= 8 && feet(x, (y + 8) & ~15));
}
static int touches(int px, int py, int low, int what) {
    int top = low ? py : py - 6;
    for (int y = top; ; y += 8) {
        if (y > py + 15) y = py + 15;
        if (at(px + 3, y) == what || at(px + 12, y) == what) return 1;
        if (y == py + 15) return 0;
    }
}

// ---- edges ----
static int *out_[NODES], *took[NODES]; static int out_n[NODES]; static u8 done[NODES];
static int stamp[NODES], tick, cur[NODES], cur_t[NODES], place[NODES], cur_n, now;  // now: frames so far, in sixteenths
static void edge(int to) {
    if (stamp[to] != tick) { stamp[to] = tick; place[to] = cur_n; cur_t[cur_n] = now; cur[cur_n++] = to; }
    else if (now < cur_t[place[to]]) cur_t[place[to]] = now;
}

void setup(const u8 *cells, const u8 *marks, int w, int h, int abilities, int careful, int sparse, int no_roll_or_drop) {
    quick = sparse; onfoot = no_roll_or_drop;
    W = w; H = h; can = abilities;
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { cell[y][x] = cells[y * w + x]; mark[y][x] = marks[y * w + x]; }
    for (int i = 0; i < NODES; i++) if (done[i]) { free(out_[i]); free(took[i]); out_[i] = took[i] = 0; out_n[i] = 0; done[i] = 0; }
    run_cap = careful ? 19 : 21; jump_v = careful ? -60 : -61; wing_v = careful ? -60 : -61;
    careful_dash = careful; slow_cap = 9;
}

typedef struct { int px, py, fx, fy, speed, face, vy, low, sprung; } Body;
// How a flight is steered: `d1` until frame t1, `d2` until t2, then hands off. The jump is held for `hold` frames.
// At frame `special` it dashes (kind 1, towards `aim`) or beats its wings (kind 2).
typedef struct { int d1, t1, d2, t2, hold, special, kind, aim, push, again, dash; } Plan;

static void launch(Body b, int vy, int push, int tricks);
static int over_lantern(int px, int py) {
    int x = (px + 8) >> 4, y = (py + 26) >> 4;
    return x < W && y < H && (mark[y][x] & 2) && abs(px - x * 16) <= 6 && y * 16 >= py + 16;
}
static int sprung_at[256][256];  // one bounce from each place is enough for a node

static void fly(Body b, Plan p) {
    static const int dash_speed[] = {6, 6, 5, 4, 4, 3, 3, 3, 2, 2, 2, 2};
    int dashing = 0, grip = 0, grace = 0, away = 0, kick = p.push ? 8 : 0;
    for (int t = 0; t < 400; t++) {
        now = t * 16 + 16;
        int dir = t < p.t1 ? p.d1 : t < p.t2 ? p.d2 : 0, move;
        if ((p.kind == 1 && t == p.special) || (p.dash && t == p.dash)) dashing = 12;
        if (!dashing && !b.low && dir && b.vy >= -16 && wall(b.px, b.py, dir, 0)
                && (grip || !near_floor(b.px, b.py))) {
            if (!grip) grip = 1;
            away = -dir; grace = 7;
            if ((can & HOLD) && t > 1) edge(CLING + (dir > 0) * 65536 + b.py * 256 + b.px);
        } else {
            grip = 0;
            if (dashing) grace = 0;
            else if (grace) grace--;
        }
        if ((p.kind == 2 && t == p.special) || (p.again && t == p.again)) {
            // A late press is saved for landing instead of spending an air jump.
            if (b.vy >= 0 && near_floor(b.px, b.py)) return;
            if (grace || (dir && b.vy >= -16 && wall(b.px, b.py, dir, 3) && !near_floor(b.px, b.py))) {
                // A jump held into a reachable lip can go straight up instead.
                // Only rely on the unambiguous kick away from the wall.
                if (!grace || dir == -away) return;
                p.push = away; kick = 8; b.fx = 0; grip = grace = 0;
            }
            b.vy = wing_v; b.fy = 0;
        }
        if (dashing) {
            // Keep the careful player's three-pixel margin across the burst.
            move = dash_speed[12 - dashing] - (careful_dash && dashing > 9);
            dashing--;
            dir = p.aim; b.vy = 0; b.fy = 0; b.speed = run_cap; b.face = dir;
        }
        else if (kick) { kick--; move = 2; dir = p.push; b.face = dir; b.speed = run_cap; }
        else {
            int cap = touches(b.px, b.py, b.low, WATER) ? slow_cap : run_cap;
            if (!dir) { b.speed -= 9; if (b.speed < 0) b.speed = 0; }
            else if (dir != b.face) { b.face = dir; b.speed = 8; }
            else b.speed += 3;
            if (b.speed > cap) b.speed = cap;
            b.fx += b.speed; move = b.fx >> 4; b.fx &= 15; dir = b.face;
        }
        while (move-- > 0) {
            if (b.px <= 0 && dir < 0) { edge(EXIT + LEFT); return; }
            if (b.px >= (W - 1) * 16 && dir > 0) { edge(EXIT + RIGHT); return; }
            if (side_blocked(b.px, b.py, dir, b.low)) {
                b.speed = 0; dashing = 0; break;
            }
            b.px += dir;
            if (touches(b.px, b.py, b.low, HAZARD)) return;
        }
        if (b.low && fits(b.px, b.py, 0)) b.low = 0;
        if (dashing) continue;
        int release = t >= p.hold || (p.kind == 2 && t + 1 == p.special) || t + 1 == p.again;
        b.vy += b.vy < 0 && release ? 5 : 3;
        if (grip && b.vy >= 0) {
            if (grip < 56) grip++;
            int slide = 5 + grip / 4 - grip / 16;
            if (b.vy > slide) b.vy = slide;
        } else if (b.vy > 40) b.vy = 40;
        if (b.vy >= 0 && !b.sprung && over_lantern(b.px, b.py)) {
            b.sprung = 1;
            if (sprung_at[b.px][b.py] != tick) { sprung_at[b.px][b.py] = tick; launch(b, -46, 0, 1); }
        }
        if (touches(b.px, b.py, b.low, STICKY)) { if (b.vy < 0) b.vy = 0; b.speed = 0; p.kind = p.again = p.dash = 0; }
        b.fy += abs(b.vy);
        int fall = b.fy >> 4; b.fy &= 15;
        if (b.vy < 0) fall = -fall;
        for (; fall > 0; fall--) {
            if (b.vy >= 0 && feet(b.px, b.py)) { edge((b.py >> 4 << 8 | b.px) + (fits(b.px, b.py, 0) ? 0 : LOW)); return; }
            if (b.py >= (H - 1) * 16) { edge(EXIT + DOWN); return; }
            b.py++;
            if (touches(b.px, b.py, b.low, HAZARD)) return;
        }
        for (; fall < 0; fall++) {
            if (b.py <= 6) { edge(EXIT + UP); return; }
            if (head_blocked(b.px, b.py, b.low)) { b.vy = 0; b.fy = 0; break; }
            b.py--;
            if (touches(b.px, b.py, b.low, HAZARD)) return;
        }
        if (b.vy >= 0 && feet(b.px, b.py) && t > 1) { edge((b.py >> 4 << 8 | b.px) + (fits(b.px, b.py, 0) ? 0 : LOW)); return; }
    }
}

static const int TURN[] = { 3, 7, 11, 15, 19, 23, 28, 34, 40 };
static void steer(Body b, Plan p) {
    for (int d1 = -1; d1 <= 1; d1++) {
        p.d1 = d1; p.t1 = 999; p.d2 = 0; p.t2 = 999;
        fly(b, p);
        for (int i = 0; i < 9; i++) for (int d2 = -1; d2 <= 1; d2++) if (d2 != d1) {
            p.t1 = TURN[i]; p.d2 = d2; p.t2 = 999; fly(b, p);
            if (d2) for (int k = 5; k <= 25; k += 10) { p.t2 = TURN[i] + k; fly(b, p); }
        }
    }
}
static void launch(Body b, int vy, int push, int tricks) {
    b.vy = vy;
    Plan p = { 0 }; p.push = push;
    if (vy < 0) for (int h = 0; h < 3; h++) { p.hold = h == 0 ? 3 : h == 1 ? 9 : 999; steer(b, p); }
    else steer(b, p);
    if (!tricks) return;
    p.hold = 999;
    int jumps = 1 + !!(can & WINGS) - !!push; // the kick itself spends one
    for (int kind = 1; !quick && kind <= 1 + jumps && kind <= 2; kind++) {
        if (kind == 1 && !(can & DASH)) continue;
        p.kind = kind;
        for (p.special = push ? 9 : 2; p.special <= 40; p.special += 4)
            for (int d1 = -1; d1 <= 1; d1++) for (int aim = -1; aim <= 1; aim++) {
                if (kind == 1 && !aim) continue;
                p.aim = aim; p.d1 = d1; p.t1 = p.special + (kind == 1 ? 12 : 0); p.d2 = aim;
                for (int k = 0; k < 6; k++) { p.t2 = p.t1 + 1 + k * 8; fly(b, p); }
                p.t2 = 999; fly(b, p);
                if (kind == 2) for (int k = 4; k < 24; k += 6) { p.t1 = p.special + k; p.t2 = 999; fly(b, p); }
            }
    }
    if (!jumps) return;
    // Chase distance under a low ceiling: press again just before falling
    // past the lip, then dash on the way down to reset the fall speed.
    if (can & DASH) for (int d = -1; d <= 1; d += 2) {
        p.kind = 2; p.d1 = p.aim = d; p.t1 = 999;
        for (p.special = 10; p.special <= 40; p.special += 2)
            for (p.dash = p.special + 5; p.dash <= p.special + 28; p.dash += 2)
                fly(b, p);
    }
    // Link the presses at the peaks, leaving a frame to release A before each.
    p.kind = 2;
    for (int count = 1; count <= jumps; count++) {
        p.special = vy == jump_v ? 19 : 16;
        p.again = count == 2 ? p.special + 16 : 0;
        p.dash = 0;
        steer(b, p);
        if (can & DASH) for (int d = -1; d <= 1; d += 2) {
            p.aim = d;
            p.dash = p.special + count * 16;
            steer(b, p);
        }
    }
}

static void walk(int n) {  // steps, rolls and falls common to both answers; edges only
    int low = n >= LOW, px = n & 255, py = (n >> 8 & 15) * 16;
    now = 13;  // a pixel at a run
    for (int d = -1; d <= 1; d += 2) {
        if (px <= 0 && d < 0) { edge(EXIT + LEFT); continue; }
        if (px >= (W - 1) * 16 && d > 0) { edge(EXIT + RIGHT); continue; }
        if (side_blocked(px, py, d, 1)) continue;
        int x = px + d, tall = fits(x, py, 0);
        if (onfoot && !low && !tall) continue;
        if (touches(x, py, !tall, HAZARD)) continue;
        if (feet(x, py)) edge((py >> 4 << 8 | x) + (tall ? 0 : LOW));
    }
}

static void expand(int n) {
    if (done[n]) return;
    done[n] = 1; tick++; cur_n = 0;
    if (n >= EXIT) return;
    Body b = { 0 };
    if (n >= CLING) {
        int c = n - CLING, side = c >> 16;
        b.py = c >> 8 & 255; b.px = c & 255;
        launch(b, jump_v, side ? -1 : 1, 1);
        launch(b, 0, 0, 1);
    } else {
        int low = n >= LOW;
        b.px = n & 255; b.py = (n >> 8 & 15) * 16; b.low = low;
        walk(n);
        for (int d = -1; d <= 1; d += 2) {
            if (side_blocked(b.px, b.py, d, 1) || feet(b.px + d, b.py)) continue;
            Body e = b; e.px += d; e.face = d; e.speed = run_cap;
            if (!low && side_blocked(b.px, b.py, d, 0)) e.low = 1;
            if (onfoot && !low && e.low) continue;
            launch(e, 0, 0, !low);
            if (!low && !e.low && !touches(e.px, e.py, 0, HAZARD))
                launch(e, jump_v, 0, 1);  // first coyote frame, already at a run
        }
        if (!low && b.px % (quick ? 16 : 2) == 0) {
            launch(b, jump_v, 0, 1);
            if (!onfoot && feet(b.px, b.py) == 1) { Body e = b; e.py++; launch(e, 0, 0, 1); }
        }
    }
    out_[n] = malloc(sizeof(int) * (cur_n + 1)); memcpy(out_[n], cur, sizeof(int) * cur_n); out_n[n] = cur_n;
    took[n] = malloc(sizeof(int) * (cur_n + 1)); memcpy(took[n], cur_t, sizeof(int) * cur_n);
}

// Everything reachable from `starts`. seen[] is not cleared, so calls add up.
static int queue[NODES];
int explore(const int *starts, int n, u8 *seen) {
    int a = 0, z = 0;
    for (int i = 0; i < n; i++) if (!seen[starts[i]]) { seen[starts[i]] = 1; queue[z++] = starts[i]; }
    while (a < z) {
        int v = queue[a++]; expand(v);
        for (int i = 0; i < out_n[v]; i++) { int t = out_[v][i]; if (!seen[t]) { seen[t] = 1; queue[z++] = t; } }
    }
    return z;
}
// Sixteenths of a frame from `start` to each node within `limit`, or -1.
void fastest(int start, int limit, int *when) {
    static u8 shut[NODES]; memset(shut, 0, sizeof shut);
    for (int i = 0; i < NODES; i++) when[i] = -1;
    when[start] = 0;
    for (int v = start; v >= 0; ) {
        shut[v] = 1;
        if (v < EXIT) { expand(v); for (int i = 0; i < out_n[v]; i++) { int t = out_[v][i], w = when[v] + took[v][i]; if (w <= limit && (when[t] < 0 || w < when[t])) when[t] = w; } }
        v = -1;
        for (int i = 0; i < NODES; i++) if (when[i] >= 0 && !shut[i] && (v < 0 || when[i] < when[v])) v = i;
    }
}
// Everything already expanded that can reach a node of `goals`.
void backward(const int *goals, int n, u8 *seen) {
    static int *in_[NODES]; static int in_n[NODES];
    memset(in_n, 0, sizeof in_n);
    for (int v = 0; v < NODES; v++) for (int i = 0; i < out_n[v]; i++) in_n[out_[v][i]]++;
    for (int v = 0; v < NODES; v++) { in_[v] = in_n[v] ? malloc(sizeof(int) * in_n[v]) : 0; in_n[v] = 0; }
    for (int v = 0; v < NODES; v++) for (int i = 0; i < out_n[v]; i++) { int t = out_[v][i]; in_[t][in_n[t]++] = v; }
    int a = 0, z = 0;
    for (int i = 0; i < n; i++) if (!seen[goals[i]]) { seen[goals[i]] = 1; queue[z++] = goals[i]; }
    while (a < z) { int v = queue[a++]; for (int i = 0; i < in_n[v]; i++) if (!seen[in_[v][i]]) { seen[in_[v][i]] = 1; queue[z++] = in_[v][i]; } }
    for (int v = 0; v < NODES; v++) free(in_[v]);
}
// Where a fall or a hop out of a doorway ends: from (px, py) at speed vy, steered any way. Fills nodes, returns how many.
int arrive(int px, int py, int vy, int *nodes) {
    Body b = { 0 }; b.px = px; b.py = py; tick++; cur_n = 0;
    b.vy = vy; Plan p = { 0 }; p.hold = 999; steer(b, p);
    memcpy(nodes, cur, sizeof(int) * cur_n);
    return cur_n;
}
int can_stand(int px, int py) { return fits(px, py, 0) && feet(px, py) && !touches(px, py, 0, HAZARD); }
// A superset for trap checks: every safe standing or rolling position,
// including disconnected islands. If this fails Python tries the actual flood.
int footing(int *nodes) {
    int n = 0;
    for (int row = 0; row < H; row++) for (int px = 0; px <= (W - 1) * 16; px++) {
        int py = row * 16, low = !fits(px, py, 0);
        if (feet(px, py) && fits(px, py, 1) && !touches(px, py, low, HAZARD))
            nodes[n++] = (row << 8 | px) + (low ? LOW : 0);
    }
    return n;
}
int steps_from(int n, int *nodes) { expand(n); memcpy(nodes, out_[n], sizeof(int) * out_n[n]); return out_n[n]; }

// ---- the generous answer ----
// A flight's state is (abilities spent, x in steps of 25/16 px, or of 5/16 px when `fine`, y in 1/16 px); keep the best speed separately on the way up and down.
// Merging them can erase the descent onto a one-way ledge.
enum { STEPS = 832, SKY = 4096 };
static u8 best[2][6][STEPS][SKY];
typedef struct { short k, y; signed char vy; u8 used; } Air;
static Air *ring; static unsigned head, tail; enum { RING = 1 << 22 };
static int stride = 1;  // steps a frame: 1, or 5 when fine
static int px_of(int k) { return stride == 5 ? k * 5 >> 4 : (k * 25 + 8) >> 4; }
static int k_of(int px) { return stride == 5 ? (px * 16 + 4) / 5 : (px * 16 + 12) / 25; }
// Dash probes revisit the same pixels hundreds of times.
static u8 clear[STEPS][256], grips[STEPS][256];
static void push(int used, int k, int y, int vy) {
    if (k < 0 || k >= STEPS || y < 0 || y >= SKY) return;
    if (clear[k][y >> 4] != 2) return;
    u8 score = 100 - vy;
    if (best[vy < 0][used][k][y] >= score) return;
    best[vy < 0][used][k][y] = score;
    if (tail - head >= RING) abort();
    ring[tail++ & (RING - 1)] = (Air){ k, y, vy, used };
}
static u8 *gen_seen; static int gen_q[NODES], gen_a, gen_z;
static void got(int n) {
    if (n < CLING && touches(n & 255, (n >> 8 & 15) * 16, n >= LOW, HAZARD)) return;  // burnt, and back on safe ground
    if (!gen_seen[n]) { gen_seen[n] = 1; gen_q[gen_z++] = n; } }
static int pogo_below(int px, int py) {
    for (int y = py + 14; y <= py + 28; y += 7) for (int x = px; x <= px + 15; x += 5) {
        int cx = x >> 4, cy = y >> 4;
        if (cx < W && cy < H && (mark[cy][cx] & 1)) return 1;
    }
    return 0;
}
// Out of a dash on the ground he leaps faster than he runs, which is the one thing the steps above can't say. So the fast
// part is played frame by frame: `speed` in sixteenths comes down by 2 a frame to the kill rush's. Each frame is handed to
// the flood too, and may let go of the jump, bounce or beat his wings, which keeps the speed. A room with something meant
// for the dash's gift is SHORT for whoever hasn't got it: there a leap spends the jump in the air, and
// a bounce its speed.
enum { LEAP = -52, LEAP_SPEED = 60 };
static u8 rushed[1 << 26];
static int open_at(int x, int y) {
    return x >= 0 && x <= (W - 1) * 16 && fits(x, y, 0) && at(x + 5, y + 13) != HAZARD && at(x + 10, y + 13) != HAZARD
        && at(x + 5, y) != HAZARD && at(x + 10, y) != HAZARD;
}
static void rush(int fx, int y, int vy, int speed, int used, int d) {
    enum { TOP = 25 };
    while (speed > TOP) {
        int px = fx >> 4, py = y >> 4;
        unsigned id = px | py << 8 | (vy + 64) / 4 << 16 | (speed - TOP) / 5 << 21 | (used / 2) << 24;
        if (rushed[id] & (d > 0 ? 1 : 2)) return;
        rushed[id] |= d > 0 ? 1 : 2;
        for (int i = 0; i <= (stride == 1); i++) push(used, k_of(px) + i * d, y, vy);
        if (used / 2 < 1 + !!(can & WINGS)) rush(fx, y, -61, speed, used + 2, d);
        if (vy >= 0 && !(can & SHORT) && pogo_below(px, py)) rush(fx, y, -50, speed, 0, d);
        if (vy < 0) rush(fx, y, vy + 5 > 0 ? 0 : vy + 5, speed, used, d);
        for (int to = fx + d * speed; fx >> 4 != to >> 4; fx += 16 * d) {
            int x = (fx >> 4) + d;
            if (x <= 0) got(EXIT + LEFT);
            if (x >= (W - 1) * 16 - 1) got(EXIT + RIGHT);
            if (!open_at(x, y >> 4)) return;
        }
        fx = (fx & ~15) + ((fx + d * speed) & 15);
        speed -= 2;
        vy += 3; if (vy > 40) vy = 40;
        for (int left = abs(vy); left > 0; left--) {
            int x = fx >> 4;
            if (vy > 0 && !(y & 15) && feet(x, y >> 4)) { got((y >> 8 << 8) | x); return; }
            if (y >> 4 >= (H - 1) * 16) { got(EXIT + DOWN); return; }
            if (vy < 0 && y >> 4 < 6) { got(EXIT + UP); return; }
            if (vy < 0 && !(y & 15) && head_blocked(x, y >> 4, 0)) {
                push(used, k_of(x), y, 0);  // a bump costs him the speed
                // A corner that only just clips slips past, up to 4 px either way.
                int l = solid(x + 4, (y >> 4) - 7), r = solid(x + 11, (y >> 4) - 7), n = l ? 16 - ((x + 3) & 15) : ((x + 12) & 15) + 1;
                if ((l && r) || n > 4) return;
                fx += l ? n * 16 : -n * 16;
            }
            y += vy > 0 ? 1 : -1;
            if (!(y & 15) && !open_at(x, y >> 4)) return;
        }
    }
}
static void ground(int n, int hop) {
    int px = n & 255, py = (n >> 8 & 15) * 16, low = n >= LOW;
    if (!low) for (int k = k_of(px), once = 1; once; once = 0) {
        push(0, k, py * 16, hop); 
        for (int d = -1; d <= 1 && hop == -61; d += 2) rush(px * 16, py * 16, LEAP, LEAP_SPEED, can & SHORT ? 2 : 0, d);
        if (feet(px, py) == 1) push(0, k, py * 16 + 16, 0);
        for (int d = -1; d <= 1; d += 2) if (!side_blocked(px, py, d, 0) && !feet(px + d, py))
            for (int j = 0; j <= 8; j++) {
                int q = k + d * j * stride; if (q < 0 || q >= STEPS || !fits(px_of(q), py, 0)) break;
                push(0, q, py * 16 + 3 * j * (j + 1) / 2, hop == -61 ? hop : 0);
                if (hop == -61) rush(px_of(q) * 16, py * 16 + 3 * j * (j + 1) / 2, LEAP, LEAP_SPEED, can & SHORT ? 2 : 0, d);
            }
    }
    tick++; cur_n = 0; walk(n);
    for (int d = -1; d <= 1; d += 2) {
        if (side_blocked(px, py, d, 1) || feet(px + d, py)) continue;
        Body b = { 0 }; b.px = px + d; b.py = py; b.face = d; b.speed = run_cap; b.low = !fits(px + d, py, 0);
        if (b.low) { Plan p = { 0 }; steer(b, p); }
    }
    for (int i = 0; i < cur_n; i++) got(cur[i]);
}
void flood(const int *starts, int n, int drop_px, int drop_py, int drop_vy, u8 *seen, int fine) {
    stride = fine ? 5 : 1;
    for (int k = 0; k < STEPS; k++) {
        int x = px_of(k);
        for (int y = 0; y < 256; y++) {
            grips[k][y] = 0;
            clear[k][y] = x > (W - 1) * 16 || !fits(x, y, 0) ? 0 :
                at(x + 5, y + 13) == HAZARD || at(x + 10, y + 13) == HAZARD ||
                at(x + 5, y) == HAZARD || at(x + 10, y) == HAZARD ? 1 : 2;
            if (clear[k][y] != 2) continue;
            for (int d = -1; d <= 1; d += 2)
                if (wall(x, y, d, 0) || wall(x, y, d, 3 + (stride == 1)))
                    grips[k][y] |= d > 0 ? 2 : 1;
        }
    }
    if (!ring) ring = malloc(sizeof(Air) * RING);
    gen_seen = seen; gen_a = gen_z = 0;
    for (int hop = -64; hop <= -61; hop += 3) {
        memset(best, 0, sizeof best); memset(rushed, 0, sizeof rushed); head = tail = 0; gen_a = 0; gen_z = 0;
        for (int i = 0; i < NODES; i++) if (seen[i]) gen_q[gen_z++] = i;
        for (int i = 0; i < n; i++) got(starts[i]);
        if (drop_px >= 0) push(0, k_of(drop_px), drop_py * 16, drop_vy);
        while (gen_a < gen_z || head != tail) {
            if (gen_a < gen_z) { int v = gen_q[gen_a++]; if (v < CLING) ground(v, hop); continue; }
            Air s = ring[head++ & (RING - 1)];
            if (best[s.vy < 0][s.used][s.k][s.y] != (u8)(100 - s.vy)) continue;
            int px = px_of(s.k), py = s.y >> 4;
            if (px <= 0) got(EXIT + LEFT);
            if (px >= (W - 1) * 16 - 1) got(EXIT + RIGHT);
            int vy = s.vy, used = s.used;
            if (vy >= 0 && pogo_below(px, py)) push(0, s.k, s.y, -50);
            // Bit zero spends the dash. Each press spends two units, even without WINGS.
            if (used / 2 < 1 + !!(can & WINGS)) push(used + 2, s.k, s.y, -61);
            for (int d = -1; d <= 1; d += 2) {
                // A coarse step can stop one pixel short of the wall. Lift on
                // either half of the arc, only onto solid, safe footing.
                if ((py & 15) && (py & 15) <= 8) {
                    int top = py & ~15;
                    for (int i = 0; i <= (stride == 1); i++) {
                        int x = px + d * i, wall = d > 0 ? x + 13 : x + 2;
                        int on = x + d * 2;
                        if (on >= 0 && on <= (W - 1) * 16 && solid(wall, top + 16)
                            && fits(x, py, 0) && fits(on, top, 0) && feet(on, top) == 2)
                            got((top >> 4 << 8) | on);
                    }
                }
                if (vy >= -16 && (grips[s.k][py] & (d > 0 ? 2 : 1))) {
                    // Allow a fresh slow slide or release. With CLING a touch
                    // also restores every air action. A kick is a normal air
                    // jump with up to six extra pixels away (wall_reach.py).
                    int fresh = (can & HOLD) ? 0 : used;
                    if (fresh != used || vy > 5) push(fresh, s.k, s.y, vy > 5 ? 5 : vy);
                    if (fresh / 2 < 1 + !!(can & WINGS)) {
                        push(fresh + 2, s.k, s.y, -61);
                        for (int j = 1; j <= 4 * stride; j++) {
                            int q = s.k - d * j;
                            if (q < 0 || q >= STEPS || clear[q][py] != 2) break;
                            push(fresh + 2, q, s.y, -61);
                        }
                    }
                }
                if ((can & DASH) && !(used & 1)) for (int j = 1; j <= 31 * stride; j++) {
                    int q = s.k + d * j; if (q < 0 || q >= STEPS || !clear[q][py]) break;
                    push(used | 1, q, s.y, 0);
                }
            }
            for (int cut = 0; cut < (vy < 0 ? 2 : 1); cut++) for (int d = -1; d <= 1; d++) {
                int k = s.k + d * stride; if (k < 0 || k >= STEPS) continue;
                int x = px_of(k); if (!clear[k][py]) continue;
                int v = vy + (cut ? 5 : 3); if (v > 40) v = 40;
                int y = s.y, left = v, stop = 0;
                while (left > 0) {
                    int step = 16 - (y & 15); if (step > left) step = left;
                    int now = y >> 4;
                    if ((y & 15) == 0 && (feet(x, now) || (stride == 1 && (feet(x + 1, now) || feet(x > 0 ? x - 1 : 0, now))))) {
                        int on = feet(x, now) ? x : feet(x + 1, now) ? x + 1 : x - 1;
                        if (fits(on, now, 0)) { got((now >> 4 << 8) | on); stop = 1; break; }
                    }
                    if (now >= (H - 1) * 16) { got(EXIT + DOWN); stop = 1; break; }
                    y += step; left -= step;
                }
                while (left < 0) {
                    int step = (y & 15) ? (y & 15) : 16; if (step > -left) step = -left;
                    if ((y - step) >> 4 < 6) { got(EXIT + UP); stop = 1; break; }
                    if (head_blocked(x, (y + 15) >> 4, 0) && (y & 15) == 0) { v = 0; break; }
                    y -= step; left += step;
                }
                if (!stop) push(used, k, y, v);
            }
        }
    }
}
