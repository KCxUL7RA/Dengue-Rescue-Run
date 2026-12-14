"""
DENGUE DASH - Ali runs from the dengue mosquito.

Ali runs along 3 lanes. The mosquito chases at a constant speed.
Health decisions appear as GATES down the road: one choice per lane.
The question shows at the top while the gate approaches, and Ali chooses
by running through the gate in his lane. The game never freezes for it.
  correct gate -> Ali speeds up      wrong gate -> Ali slows down
At the end of each day a diary card can explain every choice properly
(switched off for now: set SHOW_DIARY = True to turn it on).
If the mosquito catches Ali (distance <= 0) he is bitten and loses.
If Ali survives all 5 days he wins.

Day lengths (seconds): Day 1 = 10, Day 2 = 10, Day 3 = 15, Day 4 = 15, Day 5 = 20

Controls:  UP/DOWN (or W/S) change lane (and pick a gate)
           SPACE = start / continue after the diary   R = restart   ESC = quit
Requires:  pip install pygame
"""
import math
import random
import sys

import pygame

# ----------------------------------------------------------------- settings
W, H = 960, 540
FPS = 60

LANES = 3
LANE_TOP, LANE_H = 170, 105
PLAYER_X = 380
PX_PER_UNIT = 11                      # pixels per world unit

DAY_LENGTHS = [10, 10, 15, 15, 20]    # seconds per day
BASE_SPEED = 10.0                     # Ali's starting speed (units/second)
MOSQUITO_SPEED = 10.0                 # constant, never changes
START_GAP = 28.0                      # starting distance between them
CORRECT_BOOST = 1.5                   # speed gained for a correct decision
WRONG_PENALTY = 1.5                   # speed lost for a wrong decision
MIN_SPEED, MAX_SPEED = 3.0, 20.0
STUMBLE_TIME, STUMBLE_FACTOR = 0.8, 0.5   # hitting stagnant water

GATE_TIME = 4.0          # roughly how many seconds the gate takes to reach Ali
GATE_MIN_DIST = 30.0     # never place a gate closer than this (world units)
GATE_EARLIEST = 2.0      # no gate in the first seconds of a day (day banner)
GATE_CLEAR = 7.0         # no puddles this close to a gate
CAPTION_TIME = 2.5       # how long the result caption stays on screen
SHOW_DIARY = False       # end-of-day diary card (off for now; set True to bring it back)

# ---------------------------------------------------------------- decisions
# "at" = fraction of the day when Ali should reach the gate.
# Each option: (sign text, is_correct, short caption, full diary explanation)
# The three options are shuffled into the three lanes on every run.
DECISIONS = [
    dict(topic="Seeking care", day=1, at=0.6,
         title="Day 1: High fever and a pounding headache",
         why="The fever has just started. Early medical advice matters most now.",
         options=[
             ("Clinic: see a doctor", True,
              "Right call! A doctor can test for dengue.",
              "A doctor can confirm dengue with a blood test and tell Ali which warning signs to watch for. "
              "Early testing helps."),
             ("Herbal stall: papaya leaf", False,
              "Papaya leaf is not a proven dengue cure.",
              "Papaya leaf extract is not a proven dengue treatment. Relying on it delays real medical care."),
             ("Ignore it, keep going", False,
              "Ignoring a high fever delays care.",
              "A sudden high fever with a pounding headache in dengue season needs checking. "
              "Ignoring it means nobody is watching for danger signs."),
         ]),
    dict(topic="Rest", day=2, at=0.6,
         title="Day 2: Ali feels weak, but there is a class at uni",
         why="Fever and weakness peak. The body needs rest, and going out puts others at risk.",
         options=[
             ("Home: rest and fluids", True,
              "Rest and fluids help Ali recover.",
              "Rest and plenty of fluids help recovery. Paracetamol (not ibuprofen or aspirin) can ease the fever. "
              "Staying home also means fewer mosquitoes bite him and carry the virus on."),
             ("Uni: go to class", False,
              "Pushing through slows recovery.",
              "Pushing through weakness slows recovery, and mosquitoes that bite an infected person "
              "can pick up the virus and spread it to others."),
             ("Gym: sweat it out", False,
              "You can't sweat out dengue.",
              "You can't sweat out dengue. Hard exercise with a fever adds to fluid loss "
              "just when Ali most needs to stay hydrated."),
         ]),
    dict(topic="Bite prevention", day=3, at=0.55,
         title="Day 3: Mosquitoes are buzzing around the house",
         why="An infected person can still pass the virus to mosquitoes, so bites must be prevented.",
         options=[
             ("Cover up + repellent", True,
              "Covered skin means fewer bites.",
              "Aedes mosquitoes bite in the daytime and love ankles and legs. Long clothes and repellent "
              "reduce bites, so the virus isn't passed on."),
             ("Shorts and bare feet", False,
              "Bare skin is an open invitation.",
              "Exposed skin makes it easy for mosquitoes to bite, and a mosquito that bites Ali now "
              "can carry dengue to his family."),
             ("Open doors, no screens", False,
              "Open doors let mosquitoes in.",
              "Without screens or nets, mosquitoes fly straight in. Aedes bites mostly in the daytime, "
              "so doors, screens and nets matter all day."),
         ]),
    dict(topic="Fever drops", day=4, at=0.55,
         title="Day 4: The fever is gone and Ali feels great!",
         why="The fever falls. This is exactly when the critical phase can begin.",
         options=[
             ("Rest, fluids, doctor check", True,
              "Smart! The danger isn't over yet.",
              "The critical phase can begin as the fever drops. Keep drinking fluids and keep "
              "follow-up blood tests so the doctor can watch the platelets."),
             ("Back to normal life", False,
              "Feeling better can be misleading.",
              "Dengue can turn serious right when the fever falls. 'Feeling better' can be "
              "misleading around days 3 to 7."),
             ("Skip the blood test", False,
              "Skipping checks hides danger.",
              "Follow-up blood tests track platelets and signs of plasma leakage. Skipping them can "
              "hide a serious turn until it is late."),
         ]),
    dict(topic="Warning signs", day=5, at=0.35,
         title="Day 5: Severe stomach pain and repeated vomiting",
         why="Warning signs can appear now. Every hour counts.",
         options=[
             ("Hospital, right now", True,
              "Yes! Warning signs need urgent care.",
              "Severe belly pain and repeated vomiting are dengue warning signs. They need urgent "
              "hospital care, where fluids can be given and monitored."),
             ("Ibuprofen and wait", False,
              "Ibuprofen raises bleeding risk.",
              "These are warning signs, so waiting is dangerous. Painkillers like ibuprofen and "
              "aspirin also raise bleeding risk in dengue."),
             ("Sleep it off", False,
              "Warning signs can't wait till morning.",
              "Severe stomach pain and repeated vomiting can mean dengue is becoming severe. "
              "Every hour counts, so sleeping on it is risky."),
         ]),
    dict(topic="Prevention", day=5, at=0.75,
         title="Day 5: Water has collected in flower pots outside",
         why="Recovery is the time to stop the next infection by removing breeding sites.",
         options=[
             ("Empty and scrub pots", True,
              "Breeding site destroyed!",
              "Aedes lays eggs just above the water line in clean standing water. Emptying and "
              "scrubbing removes the eggs and breaks the life cycle."),
             ("Ignore it", False,
              "Standing water breeds mosquitoes.",
              "Standing water is where mosquitoes breed. In about a week, eggs in one pot can "
              "become a new swarm of biting adults."),
             ("Just spray the air", False,
              "Spray misses the eggs in the water.",
              "Spraying kills some adult mosquitoes, but the eggs and larvae in the water survive. "
              "Remove the water itself."),
         ]),
]


PHASES = ["Fever phase", "Fever phase", "Fever phase",
          "Fever drops: critical phase may begin", "Critical phase: warning signs"]


# --------------------------------------------------------------- game logic
class Game:
    """All rules live here (no drawing), so the logic is easy to test."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.state = "title"          # title, run, diary, won, lost
        self.reset()

    def reset(self):
        self.day = 0                  # 0-based index into DAY_LENGTHS
        self.day_t = 0.0
        self.total_t = 0.0
        self.pos = START_GAP          # Ali's position in the world
        self.mpos = 0.0               # mosquito's position
        self.boost = 0.0              # sum of decision effects on speed
        self.stumble_t = 0.0
        self.lane = 1
        self.lane_vis = 1.0           # smoothed lanes, for drawing only
        self.m_lane_vis = 1.0
        self.obstacles = []
        self.next_spawn = self.pos + 25
        self.hits = 0
        self.history = []             # one dict per gate passed (see _pass_gate)
        self.gates = []               # gates still on screen
        self.active = None            # the gate Ali has not reached yet
        self.caption = None           # (correct, short text)
        self.caption_t = 0.0
        self.gate_events = 0          # counts gates passed, for effects
        self.banner_t = 2.0
        self.queue = self._queue_for_day(0)

    def start(self):
        self.reset()
        self.state = "run"

    def _queue_for_day(self, d):
        return sorted((x for x in DECISIONS if x["day"] == d + 1), key=lambda x: x["at"])

    # ---- derived values
    @property
    def gap(self):
        return self.pos - self.mpos

    @property
    def base_speed(self):
        return max(MIN_SPEED, min(MAX_SPEED, BASE_SPEED + self.boost))

    @property
    def speed(self):
        return self.base_speed * (STUMBLE_FACTOR if self.stumble_t > 0 else 1.0)

    def day_entries(self, day=None):
        d = (self.day if day is None else day) + 1
        return [h for h in self.history if h["day"] == d]

    # ---- player input
    def move(self, step):
        if self.state == "run":
            self.lane = max(0, min(LANES - 1, self.lane + step))

    def continue_day(self):
        """Leave the diary card and start the next day (or win)."""
        if self.state != "diary":
            return
        self.day += 1
        if self.day >= len(DAY_LENGTHS):
            self.state = "won"
            return
        self.day_t = 0.0
        self.queue = self._queue_for_day(self.day)
        self.banner_t = 2.0
        self.state = "run"

    # ---- simulation step
    def update(self, dt):
        # visual smoothing happens in every state
        self.lane_vis += (self.lane - self.lane_vis) * min(1.0, dt * 14)
        self.m_lane_vis += (self.lane - self.m_lane_vis) * min(1.0, dt * 3)
        if self.state != "run":
            return

        self.total_t += dt
        self.day_t += dt
        self.banner_t = max(0.0, self.banner_t - dt)
        self.caption_t = max(0.0, self.caption_t - dt)
        self.stumble_t = max(0.0, self.stumble_t - dt)
        self.pos += self.speed * dt
        self.mpos += MOSQUITO_SPEED * dt

        self._spawn_gate()
        self._obstacles()
        if self.active and self.pos >= self.active["x"]:
            self._pass_gate()
        self.gates = [gt for gt in self.gates if gt["x"] > self.pos - 15]

        if self.gap <= 0:                      # the mosquito bites!
            self.state = "lost"
            return

        # the day only ends once its gates are done, then the diary card shows
        if self.day_t >= DAY_LENGTHS[self.day] and not self.queue and self.active is None:
            self.state = "diary"
            if not SHOW_DIARY:                 # skip the card and go straight on
                self.continue_day()

    def _spawn_gate(self):
        if self.active or not self.queue:
            return
        d = self.queue[0]
        if self.day_t < max(GATE_EARLIEST, d["at"] * DAY_LENGTHS[self.day] - GATE_TIME):
            return
        self.queue.pop(0)
        x = self.pos + max(GATE_MIN_DIST, self.base_speed * GATE_TIME)
        gate = {"d": d, "x": x, "lanes": self.rng.sample(d["options"], LANES), "chosen": None}
        self.gates.append(gate)
        self.active = gate
        self.obstacles = [o for o in self.obstacles if abs(o["x"] - x) >= GATE_CLEAR]

    def _pass_gate(self):
        gate, self.active = self.active, None
        sign, correct, caption, explanation = gate["lanes"][self.lane]
        gate["chosen"] = self.lane
        self.boost += CORRECT_BOOST if correct else -WRONG_PENALTY
        best = next(o[0] for o in gate["d"]["options"] if o[1])
        self.history.append({"day": gate["d"]["day"], "topic": gate["d"]["topic"],
                             "title": gate["d"]["title"], "why": gate["d"]["why"],
                             "choice": sign, "correct": correct, "best": best,
                             "explanation": explanation})
        self.caption = (correct, caption)
        self.caption_t = CAPTION_TIME
        self.gate_events += 1

    def _obstacles(self):
        while self.next_spawn < self.pos + 55:
            x = self.next_spawn
            if not (self.active and abs(x - self.active["x"]) < GATE_CLEAR):
                self.obstacles.append({"x": x, "lane": self.rng.randrange(LANES)})
            self.next_spawn += self.rng.uniform(6, 11)
        for o in self.obstacles[:]:
            if o["x"] < self.pos - 12:
                self.obstacles.remove(o)
            elif o["lane"] == self.lane and abs(o["x"] - self.pos) < 2.0:
                self.obstacles.remove(o)       # stagnant water slows Ali briefly
                self.stumble_t = STUMBLE_TIME
                self.hits += 1


# ------------------------------------------------------------------ drawing
NAVY, TEXT, DIM = (20, 40, 75), (25, 35, 60), (95, 105, 125)
GOOD, BAD, AMBER = (44, 140, 80), (200, 55, 50), (240, 190, 70)


def lane_y(v):
    return LANE_TOP + (v + 0.5) * LANE_H


def scale(v):                       # lanes further up the screen look further away
    return 0.9 + 0.12 * v


def feet_y(v):
    return lane_y(v) + 30


def wrap(txt, font, width):
    lines, line = [], ""
    for w in txt.split():
        t = (line + " " + w).strip()
        if font.size(t)[0] <= width or not line:
            line = t
        else:
            lines.append(line)
            line = w
    return lines + [line]


def text(surf, font, msg, pos, color=TEXT, center=False):
    img = font.render(msg, True, color)
    surf.blit(img, img.get_rect(center=pos) if center else img.get_rect(topleft=pos))


def rpanel(surf, rect, color, radius=14, border=None):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, color, s.get_rect(), border_radius=radius)
    surf.blit(s, rect.topleft)
    if border:
        pygame.draw.rect(surf, border, rect, 2, border_radius=radius)


def shadow(surf, cx, cy, w, h, a=70):
    s = pygame.Surface((max(2, int(w)), max(2, int(h))), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, a), s.get_rect())
    surf.blit(s, (cx - w / 2, cy - h / 2))


def tick(surf, cx, cy, r, color):
    pygame.draw.lines(surf, color, False, [(cx - r, cy), (cx - r * .3, cy + r * .7), (cx + r, cy - r * .7)], 5)


def cross(surf, cx, cy, r, color):
    pygame.draw.line(surf, color, (cx - r, cy - r), (cx + r, cy + r), 5)
    pygame.draw.line(surf, color, (cx - r, cy + r), (cx + r, cy - r), 5)


class Assets:
    """Pre-rendered scenery so the game stays fast."""

    def __init__(self):
        r = random.Random(7)
        self.sky = pygame.Surface((W, 170))
        for y in range(170):
            k = y / 170
            pygame.draw.line(self.sky, (int(110 + 95 * k), int(172 + 60 * k), int(232 + 16 * k)), (0, y), (W, y))
        self.clouds = [(r.randint(0, W), r.randint(15, 80), r.randint(70, 130)) for _ in range(5)]
        # distant skyline
        self.skyline = pygame.Surface((W, 90), pygame.SRCALPHA)
        x = 0
        while x < W:
            bw, bh = r.randint(40, 90), r.randint(30, 80)
            bw = min(bw, W - x)
            pygame.draw.rect(self.skyline, (150, 172, 200, 255), (x, 90 - bh, bw, bh))
            for wy in range(90 - bh + 6, 84, 12):
                for wx in range(x + 6, x + bw - 8, 14):
                    pygame.draw.rect(self.skyline, (185, 205, 225), (wx, wy, 6, 6))
            x += bw
        # row of houses and trees
        self.houses = pygame.Surface((1200, 120), pygame.SRCALPHA)
        pal = [(233, 214, 180), (214, 180, 160), (190, 205, 215), (235, 225, 200), (205, 190, 170)]
        roofs = [(150, 75, 60), (110, 90, 100), (90, 110, 130)]
        x = 0
        while x < 1030:
            hw, hh = r.randint(150, 200), r.randint(62, 90)
            wall, roof = r.choice(pal), r.choice(roofs)
            top = 120 - hh
            pygame.draw.rect(self.houses, wall, (x, top, hw, hh))
            if r.random() < .6:
                pygame.draw.polygon(self.houses, roof, [(x - 8, top), (x + hw / 2, top - 30), (x + hw + 8, top)])
            else:
                pygame.draw.rect(self.houses, roof, (x - 5, top - 8, hw + 10, 10))
            for wx in (x + 20, x + hw - 50):
                pygame.draw.rect(self.houses, (120, 160, 190), (wx, top + 14, 30, 26))
                pygame.draw.rect(self.houses, (70, 70, 80), (wx, top + 14, 30, 26), 2)
            pygame.draw.rect(self.houses, (110, 80, 60), (x + hw / 2 - 11, 120 - 40, 22, 40))
            pygame.draw.rect(self.houses, (90, 95, 105), (x, 108, hw, 3))                      # fence rail
            x += hw
            if r.random() < .7:                                                              # tree
                pygame.draw.rect(self.houses, (100, 70, 50), (x + 14, 80, 8, 40))
                for dx, dy, rad in ((18, 70, 26), (4, 82, 18), (32, 82, 18)):
                    pygame.draw.circle(self.houses, (60, 130, 70), (x + dx, dy), rad)
                x += 50
        # street: pavement, curb, asphalt, speckles
        self.road = pygame.Surface((W, H - 140))
        self.road.fill((72, 76, 84))
        self.road.fill((196, 190, 178), (0, 0, W, 30))
        self.road.fill((150, 146, 138), (0, 24, W, 6))
        bot = LANE_TOP + 3 * LANE_H - 140
        self.road.fill((150, 146, 138), (0, bot, W, 6))
        self.road.fill((196, 190, 178), (0, bot + 6, W, H))
        for _ in range(2500):
            g = r.randint(55, 100)
            self.road.set_at((r.randrange(W), r.randint(30, bot)), (g, g + 3, g + 10))
        for x in range(0, W, 90):
            pygame.draw.line(self.road, (178, 172, 160), (x, 2), (x, 24), 1)
        # vignettes
        self.vig, self.red = (pygame.Surface((W, H), pygame.SRCALPHA) for _ in range(2))
        for i in range(60):
            a = int(110 * (1 - i / 60) ** 2)
            pygame.draw.rect(self.vig, (0, 0, 0, a), (i, i, W - 2 * i, H - 2 * i), 1)
            pygame.draw.rect(self.red, (210, 0, 0, a * 2), (i, i, W - 2 * i, H - 2 * i), 1)


class Effects:
    """Dust, water splashes, gate pops, screen shake (visual only, no game rules)."""

    def __init__(self):
        self.p, self.shake, self.last_hits, self.dust, self.last_state = [], 0.0, 0, 0.0, "title"
        self.rings, self.last_gates = [], 0
        self.rng = random.Random(1)

    def burst(self, x, y, n, color, up):
        for _ in range(n):
            self.p.append({"x": x, "y": y, "vx": self.rng.uniform(-90, 90), "vy": self.rng.uniform(-up, -up / 3),
                           "life": self.rng.uniform(.3, .6), "r": self.rng.uniform(2, 5), "c": color})

    def update(self, dt, g):
        if g.state == "title" or g.gate_events < self.last_gates:     # new run started
            self.last_gates, self.rings = g.gate_events, []
        if g.hits > self.last_hits:
            self.shake = 0.3
            self.burst(PLAYER_X, feet_y(g.lane_vis), 18, (120, 190, 235), 260)
        self.last_hits = g.hits
        if g.gate_events > self.last_gates:                           # Ali ran through a gate
            ok = g.history[-1]["correct"]
            cy = feet_y(g.lane_vis) - 60 * scale(g.lane_vis)
            if ok:
                for col in ((90, 220, 120), (255, 215, 80)):
                    self.burst(PLAYER_X, cy, 22, col, 320)
                self.rings.append({"x": PLAYER_X, "y": cy, "r": 20.0, "life": 0.6, "c": GOOD})
            else:
                self.burst(PLAYER_X, cy, 26, (210, 70, 60), 200)
                self.rings.append({"x": PLAYER_X, "y": cy, "r": 20.0, "life": 0.5, "c": BAD})
                self.shake = 0.35
        self.last_gates = g.gate_events
        if g.state == "lost" and self.last_state != "lost":
            self.shake = 0.5
        self.last_state = g.state
        if g.state == "run":
            self.dust -= dt
            if self.dust <= 0:
                self.dust = 0.05
                self.p.append({"x": PLAYER_X - 12, "y": feet_y(g.lane_vis), "vx": -g.speed * 9, "vy": self.rng.uniform(-25, -5),
                               "life": .5, "r": self.rng.uniform(3, 6), "c": (190, 178, 150)})
        self.shake = max(0.0, self.shake - dt)
        for q in self.p:
            q["x"] += q["vx"] * dt
            q["y"] += q["vy"] * dt
            q["vy"] += 500 * dt if q["c"][2] > 200 else 0
            q["life"] -= dt
        self.p = [q for q in self.p if q["life"] > 0]
        for ring in self.rings:
            ring["r"] += 260 * dt
            ring["life"] -= dt
        self.rings = [ring for ring in self.rings if ring["life"] > 0]

    def offset(self):
        if self.shake <= 0:
            return 0, 0
        return self.rng.randint(-6, 6), self.rng.randint(-4, 4)

    def draw(self, surf):
        for q in self.p:
            pygame.draw.circle(surf, q["c"], (int(q["x"]), int(q["y"])), max(1, int(q["r"] * min(1, q["life"] * 3))))
        for ring in self.rings:
            pygame.draw.circle(surf, ring["c"], (int(ring["x"]), int(ring["y"])), int(ring["r"]),
                               max(1, int(8 * ring["life"])))


def draw_puddle(surf, x, y, s, now):
    w, h = 78 * s, 26 * s
    shadow(surf, x, y + 3 * s, w + 10, h + 6, 50)
    pygame.draw.ellipse(surf, (52, 104, 130), (x - w / 2, y - h / 2, w, h))
    pygame.draw.ellipse(surf, (88, 160, 190), (x - w / 2 + 4, y - h / 2 + 3, w - 8, h - 6))
    pygame.draw.ellipse(surf, (200, 232, 248), (x - w / 4, y - h / 4, w / 3, h / 5))              # sky reflection
    for k in range(2):                                                                            # ripples
        rr = ((now * .6 + k * .5) % 1.0)
        pygame.draw.ellipse(surf, (170, 215, 235), (x + 6 * s - rr * 22 * s, y - rr * 7 * s, rr * 44 * s, rr * 14 * s), 1)


def draw_gate(surf, x, fy, s, label, look, font):
    """One lane of a decision gate: two posts and a sign Ali runs under.
    look: 'open' before Ali reaches it, then 'right', 'wrong' or 'faded'."""
    sw, sh = 176 * s, 50 * s
    top = fy - 104 * s
    fill, ink, edge = {"open": ((250, 244, 226), TEXT, NAVY), "right": (GOOD, (255, 255, 255), (25, 90, 50)),
                       "wrong": (BAD, (255, 255, 255), (120, 30, 30)),
                       "faded": ((205, 205, 200), DIM, (150, 150, 150))}[look]
    shadow(surf, x - 80 * s, fy + 2, 22 * s, 7 * s, 60)
    shadow(surf, x + 80 * s, fy + 2, 22 * s, 7 * s, 60)
    for px in (x - 80 * s, x + 80 * s):                                                           # posts
        pygame.draw.rect(surf, (115, 85, 60), (px - 4 * s, top + sh - 4, 8 * s, fy - top - sh + 4))
        pygame.draw.circle(surf, edge, (int(px), int(top + sh)), max(2, int(5 * s)))
    sign = pygame.Rect(int(x - sw / 2), int(top), int(sw), int(sh))
    pygame.draw.rect(surf, fill, sign, border_radius=int(8 * s))
    pygame.draw.rect(surf, edge, sign, 2, border_radius=int(8 * s))
    lines = wrap(label, font, sw - 14)[:2]
    lh = font.get_linesize()
    y0 = sign.centery - lh * len(lines) / 2 + lh / 2
    for i, ln in enumerate(lines):
        text(surf, font, ln, (sign.centerx, y0 + i * lh), ink, True)


def draw_ali(surf, x, fy, t, s, stumble):
    shadow(surf, x, fy + 2, 60 * s, 14 * s, 80)
    hip = (x, fy - 46 * s)
    skin, trouser, shirt = (241, 194, 125), (38, 48, 80), (70, 130, 210)
    lean = 8 * s if stumble else 0
    for ph in (0, math.pi):                                  # legs
        p = t * 14 + ph
        foot = (x + math.sin(p) * 24 * s + lean, fy - max(0, math.cos(p)) * 15 * s)
        knee = ((hip[0] + foot[0]) / 2 + 9 * s, (hip[1] + foot[1]) / 2 - 3 * s)
        pygame.draw.line(surf, trouser, hip, knee, int(10 * s))
        pygame.draw.line(surf, trouser, knee, foot, int(9 * s))
        pygame.draw.ellipse(surf, (245, 245, 245), (foot[0] - 8 * s, foot[1] - 5 * s, 22 * s, 10 * s))
    pygame.draw.rect(surf, (190, 60, 55), (x - 27 * s + lean, fy - 98 * s, 17 * s, 34 * s), border_radius=int(6 * s))   # backpack
    pygame.draw.rect(surf, shirt, (x - 15 * s + lean, fy - 98 * s, 30 * s, 56 * s), border_radius=int(9 * s))
    pygame.draw.rect(surf, (110, 165, 235), (x - 15 * s + lean, fy - 98 * s, 12 * s, 56 * s), border_radius=int(9 * s))
    sh = (x + lean, fy - 90 * s)
    for ph in (math.pi, 0):                                  # arms
        p = t * 14 + ph
        el = (sh[0] + math.sin(p) * 10 * s + 6 * s, sh[1] + 18 * s)
        hand = (sh[0] + math.sin(p) * 20 * s + 10 * s, sh[1] + 32 * s - abs(math.cos(p)) * 6 * s)
        pygame.draw.line(surf, shirt, sh, el, int(8 * s))
        pygame.draw.line(surf, skin, el, hand, int(6 * s))
    head = (x + 3 * s + lean * 1.5, fy - 114 * s)
    pygame.draw.circle(surf, skin, head, int(15 * s))
    pygame.draw.arc(surf, (28, 28, 30), (head[0] - 17 * s, head[1] - 19 * s, 34 * s, 30 * s), 0.1, 3.1, int(8 * s))
    pygame.draw.circle(surf, (30, 30, 30), (head[0] + 6 * s, head[1] - 2 * s), max(2, int(2.5 * s)))
    pygame.draw.line(surf, (140, 70, 60), (head[0] + 3 * s, head[1] + 7 * s), (head[0] + 10 * s, head[1] + 7 * s), 2)
    pygame.draw.circle(surf, (150, 205, 245), (head[0] + 15 * s, head[1] - 10 * s), max(2, int(3 * s)))   # sweat (fever)


def draw_mosquito(surf, x, fy, now, s, close):
    y = fy - 70 * s + math.sin(now * 6) * 5 * s
    shadow(surf, x, fy + 2, 54 * s, 12 * s, 70)
    if close:                                                # menacing glow when it is near
        glow = pygame.Surface((160, 120), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (220, 40, 40, 60), glow.get_rect())
        surf.blit(glow, (x - 80, y - 60))
    flap = abs(math.sin(now * 34))
    wing = pygame.Surface((130, 90), pygame.SRCALPHA)
    for dx, ang in ((0, -1), (28, 1)):
        h = int((16 + 20 * flap) * s)
        pygame.draw.ellipse(wing, (190, 225, 250, 150), (20 + dx, 40 - h, int(46 * s), h))
        pygame.draw.ellipse(wing, (90, 120, 150, 200), (20 + dx, 40 - h, int(46 * s), h), 1)
    surf.blit(wing, (x - 45, y - 48))
    for dx in (-18, -4, 12):                                 # legs
        pygame.draw.line(surf, (30, 30, 34), (x + dx * s, y + 8 * s), (x + dx * s - 8 * s, y + 30 * s), 2)
    pygame.draw.ellipse(surf, (35, 35, 40), (x - 34 * s, y - 10 * s, 52 * s, 22 * s))               # abdomen
    pygame.draw.ellipse(surf, (35, 35, 40), (x + 8 * s, y - 12 * s, 28 * s, 24 * s))                 # thorax
    for dx in (-24, -12, 0):                                 # white Aedes stripes
        pygame.draw.line(surf, (235, 235, 235), (x + dx * s, y - 8 * s), (x + dx * s, y + 9 * s), 3)
    pygame.draw.circle(surf, (35, 35, 40), (int(x + 38 * s), int(y)), int(9 * s))                    # head
    pygame.draw.circle(surf, (210, 40, 40), (int(x + 41 * s), int(y - 2 * s)), max(2, int(3.5 * s)))
    pygame.draw.line(surf, (35, 35, 40), (x + 45 * s, y + 3 * s), (x + 68 * s, y + 10 * s), 3)       # proboscis


def gate_look(gate, lane):
    if gate["chosen"] is None:
        return "open"
    if gate["lanes"][lane][1]:
        return "right"                                       # always reveal the right lane
    return "wrong" if lane == gate["chosen"] else "faded"


def draw_world(world, g, A, fx, now, f):
    world.blit(A.sky, (0, 0))
    pygame.draw.circle(world, (255, 246, 210), (830, 70), 34)
    for cx, cy, cw in A.clouds:
        x = (cx + now * 8) % (W + 300) - 150
        for dx, dy, k in ((0, 0, 1), (cw * .35, -8, .8), (cw * .7, 2, .9)):
            pygame.draw.ellipse(world, (255, 255, 255), (x + dx, cy + dy, cw * k, 30 * k))
    off = (g.pos * PX_PER_UNIT * 0.08) % W
    world.blit(A.skyline, (-off, 45))
    world.blit(A.skyline, (W - off, 45))
    off = (g.pos * PX_PER_UNIT * 0.35) % 1200
    world.blit(A.houses, (-off, 20))
    world.blit(A.houses, (1200 - off, 20))
    world.blit(A.road, (0, 140))
    off = (g.pos * PX_PER_UNIT) % 90
    for i in range(1, LANES):
        y = LANE_TOP + i * LANE_H
        for x in range(-90, W + 90, 90):
            pygame.draw.rect(world, (236, 232, 215), (x - off, y - 2, 46, 4), border_radius=2)

    # sort everything by lane so nearer lanes are drawn on top
    items = [(o["lane"], 0, "o", o) for o in g.obstacles]
    items += [(lane, 1, "g", (gt, lane)) for gt in g.gates for lane in range(LANES)]
    items += [(g.lane_vis, 2, "a", None), (g.m_lane_vis, 3, "m", None)]
    for v, _, kind, o in sorted(items, key=lambda i: (i[0], i[1])):
        s = scale(v)
        if kind == "o":
            ox = PLAYER_X + (o["x"] - g.pos) * PX_PER_UNIT
            if -80 < ox < W + 80:
                draw_puddle(world, ox, feet_y(v) + 2, s, now)
        elif kind == "g":
            gt, lane = o
            gx = PLAYER_X + (gt["x"] - g.pos) * PX_PER_UNIT
            if -120 < gx < W + 120:
                draw_gate(world, gx, feet_y(v), s, gt["lanes"][lane][0], gate_look(gt, lane), f["s"])
        elif kind == "a":
            draw_ali(world, PLAYER_X, feet_y(v), now if g.state != "title" else 0, s, g.stumble_t > 0)
        else:
            mx = max(60, PLAYER_X - g.gap * PX_PER_UNIT)
            draw_mosquito(world, mx, feet_y(v), now, s, g.gap < 10)
    fx.draw(world)
    world.blit(A.vig, (0, 0))
    if g.state == "run" and g.gap < 14:                      # danger overlay
        k = (14 - g.gap) / 14 * (0.65 + 0.35 * math.sin(now * 9))
        A.red.set_alpha(int(255 * max(0, min(1, k))))
        world.blit(A.red, (0, 0))


def draw_hud(s, g, f, now):
    day = min(g.day, len(DAY_LENGTHS) - 1)
    rpanel(s, pygame.Rect(14, 14, 500, 94), (14, 28, 55, 215), 14)
    for i in range(len(DAY_LENGTHS)):
        r = pygame.Rect(26 + i * 50, 24, 44, 26)
        done, cur = i < g.day, i == day and g.state != "won"
        pygame.draw.rect(s, GOOD if done else AMBER if cur else (60, 78, 112), r, border_radius=8)
        text(s, f["s"], f"D{i + 1}", r.center, (255, 255, 255) if not cur else NAVY, True)
    text(s, f["s"], PHASES[day], (26, 56), (215, 225, 242))
    frac = min(1.0, g.day_t / DAY_LENGTHS[day])
    pygame.draw.rect(s, (60, 78, 112), (26, 84, 240, 9), border_radius=5)
    pygame.draw.rect(s, AMBER, (26, 84, 240 * frac, 9), border_radius=5)
    for i, (name, val, col) in enumerate((("Ali", g.speed, (90, 200, 120)), ("Mosquito", MOSQUITO_SPEED, (230, 90, 80)))):
        y = 28 + i * 30
        text(s, f["s"], f"{name} {val:.1f}", (290, y - 2), (225, 232, 245))
        pygame.draw.rect(s, (60, 78, 112), (412, y + 2, 88, 10), border_radius=5)
        pygame.draw.rect(s, col, (412, y + 2, 88 * min(1, val / MAX_SPEED), 10), border_radius=5)

    rpanel(s, pygame.Rect(530, 14, 416, 94), (14, 28, 55, 215), 14)
    text(s, f["s"], "THE CHASE", (546, 22), (215, 225, 242))
    text(s, f["s"], f"Distance: {max(0, g.gap):.1f} m", (790, 22), (255, 255, 255))
    x0, x1, ty = 566, 915, 78
    pygame.draw.line(s, (90, 110, 150), (x0, ty), (x1, ty), 6)
    ratio = max(0.0, min(1.0, g.gap / 60))
    col = BAD if g.gap < 10 else AMBER if g.gap < 22 else (90, 200, 120)
    mx = x1 - ratio * (x1 - x0)
    pygame.draw.line(s, col, (mx, ty), (x1, ty), 6)
    pygame.draw.ellipse(s, (35, 35, 40), (mx - 14, ty - 22, 28, 14))
    pygame.draw.ellipse(s, (190, 225, 250), (mx - 9, ty - 32 - 3 * math.sin(now * 30), 18, 9))
    pygame.draw.circle(s, (241, 194, 125), (x1, ty - 20), 9)
    pygame.draw.rect(s, (70, 130, 210), (x1 - 8, ty - 11, 16, 12), border_radius=4)

    if g.state == "run":
        top = pygame.Rect(14, 114, W - 28, 36)
        if g.caption_t > 0:                                  # result of the last gate
            ok, msg = g.caption
            fade = min(1.0, g.caption_t / 0.4)
            rpanel(s, top, (*(GOOD if ok else BAD), int(235 * fade)), 12)
            sign = f"+{CORRECT_BOOST}" if ok else f"-{WRONG_PENALTY}"
            text(s, f["b"], f"{msg}   Speed {sign}", top.center, (255, 255, 255), True)
            # floating speed change above Ali's head
            rise = (CAPTION_TIME - g.caption_t) * 40
            hy = feet_y(g.lane_vis) - 150 * scale(g.lane_vis) - rise
            if g.caption_t > CAPTION_TIME - 1.2:
                text(s, f["h"], sign, (PLAYER_X, hy), GOOD if ok else BAD, True)
        elif g.active:                                       # question while the gate approaches
            pulse = 0.5 + 0.5 * math.sin(now * 6)
            rpanel(s, top, (14, 28, 55, 225), 12, (int(200 + 40 * pulse), int(150 + 40 * pulse), 60))
            text(s, f["b"], g.active["d"]["title"], (top.x + 16, top.y + 3), (255, 255, 255))
            text(s, f["s"], "Pick a lane!", (top.right - 116, top.y + 9), AMBER)
        if g.banner_t > 0:
            text(s, f["h"], f"DAY {g.day + 1}", (W // 2, 230), (255, 255, 255), True)
            text(s, f["b"], PHASES[g.day], (W // 2, 280), (255, 240, 200), True)
    text(s, f["s"], "UP / DOWN (or W / S): change lane.  Run through a gate to choose.", (20, H - 32), NAVY)


def draw_diary(s, g, f):
    r = pygame.Rect(80, 30, 800, 480)
    rpanel(s, r, (255, 252, 240, 255), 18, NAVY)
    pygame.draw.line(s, (225, 120, 110), (r.x + 46, r.y + 14), (r.x + 46, r.bottom - 14), 2)   # notebook margin
    text(s, f["b"], f"Ali's diary: Day {g.day + 1}", (r.x + 64, r.y + 18), NAVY)
    text(s, f["s"], PHASES[g.day], (r.x + 64, r.y + 52), DIM)
    y, width = r.y + 86, r.width - 100
    for e in g.day_entries():
        c = GOOD if e["correct"] else BAD
        (tick if e["correct"] else cross)(s, r.x + 26, y + 11, 8, c)
        text(s, f["m"], e["title"], (r.x + 64, y), NAVY)
        y += 28
        text(s, f["s"], f"You chose: {e['choice']}", (r.x + 64, y), c)
        y += 22
        if not e["correct"]:
            text(s, f["s"], f"Better choice: {e['best']}", (r.x + 64, y), GOOD)
            y += 22
        for ln in wrap(e["explanation"], f["s"], width):
            text(s, f["s"], ln, (r.x + 64, y), TEXT)
            y += 22
        for ln in wrap("Why now? " + e["why"], f["s"], width):
            text(s, f["s"], ln, (r.x + 64, y), DIM)
            y += 22
        y += 14
    nxt = "see how Ali did" if g.day + 1 >= len(DAY_LENGTHS) else f"start Day {g.day + 2}"
    text(s, f["b"], f"Press SPACE to {nxt}", (W // 2, r.bottom - 28), NAVY, True)


def draw_overlays(s, g, f):
    if g.state in ("title", "diary", "won", "lost"):
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((8, 16, 34, 165))
        s.blit(dim, (0, 0))
    if g.state == "title":
        r = pygame.Rect(120, 110, 720, 320)
        rpanel(s, r, (255, 255, 255, 255), 18, NAVY)
        text(s, f["h"], "DENGUE DASH", (W // 2, 165), NAVY, True)
        for i, ln in enumerate(wrap("Ali has dengue and a mosquito is chasing him! Survive 5 days and dodge stagnant "
                                    "water. Health decisions appear as gates on the road: run through the right one. "
                                    "Right choices make Ali faster, wrong ones slow him down.", f["m"], 650)):
            text(s, f["m"], ln, (155, 205 + i * 28), TEXT)
        text(s, f["b"], "Press SPACE to start", (W // 2, 395), GOOD, True)
    elif g.state == "diary":
        draw_diary(s, g, f)
    elif g.state in ("won", "lost"):
        won = g.state == "won"
        c = GOOD if won else BAD
        rpanel(s, pygame.Rect(110, 50, 740, 440), (255, 255, 255, 255), 18, c)
        text(s, f["h"], "ALI ESCAPED!" if won else "BITTEN!", (W // 2, 100), c, True)
        msg = ("Ali survived all 5 days. Smart choices kept him ahead of the mosquito." if won else
               "The mosquito caught up with Ali. Better decisions would have kept him faster.")
        for i, ln in enumerate(wrap(msg, f["m"], 660)):
            text(s, f["m"], ln, (150, 140 + i * 26), TEXT)
        right = sum(e["correct"] for e in g.history)
        text(s, f["s"], f"Correct decisions: {right} / {len(DECISIONS)}     Puddles hit: {g.hits}", (150, 192), DIM)
        for i, d in enumerate(DECISIONS):
            y = 228 + i * 36
            if i < len(g.history):
                e = g.history[i]
                (tick if e["correct"] else cross)(s, 170, y + 11, 8, GOOD if e["correct"] else BAD)
                label = f"{d['topic']}: {e['choice']}"
            else:
                label = d["topic"] + " (not reached)"
            text(s, f["m"], f"Day {d['day']}: {label}", (200, y), TEXT if i < len(g.history) else DIM)
        text(s, f["b"], "Press R to play again", (W // 2, 462), NAVY, True)


# --------------------------------------------------------------------- main
def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Dengue Dash")
    clock = pygame.time.Clock()
    fonts = {"h": pygame.font.SysFont("arial", 52, bold=True), "b": pygame.font.SysFont("arial", 26, bold=True),
             "m": pygame.font.SysFont("arial", 22), "s": pygame.font.SysFont("arial", 18)}
    assets, fx, world, g = Assets(), Effects(), pygame.Surface((W, H)), Game()

    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_UP, pygame.K_w):
                    g.move(-1)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    g.move(1)
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if g.state == "title":
                        g.start()
                    elif g.state == "diary":
                        g.continue_day()
                elif e.key == pygame.K_r and g.state in ("won", "lost"):
                    g.start()
        g.update(dt)
        fx.update(dt, g)
        now = pygame.time.get_ticks() / 1000
        draw_world(world, g, assets, fx, now, fonts)
        screen.fill((0, 0, 0))
        screen.blit(world, fx.offset())
        draw_hud(screen, g, fonts, now)
        draw_overlays(screen, g, fonts)
        pygame.display.flip()


if __name__ == "__main__":
    main()