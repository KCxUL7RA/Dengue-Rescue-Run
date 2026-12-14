# ============================================================
# DENGUE RESCUE RUN - Final Version
#
# Install:  pip install pygame
# Run:      python dengue_rescue_run_final.py
#
# STAGE 1  Find the breeding places (two places, one after the other)
# STAGE 2  Nutrition run, then the Mosquito Queen boss fight
# STAGE 3  Prevent: cover, empty or clean, or throw away + a habit pledge
# STAGE 4  Protect yourself, true or false, quiz
#
# Educational game only. It does not diagnose or treat dengue.
# The nutrition meter is a GAME meter, not a medical measurement.
# ============================================================

import pygame
import random
import sys
import math
import os
import array

pygame.init()

# ------------------------- BASIC SETUP -------------------------
WIDTH, HEIGHT = 1000, 700      # the size of the game "canvas"
FPS = 60
RUN_SECONDS = 60               # how long the food-collecting part of Stage 2 lasts

# --- Fit the window to your laptop screen -----------------------
# Everything is drawn on a 1000 x 700 canvas called "screen".
# Every frame the canvas is scaled to the real window (or the full screen),
# and the mouse position is converted back, so it fits a 14 inch laptop.
info = pygame.display.Info()
if info.current_w > 0 and info.current_h > 0:
    DESK_W, DESK_H = info.current_w, info.current_h
else:
    DESK_W, DESK_H = 1366, 768
fullscreen = False
SCALE = 1.0
WIN_W, WIN_H = WIDTH, HEIGHT
OFFSET = (0, 0)
window = None

def apply_window():
    global window, SCALE, WIN_W, WIN_H, OFFSET
    if fullscreen:
        SCALE = min(DESK_W / WIDTH, DESK_H / HEIGHT)
        WIN_W, WIN_H = DESK_W, DESK_H
        window = pygame.display.set_mode((WIN_W, WIN_H), pygame.FULLSCREEN)
        OFFSET = ((WIN_W - int(WIDTH * SCALE)) // 2, (WIN_H - int(HEIGHT * SCALE)) // 2)
    else:
        SCALE = max(0.5, min(1.25, (DESK_W - 60) / WIDTH, (DESK_H - 150) / HEIGHT))
        WIN_W, WIN_H = int(WIDTH * SCALE), int(HEIGHT * SCALE)
        window = pygame.display.set_mode((WIN_W, WIN_H))
        OFFSET = (0, 0)

apply_window()
screen = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("Dengue Rescue Run")
clock = pygame.time.Clock()

def to_canvas(pos):
    return (int((pos[0] - OFFSET[0]) / SCALE), int((pos[1] - OFFSET[1]) / SCALE))

_real_get_pos = pygame.mouse.get_pos
_real_event_get = pygame.event.get
_real_flip = pygame.display.flip

def scaled_get_pos():
    return to_canvas(_real_get_pos())

def scaled_event_get():
    events = []
    for e in _real_event_get():
        if e.type == pygame.MOUSEBUTTONDOWN or e.type == pygame.MOUSEBUTTONUP:
            e = pygame.event.Event(e.type, pos=to_canvas(e.pos), button=e.button)
        events.append(e)
    return events

def scaled_flip():
    if fullscreen:
        window.fill((0, 0, 0))
    if SCALE == 1.0:
        window.blit(screen, OFFSET)
    else:
        window.blit(pygame.transform.smoothscale(screen, (int(WIDTH * SCALE), int(HEIGHT * SCALE))), OFFSET)
    _real_flip()

pygame.mouse.get_pos = scaled_get_pos
pygame.event.get = scaled_event_get
pygame.display.flip = scaled_flip

# -------------------------- COLOURS ----------------------------
NAVY = (23, 39, 62)
BLUE = (48, 126, 190)
SKY = (219, 240, 250)
GREEN = (45, 145, 98)
PALE_GREEN = (224, 245, 230)
YELLOW = (255, 207, 82)
RED = (204, 75, 75)
PALE_RED = (255, 230, 228)
WHITE = (255, 255, 255)
INK = (35, 48, 62)
GREY = (111, 128, 145)
LIGHT = (246, 249, 252)
PURPLE = (126, 104, 180)
ORANGE = (235, 145, 60)
BROWN = (139, 93, 61)
SKIN = (243, 197, 156)
OUT = (40, 50, 64)             # dark outline colour used for cartoon shapes
HAIR = (58, 40, 32)

# -------------------------- FONTS ------------------------------
# SysFont picks the first font in this list that your computer has.
FONT_CHOICES = "segoeui,helveticaneue,calibri,arial,verdana,dejavusans"
FONT_CACHE = {}

def make_font(size, bold=False):
    key = (size, bold)
    if key not in FONT_CACHE:
        FONT_CACHE[key] = pygame.font.SysFont(FONT_CHOICES, size, bold=bold)
    return FONT_CACHE[key]

F_TITLE = make_font(60, True)
F_H1 = make_font(36, True)
F_H2 = make_font(27, True)
F_BODY = make_font(23)
F_BODY_B = make_font(23, True)
F_BUL = make_font(21)
F_SMALL = make_font(18)
F_TINY = make_font(15, True)

# Folder for optional picture files (the game draws everything itself without them).
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
ASSET_FOLDER = os.path.join(BASE_FOLDER, "assets")

# ---- Small sound effects. They are short beeps made in code, so no sound files are needed.
SOUNDS = {}

def make_tone(freqs, ms, volume=0.2):
    rate = 22050
    count = int(rate * ms / 1000.0)
    data = array.array("h")
    for i in range(count):
        f = freqs[min(len(freqs) - 1, i * len(freqs) // count)]
        fade = 1.0 - i / float(count)
        data.append(int(32767 * volume * fade * math.sin(2 * math.pi * f * i / rate)))
    return pygame.mixer.Sound(buffer=data.tobytes())

def load_sounds():
    try:
        pygame.mixer.init(22050, -16, 1, 512)
        SOUNDS["click"] = make_tone([660], 50, 0.15)
        SOUNDS["good"] = make_tone([523, 784], 150, 0.2)
        SOUNDS["bad"] = make_tone([220, 165], 200, 0.2)
        SOUNDS["eat"] = make_tone([880], 70, 0.15)
        SOUNDS["bite"] = make_tone([300, 200], 160, 0.2)
        SOUNDS["shoot"] = make_tone([1100, 700], 70, 0.1)
        SOUNDS["hit"] = make_tone([320], 80, 0.15)
        SOUNDS["win"] = make_tone([523, 659, 784, 1047], 450, 0.2)
    except Exception:
        SOUNDS.clear()

def play(name):
    if name in SOUNDS:
        SOUNDS[name].play()

# ======================= HELPER FUNCTIONS ========================
def R(x, y, w, h):
    # Makes a pygame.Rect from numbers that may have decimals.
    return pygame.Rect(int(x), int(y), int(w), int(h))
def draw_text(text, x, y, font=F_BODY, colour=INK, centre=False, surf=None):
    if surf is None:
        surf = screen
    image = font.render(str(text), True, colour)
    rect = image.get_rect()
    if centre:
        rect.center = (int(x), int(y))
    else:
        rect.topleft = (int(x), int(y))
    surf.blit(image, rect)
def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = word if current == "" else current + " " + word
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current != "":
                lines.append(current)
            current = word
    if current != "":
        lines.append(current)
    return lines
def paragraph(text, x, y, width, font=F_BODY, colour=INK, gap=4, surf=None):
    # Draws wrapped text and returns the y position under the last line.
    for line in wrap_text(text, font, width):
        draw_text(line, x, y, font, colour, False, surf)
        y += font.get_linesize() + gap
    return y
def lighter(colour, amount=28):
    return (min(255, colour[0] + amount), min(255, colour[1] + amount), min(255, colour[2] + amount))
def draw_check(cx, cy, size, colour=WHITE, width=4):
    # A tick drawn with lines (so we do not depend on a font having a tick symbol).
    pygame.draw.lines(screen, colour, False,
                      [(cx - size, cy), (cx - size * 0.3, cy + size * 0.7), (cx + size, cy - size * 0.7)], width)
def make_card_back(w, h, colour, symbol="?"):
    face = pygame.Surface((w, h), pygame.SRCALPHA)
    panel((0, 0, w, h), colour, WHITE, 22, 5, face)
    for i in range(6):
        pygame.draw.circle(face, lighter(colour, 18), (60 + i * (w - 120) // 5, 50 + (i % 2) * (h - 100)), 22)
    draw_text(symbol, w // 2, h // 2, make_font(int(h * 0.5), True), WHITE, True, face)
    return face
def draw_flip(back, front, cx, cy, progress):
    # progress 0 -> 1. First half shows the back getting thinner,
    # second half shows the front getting wider. That looks like a flip.
    squash = abs(math.cos(progress * math.pi))
    face = back if progress < 0.5 else front
    w = max(2, int(face.get_width() * squash))
    image = pygame.transform.smoothscale(face, (w, face.get_height()))
    screen.blit(image, (cx - w // 2, cy - image.get_height() // 2))


GRAD_CACHE = {}
SHADOW_CACHE = {}

def darker(colour, amount=45):
    return (max(0, colour[0] - amount), max(0, colour[1] - amount), max(0, colour[2] - amount))

def gradient(rect, top, bottom):
    # a smooth colour fade from top to bottom (drawn once, then reused)
    x, y, w, h = rect
    key = (w, h, top, bottom)
    if key not in GRAD_CACHE:
        surf = pygame.Surface((w, h))
        for row in range(h):
            t = row / max(1, h - 1)
            colour = (int(top[0] + (bottom[0] - top[0]) * t), int(top[1] + (bottom[1] - top[1]) * t), int(top[2] + (bottom[2] - top[2]) * t))
            pygame.draw.line(surf, colour, (0, row), (w, row))
        GRAD_CACHE[key] = surf
    screen.blit(GRAD_CACHE[key], (x, y))

def soft_shadow(rect, radius=14, strength=40, ellipse=False):
    # a see-through dark shape that makes things look lifted off the page
    x, y, w, h = rect
    key = (w, h, radius, strength, ellipse)
    if key not in SHADOW_CACHE:
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        if ellipse:
            pygame.draw.ellipse(surf, (0, 0, 0, strength), (0, 0, w, h))
        else:
            pygame.draw.rect(surf, (0, 0, 0, strength), (0, 0, w, h), border_radius=radius)
        SHADOW_CACHE[key] = surf
    screen.blit(SHADOW_CACHE[key], (x, y))

def panel(rect, fill=WHITE, border=SKY, radius=18, width=2, surf=None):
    rect = pygame.Rect(rect)
    if surf is None:
        soft_shadow((rect.x, rect.y + 4, rect.w, rect.h), radius, 38)
        surf = screen
    pygame.draw.rect(surf, fill, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surf, border, rect, width, border_radius=radius)

def button(rect, label, fill=BLUE, text_colour=WHITE, font=None):
    # A raised button. It brightens and lifts a little when the mouse is over it.
    rect = pygame.Rect(rect)
    if font is None:
        font = F_BODY_B
    hover = rect.collidepoint(pygame.mouse.get_pos())
    if hover:
        fill = lighter(fill, 22)
    pygame.draw.rect(screen, darker(fill), rect.move(0, 4), border_radius=14)
    top = rect.move(0, -2 if hover else 0)
    pygame.draw.rect(screen, fill, top, border_radius=14)
    pygame.draw.rect(screen, lighter(fill, 16), (top.x + 4, top.y + 3, top.w - 8, top.h // 2 - 2), border_radius=11)
    pygame.draw.rect(screen, WHITE, top, 2, border_radius=14)
    draw_text(label, top.centerx, top.centery, font, text_colour, True)

def top_bar(title):
    # One simple title bar. No sub-headings.
    screen.fill(LIGHT)
    gradient((0, 0, WIDTH, 80), (36, 58, 92), (18, 32, 52))
    pygame.draw.rect(screen, BLUE, (0, 78, WIDTH, 3))
    draw_text(title, 26, 18, F_H1, WHITE)

def toast(message, colour, y=92):
    h = len(wrap_text(message, F_SMALL, 700)) * 24 + 22
    panel((120, y, 760, h), WHITE, colour, 14, 3)
    paragraph(message, 140, y + 10, 720, F_SMALL, INK, 3)

def tooltip(text, rect):
    # The name label that appears above an object when the mouse is over it.
    w = F_SMALL.size(text)[0] + 28
    x = max(6, min(WIDTH - w - 6, rect.centerx - w // 2))
    y = rect.top - 42
    if y < 88:
        y = rect.bottom + 8
    pygame.draw.rect(screen, NAVY, (x, y, w, 32), border_radius=10)
    pygame.draw.rect(screen, WHITE, (x, y, w, 32), 2, border_radius=10)
    draw_text(text, x + w // 2, y + 16, F_SMALL, WHITE, True)

def on_surface(surface, func, *args):
    # Runs a drawing function but draws onto another surface (used for cards).
    global screen
    saved = screen
    screen = surface
    func(*args)
    screen = saved

def make_card_face(w, h, head_text, head_colour, title, body, draw_picture=None, footer=""):
    # A flashcard FRONT with an optional picture on the left.
    face = pygame.Surface((w, h), pygame.SRCALPHA)
    panel((0, 0, w, h), WHITE, head_colour, 22, 4, face)
    pygame.draw.rect(face, head_colour, (0, 0, w, 62), border_top_left_radius=22, border_top_right_radius=22)
    draw_text(head_text, w // 2, 31, F_H2, WHITE, True, face)
    text_x = 28
    if draw_picture is not None:
        panel((24, 84, 230, 200), LIGHT, SKY, 16, 2, face)
        draw_picture(face)
        text_x = 276
    draw_text(title, text_x, 82, F_H2, NAVY, False, face)
    paragraph(body, text_x, 128, w - text_x - 26, F_BODY, INK, 5, face)
    if footer != "":
        draw_text(footer, w // 2, h - 22, F_SMALL, GREY, True, face)
    return face

def bullets(lines, x, y, width, font=F_BUL, colour=INK, gap=10):
    # A bullet list. Returns the y position under the last bullet.
    for line in lines:
        pygame.draw.circle(screen, BLUE, (x + 6, y + 11), 5)
        y = paragraph(line, x + 24, y, width - 24, font, colour, 2) + gap
    return y


# ========================= GAME CONTENT ==========================

# ----- Food cards for the Stage 2 run -----
# kind: (type, display name, short fact for the card, food group)
FOOD_GROUPS = ["Fluids", "Energy", "Protein", "Vitamins"]
FOODS = {
    "WATER": ("good", "Water", "Plenty of water keeps you hydrated. Bonus: a short speed boost!", "Fluids"),
    "ORS": ("good", "ORS", "Replaces the fluid and salts lost with vomiting and diarrhoea.", "Fluids"),
    "NIMBU": ("good", "Lemon water", "A light, tasty way to drink more fluids and get vitamin C.", "Fluids"),
    "COCONUT": ("good", "Coconut water", "Fluid plus natural salts. A gentle choice when eating is hard.", "Fluids"),
    "ORANGE": ("good", "Orange", "Fluid plus vitamin C. A good fruit, but it does not cure dengue.", "Vitamins"),
    "MOSAMBI": ("good", "Sweet Lime", "Sweet lime gives fluid and vitamin C.", "Vitamins"),
    "GUAVA": ("good", "Guava", "One of the richest fruit sources of vitamin C.", "Vitamins"),
    "KIWI": ("good", "Kiwi", "Packed with vitamin C and easy to eat.", "Vitamins"),
    "SPINACH": ("good", "Spinach", "Leafy greens give iron and folate. Cook them soft and light.", "Vitamins"),
    "EGG": ("good", "Boiled egg", "Easy-to-digest protein that helps the body repair itself.", "Protein"),
    "YOGURT": ("good", "Plain yogurt", "Soft, gentle on the stomach, and a good source of protein.", "Protein"),
    "BANANA": ("good", "Banana", "Soft and easy to eat when appetite is low. Quick energy.", "Energy"),
    "DATES": ("good", "Dates", "A small, quick source of energy and iron.", "Energy"),
    "APPLE": ("bad", "Red apple", "Nutritious, but red can be mistaken for blood. Skip it while ill.", "Vitamins"),
    "WATERMELON": ("bad", "Watermelon", "Watery, but the red juice can look like blood. Skip it while ill.", "Fluids"),
    "POMEGRANATE": ("bad", "Pomegranate", "Very nutritious, but the red juice can look like blood. Skip it.", "Vitamins"),
}
MOSQUITO_CARD = ("Dengue mosquito", "Ouch! It bites in the DAYTIME and flies low. Cover your legs.")
DECK_SIZE = len(FOODS) + 1
GOOD_FOODS = [k for k in FOODS if FOODS[k][0] == "good"]
BAD_FOODS = [k for k in FOODS if FOODS[k][0] == "bad"]

# ----- Stage 1 and 3: the neighbourhood -----
TOOLS = ["Cover it", "Empty or clean it", "Throw it away"]
TOOL_HELP = ["Use it on water we need to keep, like drums, tanks and buckets.",
             "Use it on water that just sits there, like saucers, vases, trays and bowls.",
             "Use it on junk that collects rain, like old cans and tins."]

# Two places, played one after the other. Zone 0 = inside the house, zone 1 = outside.
ZONES = [
    {"name": "Inside the House"},
    {"name": "Outside the House"},
]

# Every clickable place. zone = which scene, kind = which picture is drawn,
# rect = where to click, breeding = True/False, tool = which Stage 3 tool fixes it.
SPOTS = [
    # ---- Zone 0: Inside the house ----
    {"zone": 0, "kind": "vase", "name": "Flower vase", "rect": (318, 298, 74, 112), "breeding": True, "tool": 1,
     "why": "Vase water is rarely changed. Easy for mosquito eggs.",
     "fix": "Empty it and change the water often."},
    {"zone": 0, "kind": "dispenser", "name": "Dispenser drip tray", "rect": (772, 322, 120, 240), "breeding": True, "tool": 1,
     "why": "Drips collect in the tray under the tap. A hidden pond.",
     "fix": "Wipe and scrub the tray every day."},
    {"zone": 0, "kind": "chaibucket", "name": "Water bucket (balti)", "rect": (600, 452, 100, 116), "breeding": True, "tool": 0,
     "why": "Water kept for days in an open bucket is a perfect nursery.",
     "fix": "Cover it with a lid, or empty and rinse it often."},
    {"zone": 0, "kind": "bottles", "name": "Sealed bottles", "rect": (520, 204, 110, 70), "breeding": False, "tool": None,
     "why": "Sealed bottles have no open water.", "fix": ""},
    {"zone": 0, "kind": "dryvase", "name": "Dry vase", "rect": (446, 326, 62, 84), "breeding": False, "tool": None,
     "why": "No water inside, so nothing can breed.", "fix": ""},
    # ---- Zone 1: Outside the house ----
    {"zone": 1, "kind": "drum", "name": "Open water drum", "rect": (96, 338, 104, 134), "breeding": True, "tool": 0,
     "why": "Stored water with no lid is open to mosquitoes. A drum is a big nursery.",
     "fix": "Fit a tight lid."},
    {"zone": 1, "kind": "saucer", "name": "Flower-pot saucer", "rect": (410, 352, 72, 88), "breeding": True, "tool": 1,
     "why": "Water sits in the saucer after watering. Clean, still water is perfect for eggs.",
     "fix": "Empty the saucer and wipe it dry."},
    {"zone": 1, "kind": "acbucket", "name": "AC water bucket", "rect": (594, 330, 104, 112), "breeding": True, "tool": 1,
     "why": "Water drips from the AC into a bucket and sits there for days.",
     "fix": "Empty the bucket every day and scrub it."},
    {"zone": 1, "kind": "birdbowl", "name": "Bird water bowl", "rect": (712, 404, 76, 44), "breeding": True, "tool": 1,
     "why": "Water left for birds goes still. Mosquitoes can lay eggs in it.",
     "fix": "Scrub the bowl and give the birds fresh water daily."},
    {"zone": 1, "kind": "tins", "name": "Old tins and buckets", "rect": (720, 520, 150, 100), "breeding": True, "tool": 2,
     "why": "Old tins collect rain, and people forget about them.",
     "fix": "Throw them away."},
    {"zone": 1, "kind": "tank", "name": "Water tank with lid", "rect": (790, 262, 116, 170), "breeding": False, "tool": None,
     "why": "A tight lid keeps mosquitoes out. Well done!", "fix": ""},
    {"zone": 1, "kind": "upbucket", "name": "Upside-down bucket", "rect": (218, 490, 84, 78), "breeding": False, "tool": None,
     "why": "Turned upside down, it cannot hold water.", "fix": ""},
]
REAL_SPOTS = [i for i in range(len(SPOTS)) if SPOTS[i]["breeding"]]

# A written clue for the HINT button. It points at the kind of place, not at the answer.
HINTS = {
    "Flower vase": "Something indoors that holds flowers and their water.",
    "Dispenser drip tray": "Check under the tap of the water machine.",
    "Water bucket (balti)": "Water we keep for later, on the floor.",
    "Open water drum": "Something big that stores water and stays open all day.",
    "Flower-pot saucer": "Look near the plants. Something small collects the water we pour on them.",
    "AC water bucket": "Cool air has a side effect: water that drips and stays.",
    "Bird water bowl": "A kind gesture for the birds can turn into a problem.",
    "Old tins and buckets": "Forgotten containers left outside in the rain.",
}

def zone_spots(z):
    return [i for i in range(len(SPOTS)) if SPOTS[i]["zone"] == z]

def zone_real(z):
    return [i for i in zone_spots(z) if SPOTS[i]["breeding"]]

# ----- Stage 4A: dress-up game -----
DRESS_ITEMS = [
    ("Full-sleeved shirt", True, "Great! Full sleeves cover your arms, so there is less bare skin to bite."),
    ("Long socks", True, "Yes! Dengue mosquitoes cannot fly high, so they bite low, on legs and feet."),
    ("Net on the window", True, "Correct! Window netting keeps mosquitoes out, even in the daytime."),
    ("Net over the bed", True, "Right! A bed net protects you while you rest."),
    ("Shorts, short sleeves", False, "Not a good choice. Bare arms and legs are easy targets."),
    ("Only protect at night", False, "Not quite. Dengue mosquitoes bite mostly in the DAYTIME."),
]

# ----- True or false round -----
# (statement, is it a fact?, short explanation)
MYTHS = [
    ("Dengue mosquitoes only breed in dirty drains.", False, "MYTH. They prefer CLEAN, still water."),
    ("Dengue mosquitoes mostly bite in the daytime.", True, "FACT. Protect yourself all day."),
    ("Papaya leaf extract cures dengue.", False, "MYTH. It is not proven. There is no cure."),
    ("A second dengue infection is usually milder.", False, "MYTH. It can be MORE dangerous."),
    ("Red fruit is a good choice while you are ill.", False, "MYTH. It is nutritious, but it can look like blood."),
]

# ----- Stage 3: pledge -----
HABITS = [
    "Empty and scrub water containers",
    "Cover stored water tightly",
    "Change vase and plant-tray water",
    "Keep buckets and tins dry",
    "Wear full sleeves and long socks",
    "Fit window and bed nets",
]
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
FULL_DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# ----- Stage 4D: quiz -----
# (question, [(answer, why), x3], index of correct answer)
QUIZ = [
    ("Where do dengue mosquitoes like to breed?",
     [("Only in very dirty sewage", "Not quite. They prefer CLEAN standing water."),
      ("Clean, standing water", "Yes! Even a small amount of clean water is enough."),
      ("Inside dry cupboards", "Not quite. Mosquitoes need water to lay eggs.")], 1),
    ("When do dengue mosquitoes mostly bite?",
     [("Only after midnight", "Not quite. Dengue mosquitoes are not only night biters."),
      ("Only when it is raining", "Not quite. They can bite on any day."),
      ("During the daytime", "Yes! Daytime bites are the main danger, so protect yourself during the day.")], 2),
    ("Is there a direct cure for dengue?",
     [("Yes, a short course of antibiotics", "Not quite. Antibiotics do not work on viruses."),
      ("Yes, any painkiller cures it", "Not quite. Medicine may ease symptoms but does not cure the virus."),
      ("No. The immune system fights the virus", "Yes! Care means support and making sure there is no bleeding while the body fights.")], 2),
    ("What does dengue do to platelets?",
     [("It lowers them", "Yes! The virus slows how fast platelets are made and the body destroys them. Platelets help blood clot."),
      ("It raises them", "Not quite. Dengue lowers platelets, which is why doctors watch the count."),
      ("Nothing at all", "Not quite. A falling platelet count is one of the main signs.")], 0),
    ("What if dengue strikes again before your platelets recover?",
     [("You have less left to fight with, so it can be worse", "Yes! Platelets need time to come back, and each wave lasts 7 to 10 days."),
      ("Nothing. Platelets recover straight away", "Not quite. They need time to rebuild."),
      ("You become immune to dengue", "Not quite. You are only protected from that one virus type.")], 0),
    ("What should dengue patients eat and drink?",
     [("Lots of water, fruit and vegetables, but no red fruit", "Yes! High fluid intake, plus fruit and vegetables. Red fruit is skipped because it can be mistaken for blood."),
      ("Only red fruit, to build blood", "Not quite. Red fruit is nutritious, but it can be mistaken for blood, so skip it while ill."),
      ("Very little, to rest the stomach", "Not quite. Patients need HIGH fluid intake.")], 0),
    ("Which clothing helps most against dengue bites?",
     [("Shorts and sandals", "Not quite. Bare legs and feet are where these mosquitoes bite."),
      ("Full sleeves and long socks", "Yes! Dengue mosquitoes cannot fly high and mostly bite low."),
      ("Only a cap or hat", "Not quite. A hat leaves arms and legs uncovered.")], 1),
]


# ============================================================
# CHARACTERS
#   draw_player()    the student you control
#   draw_mosquito()  the dengue mosquito
#   draw_food()      each fruit, vegetable and drink
# They are drawn with simple pygame shapes (circles, lines, polygons).
# A dark outline is drawn first, then the colour on top, which gives the cartoon look.
# ============================================================
def load_sprite(filename, size):
    path = os.path.join(ASSET_FOLDER, filename)
    if os.path.exists(path):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size)
    return None

SPRITES = {"player": load_sprite("player.png", (80, 130)),
           "mosquito": load_sprite("mosquito.png", (64, 52))}
for food_kind in FOODS:
    SPRITES[food_kind] = load_sprite(food_kind.lower() + ".png", (52, 52))

def limb(a, b, colour, width):
    # a thick line with a dark outline (arms and legs)
    pygame.draw.line(screen, OUT, a, b, width + 3)
    pygame.draw.line(screen, colour, a, b, width)

def draw_player(x, y, scale=1.0, facing=1, step=0.0, sleeves="short", legs="pants", use_sprite=False):
    """The student. (x, y) is the middle of the chest.
    facing: 1 = looking right, -1 = looking left.  step: grows while running.
    sleeves: "short" or "long".   legs: "pants", "shorts" or "socks"."""
    s = scale
    f = facing
    if use_sprite and SPRITES["player"] is not None:
        image = SPRITES["player"]
        if f == -1:
            image = pygame.transform.flip(image, True, False)
        screen.blit(image, (int(x - image.get_width() / 2), int(y - image.get_height() * 0.35)))
        return
    swing = math.sin(step) * 10 * s
    shirt = (60, 165, 115) if sleeves == "long" else (62, 130, 205)
    pants = (52, 64, 104)
    lower = {"pants": pants, "shorts": SKIN, "socks": (245, 245, 245)}[legs]
    lw = max(5, int(9 * s))
    # backpack (behind the body, on the back)
    pygame.draw.rect(screen, OUT, R(x - f * 25 * s - 13 * s, y + 2 * s, 26 * s, 38 * s), border_radius=int(9 * s))
    pygame.draw.rect(screen, (238, 122, 72), R(x - f * 25 * s - 11 * s, y + 4 * s, 22 * s, 34 * s), border_radius=int(8 * s))
    # legs and shoes
    for side in (-1, 1):
        hx = x + side * 8 * s
        hip = (hx, y + 38 * s)
        knee = (hx + swing * side * 0.45, y + 55 * s)
        foot = (hx + swing * side, y + 72 * s)
        limb(hip, knee, pants, lw)
        limb(knee, foot, lower, lw - 1)
        shoe = R(foot[0] - 8 * s + f * 3 * s, foot[1] - 3 * s, 19 * s, 10 * s)
        pygame.draw.ellipse(screen, OUT, shoe.inflate(3, 3))
        pygame.draw.ellipse(screen, WHITE, shoe)
    # body, collar, stripe
    pygame.draw.rect(screen, OUT, R(x - 21 * s, y + 1 * s, 42 * s, 43 * s), border_radius=int(12 * s))
    pygame.draw.rect(screen, shirt, R(x - 19 * s, y + 3 * s, 38 * s, 39 * s), border_radius=int(11 * s))
    pygame.draw.rect(screen, lighter(shirt, 35), R(x - 19 * s, y + 24 * s, 38 * s, 6 * s))
    pygame.draw.polygon(screen, WHITE, [(x - 9 * s, y + 3 * s), (x + 9 * s, y + 3 * s), (x, y + 14 * s)])
    # arms
    for side in (-1, 1):
        shoulder = (x + side * 19 * s, y + 11 * s)
        hand = (x + side * 32 * s, y + 33 * s - side * swing * 0.6)
        if sleeves == "long":
            limb(shoulder, hand, shirt, max(5, int(8 * s)))
        else:
            limb(shoulder, hand, SKIN, max(5, int(7 * s)))
            half = (shoulder[0] + (hand[0] - shoulder[0]) * 0.38, shoulder[1] + (hand[1] - shoulder[1]) * 0.38)
            limb(shoulder, half, shirt, max(6, int(10 * s)))
        pygame.draw.circle(screen, OUT, (int(hand[0]), int(hand[1])), max(4, int(5.5 * s)))
        pygame.draw.circle(screen, SKIN, (int(hand[0]), int(hand[1])), max(3, int(4 * s)))
    # head: hair behind, ears, face, fringe, eyes, mouth
    hx0, hy0 = int(x), int(y - 17 * s)
    pygame.draw.circle(screen, HAIR, (int(x - f * 3 * s), hy0 - int(3 * s)), int(25 * s))
    for ex in (-1, 1):
        pygame.draw.circle(screen, OUT, (int(x + ex * 22 * s), hy0 + int(2 * s)), int(6 * s))
        pygame.draw.circle(screen, SKIN, (int(x + ex * 22 * s), hy0 + int(2 * s)), int(4.5 * s))
    pygame.draw.circle(screen, OUT, (hx0, hy0), int(24 * s))
    pygame.draw.circle(screen, SKIN, (hx0, hy0), int(22 * s))
    pygame.draw.ellipse(screen, HAIR, R(x - 24 * s, y - 44 * s, 48 * s, 24 * s))
    pygame.draw.polygon(screen, HAIR, [(x - 22 * s, y - 30 * s), (x + f * 4 * s, y - 31 * s), (x + f * 22 * s, y - 22 * s), (x - f * 2 * s, y - 26 * s)])
    for ex in (-8, 8):
        ex_x = int(x + (ex + f * 3) * s)
        pygame.draw.circle(screen, WHITE, (ex_x, hy0 + int(1 * s)), max(3, int(5 * s)))
        pygame.draw.circle(screen, OUT, (ex_x + int(f * 1.5 * s), hy0 + int(1 * s)), max(2, int(2.8 * s)))
        pygame.draw.circle(screen, (255, 172, 160), (ex_x, hy0 + int(9 * s)), max(2, int(3.5 * s)))
    pygame.draw.arc(screen, RED, R(x - 7 * s + f * 3 * s, y - 14 * s, 14 * s, 9 * s), 3.3, 6.1, max(2, int(2 * s)))

def ellipse_points(cx, cy, rx, ry, angle):
    pts = []
    for k in range(14):
        a = k * 2 * math.pi / 14
        ex, ey = math.cos(a) * rx, math.sin(a) * ry
        pts.append((cx + ex * math.cos(angle) - ey * math.sin(angle), cy + ex * math.sin(angle) + ey * math.cos(angle)))
    return pts

def draw_mosquito(x, y, scale=1.0, t=0.0):
    """The dengue mosquito: striped body, long nose, flapping wings. t makes the wings flap."""
    s = scale
    if SPRITES["mosquito"] is not None:
        image = SPRITES["mosquito"]
        screen.blit(image, (int(x - image.get_width() / 2), int(y - image.get_height() / 2)))
        return
    flap = math.sin(t * 30)
    # wings (two pointed ovals that flap)
    for dx, base in ((-3, -1.25), (5, -0.85)):
        pts = ellipse_points(x + dx * s, y - 15 * s, 16 * s, 6 * s, base + flap * 0.25)
        pygame.draw.polygon(screen, (205, 228, 245), pts)
        pygame.draw.polygon(screen, GREY, pts, 1)
    # legs (thin but clear)
    lw = max(2, int(1.8 * s))
    for dx, bend in ((-8, -12), (-1, -4), (6, 7)):
        knee = (x + (dx + bend * 0.5) * s, y + 12 * s)
        pygame.draw.line(screen, OUT, (x + dx * s, y + 4 * s), knee, lw)
        pygame.draw.line(screen, OUT, knee, (x + (dx + bend) * s, y + 22 * s), lw)
    # striped body (tail to head)
    for i, (ax, ay) in enumerate(((-34, 9), (-26, 7), (-18, 5), (-10, 3))):
        colour = OUT if i % 2 == 0 else (235, 235, 235)
        pygame.draw.ellipse(screen, OUT, R(x + ax * s - 1, y + ay * s - 1, 14 * s + 2, 11 * s + 2))
        pygame.draw.ellipse(screen, colour, R(x + ax * s, y + ay * s, 14 * s, 11 * s))
    pygame.draw.ellipse(screen, OUT, R(x - 12 * s, y - 6 * s, 24 * s, 17 * s))
    pygame.draw.ellipse(screen, (90, 70, 60), R(x - 10 * s, y - 4 * s, 20 * s, 13 * s))
    pygame.draw.circle(screen, OUT, (int(x + 14 * s), int(y + 1 * s)), max(4, int(7 * s)))
    pygame.draw.circle(screen, RED, (int(x + 16 * s), int(y - 1 * s)), max(2, int(3 * s)))
    pygame.draw.line(screen, OUT, (x + 19 * s, y + 3 * s), (x + 33 * s, y + 8 * s), max(2, int(2 * s)))

def blob(x, y, r, colour):
    # a round fruit with outline and a shiny spot
    pygame.draw.circle(screen, OUT, (x, y), r + 2)
    pygame.draw.circle(screen, colour, (x, y), r)
    pygame.draw.ellipse(screen, lighter(colour, 70), (x - int(r * 0.55), y - int(r * 0.6), max(3, int(r * 0.5)), max(2, int(r * 0.3))))

def draw_food(kind, x, y, scale=1.0, label=True):
    """One fruit / vegetable / drink. kind is a key from FOODS, like "BANANA"."""
    s = scale
    x = int(x)
    y = int(y)
    r = int(16 * s)
    if SPRITES.get(kind) is not None:
        screen.blit(SPRITES[kind], (x - SPRITES[kind].get_width() // 2, y - SPRITES[kind].get_height() // 2))
    elif kind == "BANANA":
        angles = [0.12 * math.pi + k * (0.76 * math.pi) / 10 for k in range(11)]
        outer = [(x + math.cos(a) * 22 * s, y - 4 * s + math.sin(a) * 17 * s) for a in angles]
        inner = [(x + math.cos(a) * 20 * s, y - 13 * s + math.sin(a) * 11 * s) for a in reversed(angles)]
        pygame.draw.polygon(screen, YELLOW, outer + inner)
        pygame.draw.polygon(screen, OUT, outer + inner, 2)
        pygame.draw.circle(screen, BROWN, (int(outer[0][0]), int(outer[0][1])), max(2, int(3 * s)))
        pygame.draw.circle(screen, BROWN, (int(outer[-1][0]), int(outer[-1][1])), max(2, int(3 * s)))
    elif kind == "ORANGE":
        blob(x, y, r, ORANGE)
        pygame.draw.ellipse(screen, GREEN, R(x + 1 * s, y - 23 * s, 13 * s, 7 * s))
    elif kind == "WATER":
        glass = [(int(x - 13 * s), int(y - 17 * s)), (int(x + 13 * s), int(y - 17 * s)), (int(x + 10 * s), int(y + 17 * s)), (int(x - 10 * s), int(y + 17 * s))]
        pygame.draw.polygon(screen, (215, 238, 250), glass)
        pygame.draw.polygon(screen, BLUE, [(int(x - 12 * s), int(y - 4 * s)), (int(x + 12 * s), int(y - 4 * s)), (int(x + 10 * s), int(y + 17 * s)), (int(x - 10 * s), int(y + 17 * s))])
        pygame.draw.polygon(screen, OUT, glass, 2)
    elif kind == "COCONUT":
        blob(x, y, r, BROWN)
        for dx, dy in ((-5, -4), (5, -4), (0, 3)):
            pygame.draw.circle(screen, OUT, (int(x + dx * s), int(y + dy * s)), max(2, int(2.5 * s)))
        pygame.draw.line(screen, WHITE, (int(x + 4 * s), int(y - 15 * s)), (int(x + 12 * s), int(y - 27 * s)), 3)
    elif kind == "YOGURT":
        cup = [(int(x - 15 * s), int(y - 8 * s)), (int(x + 15 * s), int(y - 8 * s)), (int(x + 11 * s), int(y + 19 * s)), (int(x - 11 * s), int(y + 19 * s))]
        pygame.draw.polygon(screen, WHITE, cup)
        pygame.draw.polygon(screen, OUT, cup, 2)
        pygame.draw.ellipse(screen, (250, 245, 240), R(x - 15 * s, y - 12 * s, 30 * s, 9 * s))
        pygame.draw.ellipse(screen, OUT, R(x - 15 * s, y - 12 * s, 30 * s, 9 * s), 1)
        pygame.draw.rect(screen, (230, 130, 150), R(x - 13 * s, y + 2 * s, 26 * s, 5 * s))
        pygame.draw.line(screen, GREY, (int(x + 5 * s), int(y - 9 * s)), (int(x + 16 * s), int(y - 27 * s)), 3)
    elif kind in ("NIMBU", "ORS"):
        glass = [(int(x - 13 * s), int(y - 17 * s)), (int(x + 13 * s), int(y - 17 * s)), (int(x + 10 * s), int(y + 17 * s)), (int(x - 10 * s), int(y + 17 * s))]
        pygame.draw.polygon(screen, (225, 242, 250), glass)
        liquid = (244, 232, 120) if kind == "NIMBU" else (170, 226, 236)
        pygame.draw.polygon(screen, liquid, [(int(x - 12 * s), int(y - 8 * s)), (int(x + 12 * s), int(y - 8 * s)), (int(x + 10 * s), int(y + 17 * s)), (int(x - 10 * s), int(y + 17 * s))])
        pygame.draw.polygon(screen, OUT, glass, 2)
        if kind == "NIMBU":
            pygame.draw.circle(screen, OUT, (int(x + 12 * s), int(y - 15 * s)), max(5, int(9 * s)))
            pygame.draw.circle(screen, (170, 214, 80), (int(x + 12 * s), int(y - 15 * s)), max(4, int(7 * s)))
            pygame.draw.line(screen, (240, 250, 200), (int(x + 12 * s), int(y - 21 * s)), (int(x + 12 * s), int(y - 9 * s)), 2)
        else:
            pygame.draw.rect(screen, ORANGE, R(x + 12 * s, y - 6 * s, 13 * s, 20 * s), border_radius=3)
            pygame.draw.rect(screen, WHITE, R(x + 14 * s, y - 1 * s, 9 * s, 5 * s))
    elif kind == "APPLE":
        blob(x, y, r, RED)
        pygame.draw.line(screen, BROWN, (x, int(y - 14 * s)), (int(x + 3 * s), int(y - 23 * s)), 3)
        pygame.draw.ellipse(screen, GREEN, R(x + 3 * s, y - 24 * s, 12 * s, 7 * s))
    elif kind == "WATERMELON":
        rind = [(int(x - 22 * s), int(y - 13 * s)), (int(x + 22 * s), int(y - 13 * s)), (x, int(y + 21 * s))]
        pygame.draw.polygon(screen, GREEN, rind)
        pygame.draw.polygon(screen, (228, 72, 84), [(int(x - 17 * s), int(y - 11 * s)), (int(x + 17 * s), int(y - 11 * s)), (x, int(y + 15 * s))])
        pygame.draw.polygon(screen, OUT, rind, 2)
        for dx, dy in ((-6, -5), (5, -5), (0, 3)):
            pygame.draw.circle(screen, OUT, (int(x + dx * s), int(y + dy * s)), max(1, int(2 * s)))
    elif kind == "POMEGRANATE":
        blob(x, y, r, (160, 32, 56))
        pygame.draw.polygon(screen, (160, 32, 56), [(int(x - 6 * s), int(y - 14 * s)), (int(x - 3 * s), int(y - 23 * s)), (x, int(y - 15 * s)), (int(x + 3 * s), int(y - 23 * s)), (int(x + 6 * s), int(y - 14 * s))])
    elif kind == "EGG":
        egg = R(x - 14 * s, y - 20 * s, 28 * s, 38 * s)
        pygame.draw.ellipse(screen, OUT, egg.inflate(4, 4))
        pygame.draw.ellipse(screen, (250, 246, 238), egg)
        pygame.draw.circle(screen, YELLOW, (x, int(y + 2 * s)), max(3, int(7 * s)))
    elif kind == "MOSAMBI":
        blob(x, y, r, (184, 212, 84))
        pygame.draw.circle(screen, (214, 232, 130), (int(x - 5 * s), int(y - 5 * s)), max(2, int(4 * s)))
        pygame.draw.ellipse(screen, GREEN, R(x + 1 * s, y - 23 * s, 13 * s, 7 * s))
    elif kind == "KIWI":
        pygame.draw.circle(screen, OUT, (x, y), int(19 * s))
        pygame.draw.circle(screen, (139, 105, 62), (x, y), int(17 * s))
        pygame.draw.circle(screen, (126, 190, 64), (x, y), int(14 * s))
        pygame.draw.circle(screen, (226, 240, 190), (x, y), max(2, int(5 * s)))
        for k in range(8):
            a = k * math.pi / 4
            pygame.draw.circle(screen, OUT, (int(x + math.cos(a) * 9 * s), int(y + math.sin(a) * 9 * s)), max(1, int(1.6 * s)))
    elif kind == "GUAVA":
        blob(x, y, r, (170, 208, 92))
        pygame.draw.circle(screen, (206, 230, 140), (int(x - 5 * s), int(y - 5 * s)), max(2, int(4 * s)))
        pygame.draw.ellipse(screen, GREEN, R(x + 1 * s, y - 23 * s, 13 * s, 7 * s))
    elif kind == "SPINACH":
        for dx in (-9, 0, 9):
            leaf = R(x + dx * s - 8 * s, y - 20 * s, 16 * s, 34 * s)
            pygame.draw.ellipse(screen, OUT, leaf.inflate(3, 3))
            pygame.draw.ellipse(screen, (52, 140, 66), leaf)
        pygame.draw.line(screen, (96, 170, 90), (x, int(y + 12 * s)), (x, int(y + 22 * s)), 3)
    elif kind == "DATES":
        for dx, dy in ((-9, 4), (8, -2)):
            d = R(x + dx * s - 9 * s, y + dy * s - 13 * s, 18 * s, 28 * s)
            pygame.draw.ellipse(screen, OUT, d.inflate(3, 3))
            pygame.draw.ellipse(screen, (112, 64, 40), d)
            pygame.draw.ellipse(screen, (160, 100, 66), R(d.x + 4 * s, d.y + 4 * s, 4 * s, 9 * s))
    if label:
        colour = GREEN if FOODS[kind][0] == "good" else RED
        draw_text(FOODS[kind][1], x, y + 31 * s, F_TINY, colour, True)

# ============================================================
# OBJECT PICTURES (used in the 4 scenes and on the flip cards)
# Each one is drawn inside a rectangle r using fractions of its width and height.
# ============================================================
draw_wet = True      # False = show the object after it has been cleaned

def P(r, fx, fy):
    return (int(r.x + r.w * fx), int(r.y + r.h * fy))

def PR(r, fx, fy, fw, fh):
    return pygame.Rect(int(r.x + r.w * fx), int(r.y + r.h * fy), max(1, int(r.w * fw)), max(1, int(r.h * fh)))

def water_colour():
    return (98, 170, 224) if draw_wet else (206, 194, 166)

def oval(colour, rect, width=2):
    pygame.draw.ellipse(screen, colour, rect)
    pygame.draw.ellipse(screen, OUT, rect, width)

def box(colour, rect, radius=6, width=2):
    pygame.draw.rect(screen, colour, rect, border_radius=radius)
    pygame.draw.rect(screen, OUT, rect, width, border_radius=radius)

def o_saucer(r):
    for fx, fy, fw, fh, c in ((0.10, 0.0, 0.40, 0.30, (70, 150, 80)), (0.46, 0.02, 0.44, 0.32, (92, 172, 98)), (0.27, 0.0, 0.42, 0.36, (60, 135, 72))):
        oval(c, PR(r, fx, fy, fw, fh), 1)
    pot = [P(r, 0.18, 0.34), P(r, 0.82, 0.34), P(r, 0.72, 0.82), P(r, 0.28, 0.82)]
    pygame.draw.polygon(screen, (208, 114, 74), pot)
    pygame.draw.polygon(screen, OUT, pot, 2)
    box((190, 98, 62), PR(r, 0.13, 0.32, 0.74, 0.09), 3)
    oval((172, 96, 60), PR(r, 0.0, 0.78, 1.0, 0.22))
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.1, 0.83, 0.8, 0.11))

def o_drum(r, lid=False):
    body = PR(r, 0.1, 0.14, 0.8, 0.84)
    box((52, 112, 172), body, 10)
    for fy in (0.42, 0.72):
        pygame.draw.line(screen, (30, 80, 130), (body.x + 2, int(r.y + r.h * fy)), (body.right - 2, int(r.y + r.h * fy)), 3)
    pygame.draw.rect(screen, (96, 156, 212), PR(r, 0.2, 0.3, 0.07, 0.6), border_radius=3)
    top = PR(r, 0.1, 0.02, 0.8, 0.24)
    if lid:
        oval((74, 94, 116), top)
        pygame.draw.circle(screen, (170, 180, 190), top.center, max(3, int(r.w * 0.06)))
    else:
        oval((25, 55, 95), top)
        pygame.draw.ellipse(screen, water_colour(), PR(r, 0.16, 0.05, 0.68, 0.16))

def o_tank(r):
    pygame.draw.rect(screen, GREY, PR(r, 0.18, 0.62, 0.1, 0.38))
    pygame.draw.rect(screen, GREY, PR(r, 0.72, 0.62, 0.1, 0.38))
    box((188, 200, 214), PR(r, 0.06, 0.18, 0.88, 0.5), 12)
    box((70, 90, 110), PR(r, 0.0, 0.08, 1.0, 0.14), 8)
    pygame.draw.circle(screen, (70, 90, 110), P(r, 0.5, 0.06), max(4, int(r.w * 0.07)))
    pygame.draw.rect(screen, (150, 165, 180), PR(r, 0.2, 0.34, 0.6, 0.06))

def o_upbucket(r):
    pts = [P(r, 0.32, 0.12), P(r, 0.68, 0.12), P(r, 0.94, 0.9), P(r, 0.06, 0.9)]
    pygame.draw.polygon(screen, ORANGE, pts)
    pygame.draw.polygon(screen, OUT, pts, 2)
    oval((210, 120, 40), PR(r, 0.04, 0.82, 0.92, 0.16))
    pygame.draw.arc(screen, GREY, PR(r, 0.3, 0.0, 0.4, 0.4), 0, 3.14, 3)

def o_gutter(r):
    box((132, 142, 152), PR(r, 0, 0.28, 1, 0.44), 6)
    for fx in (0.1, 0.4, 0.7, 0.95):
        pygame.draw.rect(screen, (100, 108, 118), PR(r, fx, 0.7, 0.012, 0.3))
    if draw_wet:
        pygame.draw.rect(screen, water_colour(), PR(r, 0.03, 0.42, 0.94, 0.16))
        for fx in (0.08, 0.25, 0.43, 0.62, 0.8):
            oval((122, 92, 42), PR(r, fx, 0.18, 0.05, 0.3), 1)
            oval((90, 134, 52), PR(r, fx + 0.03, 0.3, 0.04, 0.28), 1)

def o_bowl(r):
    oval((200, 90, 90), PR(r, 0.04, 0.2, 0.92, 0.74))
    oval((150, 60, 60), PR(r, 0.12, 0.3, 0.76, 0.4), 1)
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.16, 0.36, 0.68, 0.26))
    for fx in (0.3, 0.45, 0.6):
        pygame.draw.circle(screen, WHITE, P(r, fx, 0.82), max(2, int(r.h * 0.07)))

def o_vase(r, filled=True):
    for fx, fy, c in ((0.3, 0.02, (230, 80, 112)), (0.5, 0.0, (252, 204, 72)), (0.7, 0.05, (240, 122, 172))):
        if filled:
            pygame.draw.line(screen, (60, 130, 70), P(r, 0.5, 0.4), P(r, fx, fy + 0.1), 3)
            pygame.draw.circle(screen, OUT, P(r, fx, fy + 0.08), max(5, int(r.w * 0.17)))
            pygame.draw.circle(screen, c, P(r, fx, fy + 0.08), max(4, int(r.w * 0.14)))
    glass = [P(r, 0.3, 0.36), P(r, 0.7, 0.36), P(r, 0.9, 0.98), P(r, 0.1, 0.98)]
    pygame.draw.polygon(screen, (205, 232, 246), glass)
    if filled:
        pygame.draw.polygon(screen, water_colour(), [P(r, 0.22, 0.62), P(r, 0.78, 0.62), P(r, 0.9, 0.98), P(r, 0.1, 0.98)])
    pygame.draw.polygon(screen, OUT, glass, 2)

def o_dryvase(r):
    o_vase(r, False)

def o_dispenser(r):
    box((236, 240, 244), PR(r, 0.12, 0.38, 0.76, 0.56), 10)
    oval((140, 196, 238), PR(r, 0.2, 0.02, 0.6, 0.2))
    box((140, 196, 238), PR(r, 0.2, 0.12, 0.6, 0.28), 8)
    pygame.draw.rect(screen, RED, PR(r, 0.26, 0.56, 0.12, 0.06))
    pygame.draw.rect(screen, BLUE, PR(r, 0.46, 0.56, 0.12, 0.06))
    box((90, 100, 112), PR(r, 0.08, 0.88, 0.84, 0.1), 4)
    pygame.draw.rect(screen, water_colour(), PR(r, 0.12, 0.905, 0.76, 0.045))

def o_actray(r):
    box((244, 246, 248), PR(r, 0, 0, 1, 0.6), 12)
    for fy in (0.14, 0.26, 0.38, 0.5):
        pygame.draw.line(screen, (170, 180, 190), P(r, 0.06, fy), P(r, 0.94, fy), 2)
    pygame.draw.circle(screen, GREEN, P(r, 0.9, 0.08), 4)
    box((120, 130, 142), PR(r, 0.1, 0.66, 0.8, 0.2), 4)
    pygame.draw.rect(screen, water_colour(), PR(r, 0.13, 0.71, 0.74, 0.1))
    for fx in (0.3, 0.55, 0.75):
        pygame.draw.circle(screen, water_colour(), P(r, fx, 0.63), 3)

def o_jar(r):
    for fx, fy, fw, fh in ((0.1, 0.0, 0.38, 0.3), (0.5, 0.02, 0.4, 0.3), (0.3, 0.0, 0.4, 0.34)):
        oval((70, 160, 84), PR(r, fx, fy, fw, fh), 1)
    box((205, 232, 246), PR(r, 0.15, 0.32, 0.7, 0.66), 14)
    pygame.draw.rect(screen, water_colour(), PR(r, 0.19, 0.52, 0.62, 0.42), border_radius=10)
    for fx in (0.35, 0.5, 0.65):
        pygame.draw.line(screen, WHITE, P(r, fx, 0.5), P(r, fx + 0.03, 0.78), 2)

def o_bottles(r):
    for i in range(3):
        bx = 0.04 + i * 0.33
        box((150, 205, 235), PR(r, bx, 0.3, 0.26, 0.68), 8)
        pygame.draw.rect(screen, (150, 205, 235), PR(r, bx + 0.07, 0.1, 0.12, 0.24))
        pygame.draw.rect(screen, NAVY, PR(r, bx + 0.05, 0.02, 0.16, 0.1), border_radius=3)
        pygame.draw.rect(screen, WHITE, PR(r, bx, 0.52, 0.26, 0.18))

def o_matka(r, lid=False):
    pygame.draw.rect(screen, (120, 84, 54), PR(r, 0.02, 0.8, 0.96, 0.07))
    pygame.draw.rect(screen, (96, 66, 42), PR(r, 0.1, 0.87, 0.06, 0.13))
    pygame.draw.rect(screen, (96, 66, 42), PR(r, 0.84, 0.87, 0.06, 0.13))
    for fx, fy, fw, fh in ((0.06, 0.2, 0.46, 0.62), (0.58, 0.36, 0.36, 0.46)):
        oval((190, 102, 66), PR(r, fx, fy + fh * 0.22, fw, fh * 0.78))
        pygame.draw.rect(screen, (190, 102, 66), PR(r, fx + fw * 0.22, fy + fh * 0.05, fw * 0.56, fh * 0.3))
        mouth = PR(r, fx + fw * 0.16, fy - fh * 0.03, fw * 0.68, fh * 0.14)
        oval((150, 76, 48), mouth)
        if lid:
            oval((226, 206, 176), mouth.inflate(4, 2))
            pygame.draw.circle(screen, (150, 76, 48), mouth.center, max(3, int(fw * r.w * 0.06)))
        else:
            pygame.draw.ellipse(screen, water_colour(), mouth.inflate(-8, -4))
    pygame.draw.arc(screen, (150, 76, 48), PR(r, 0.1, 0.5, 0.2, 0.2), 1.6, 4.7, 3)

def o_tins(r):
    for fx, fy, fw, fh, col in ((0.0, 0.42, 0.3, 0.54, (200, 70, 70)), (0.34, 0.18, 0.3, 0.78, (236, 196, 70))):
        box(col, PR(r, fx, fy, fw, fh), 4)
        oval((176, 182, 192), PR(r, fx, fy - 0.07, fw, 0.16), 1)
        pygame.draw.ellipse(screen, water_colour(), PR(r, fx + 0.03, fy - 0.05, fw - 0.06, 0.1))
        pygame.draw.rect(screen, WHITE, PR(r, fx + 0.04, fy + fh * 0.4, fw - 0.08, fh * 0.2))
    pygame.draw.polygon(screen, (70, 130, 200), [P(r, 0.68, 0.34), P(r, 0.98, 0.34), P(r, 0.92, 0.98), P(r, 0.74, 0.98)])
    pygame.draw.polygon(screen, OUT, [P(r, 0.68, 0.34), P(r, 0.98, 0.34), P(r, 0.92, 0.98), P(r, 0.74, 0.98)], 2)
    oval((50, 100, 160), PR(r, 0.66, 0.28, 0.34, 0.14), 1)
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.69, 0.3, 0.28, 0.09))

def o_chaibucket(r):
    pygame.draw.arc(screen, GREY, PR(r, 0.2, 0.0, 0.6, 0.5), 0, 3.14, 3)
    body = [P(r, 0.1, 0.24), P(r, 0.9, 0.24), P(r, 0.8, 0.98), P(r, 0.2, 0.98)]
    pygame.draw.polygon(screen, (60, 130, 200), body)
    pygame.draw.polygon(screen, OUT, body, 2)
    pygame.draw.line(screen, (36, 90, 150), P(r, 0.14, 0.55), P(r, 0.86, 0.55), 3)
    oval((44, 100, 160), PR(r, 0.06, 0.16, 0.88, 0.16), 2)
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.12, 0.19, 0.76, 0.1))
    if draw_wet:
        for fx in (0.3, 0.55):
            oval(WHITE, PR(r, fx, 0.17, 0.16, 0.08), 1)

def o_acbucket(r):
    box((244, 246, 248), PR(r, 0.0, 0.0, 1.0, 0.56), 8)
    pygame.draw.circle(screen, (170, 180, 190), P(r, 0.5, 0.28), max(6, int(r.h * 0.18)), 3)
    pygame.draw.circle(screen, (170, 180, 190), P(r, 0.5, 0.28), max(2, int(r.h * 0.05)))
    body = [P(r, 0.22, 0.7), P(r, 0.78, 0.7), P(r, 0.7, 1.0), P(r, 0.3, 1.0)]
    pygame.draw.polygon(screen, (60, 130, 200), body)
    pygame.draw.polygon(screen, OUT, body, 2)
    oval((44, 100, 160), PR(r, 0.18, 0.66, 0.64, 0.12), 2)
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.23, 0.68, 0.54, 0.08))
    if draw_wet:
        for fy in (0.58, 0.63):
            pygame.draw.circle(screen, water_colour(), P(r, 0.5, fy), 3)

def o_birdbowl(r):
    oval((196, 120, 80), PR(r, 0.04, 0.34, 0.92, 0.62))
    oval((150, 86, 52), PR(r, 0.12, 0.4, 0.76, 0.36), 1)
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.16, 0.44, 0.68, 0.26))
    pygame.draw.circle(screen, (96, 140, 200), P(r, 0.78, 0.2), max(5, int(r.h * 0.2)))
    pygame.draw.polygon(screen, ORANGE, [P(r, 0.88, 0.17), P(r, 0.99, 0.22), P(r, 0.88, 0.27)])
    pygame.draw.circle(screen, OUT, P(r, 0.82, 0.15), 2)

def o_cans(r):
    oval((50, 90, 60), PR(r, 0.0, 0.3, 0.34, 0.65))
    for fx, fy in ((0.3, 0.45), (0.5, 0.3), (0.68, 0.5)):
        box((196, 202, 210), PR(r, fx, fy, 0.14, 0.42), 3)
        oval((160, 166, 176), PR(r, fx, fy - 0.04, 0.14, 0.12), 1)
        pygame.draw.ellipse(screen, water_colour(), PR(r, fx + 0.015, fy - 0.025, 0.11, 0.07))
    for fx, fy in ((0.38, 0.7), (0.78, 0.66)):
        oval((130, 90, 58), PR(r, fx, fy, 0.2, 0.3))
        pygame.draw.ellipse(screen, water_colour(), PR(r, fx + 0.03, fy + 0.04, 0.14, 0.14))

def o_crates(r):
    for fx, fy in ((0.0, 0.5), (0.5, 0.5), (0.25, 0.02)):
        c = PR(r, fx, fy, 0.5, 0.48)
        box((200, 156, 98), c, 3)
        for k in (1, 2):
            pygame.draw.line(screen, OUT, (c.x, c.y + c.h * k // 3), (c.right, c.y + c.h * k // 3), 2)

def o_puddle(r):
    pygame.draw.ellipse(screen, (120, 100, 78), PR(r, 0, 0.04, 1, 0.92))
    pygame.draw.ellipse(screen, water_colour(), PR(r, 0.04, 0.12, 0.92, 0.76))
    if draw_wet:
        pygame.draw.ellipse(screen, (140, 195, 235), PR(r, 0.2, 0.28, 0.5, 0.3))
        wob = math.sin(pygame.time.get_ticks() / 400.0)
        for k, fx in enumerate((0.3, 0.52, 0.7)):
            pygame.draw.line(screen, WHITE, P(r, fx + 0.03 * wob * (1 if k % 2 else -1), 0.45 + 0.07 * k), P(r, fx + 0.1 + 0.03 * wob * (1 if k % 2 else -1), 0.45 + 0.07 * k), 2)

def o_pit(r):
    box((140, 100, 66), PR(r, 0, 0.1, 1, 0.88), 8)
    pygame.draw.rect(screen, water_colour(), PR(r, 0.06, 0.24, 0.88, 0.62), border_radius=6)
    for fx in (0.12, 0.3, 0.5, 0.7, 0.88):
        pygame.draw.line(screen, (120, 120, 126), P(r, fx, 0.1), P(r, fx, -0.0), 3)
    pygame.draw.rect(screen, (200, 156, 98), PR(r, 0.0, 0.0, 1, 0.1))

def o_fountain(r):
    oval((176, 180, 188), PR(r, 0, 0.62, 1, 0.36))
    pygame.draw.ellipse(screen, (110, 180, 232), PR(r, 0.08, 0.68, 0.84, 0.22))
    box((176, 180, 188), PR(r, 0.42, 0.3, 0.16, 0.42), 3)
    oval((176, 180, 188), PR(r, 0.25, 0.22, 0.5, 0.16))
    tick = pygame.time.get_ticks() / 140.0
    for k in range(6):
        dx = (k - 2.5) * 0.12
        fy = 0.2 + 0.18 * ((tick + k * 1.3) % 3) / 3
        pygame.draw.circle(screen, (150, 210, 250), P(r, 0.5 + dx, fy + abs(dx) * 0.8), 3)
    pygame.draw.line(screen, (150, 210, 250), P(r, 0.5, 0.22), P(r, 0.5, 0.02), 3)

def o_tanker(r):
    box((200, 208, 220), PR(r, 0.3, 0.12, 0.68, 0.56), 26)
    box((170, 180, 192), PR(r, 0.56, 0.04, 0.1, 0.1), 3)
    box((70, 120, 190), PR(r, 0.0, 0.3, 0.28, 0.4), 8)
    pygame.draw.rect(screen, SKY, PR(r, 0.04, 0.36, 0.16, 0.16))
    pygame.draw.rect(screen, (50, 54, 62), PR(r, 0.0, 0.68, 1, 0.1))
    for fx in (0.14, 0.5, 0.82):
        c = P(r, fx, 0.84)
        pygame.draw.circle(screen, OUT, c, max(6, int(r.h * 0.15)))
        pygame.draw.circle(screen, GREY, c, max(3, int(r.h * 0.07)))

OBJECTS = {
    "saucer": o_saucer, "drum": o_drum, "tank": o_tank, "upbucket": o_upbucket, "gutter": o_gutter,
    "bowl": o_bowl, "vase": o_vase, "dryvase": o_dryvase, "dispenser": o_dispenser, "actray": o_actray,
    "jar": o_jar, "bottles": o_bottles, "matka": o_matka, "tins": o_tins, "chaibucket": o_chaibucket, "acbucket": o_acbucket, "birdbowl": o_birdbowl, "cans": o_cans,
    "crates": o_crates, "puddle": o_puddle, "pit": o_pit, "fountain": o_fountain, "tanker": o_tanker,
}

def draw_object(kind, rect, wet=True):
    global draw_wet
    draw_wet = wet
    if kind == "lidbarrel" or (kind == "drum" and not wet):
        o_drum(pygame.Rect(rect), True)
    elif kind == "matka":
        o_matka(pygame.Rect(rect), not wet)
    else:
        OBJECTS[kind](pygame.Rect(rect))
    draw_wet = True

# ============================================================
# SCENE BACKGROUNDS (picture area is y = 80 to 640)
# ============================================================
GLOW_CACHE = {}

def glow(cx, cy, radius, colour):
    # a soft halo (used for the sun)
    key = (radius, colour)
    if key not in GLOW_CACHE:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for k in range(7):
            pygame.draw.circle(surf, (colour[0], colour[1], colour[2], 14 + k * 9), (radius, radius), int(radius * (1 - k / 7.0)))
        GLOW_CACHE[key] = surf
    screen.blit(GLOW_CACHE[key], (cx - radius, cy - radius))

NO_SHADOW = ("gutter", "actray", "jar", "bottles", "vase", "dryvase")

def draw_scene_objects(zone, is_wet):
    # draws every object in a zone with a soft shadow underneath
    for i in zone_spots(zone):
        kind = SPOTS[i]["kind"]
        r = pygame.Rect(SPOTS[i]["rect"])
        if kind not in NO_SHADOW:
            soft_shadow((r.x + 4, r.bottom - 12, r.w - 8, 20), 0, 55, True)
        draw_object(kind, r, is_wet(i))

def clouds(points):
    t = pygame.time.get_ticks() / 1000.0
    for k, (cx, cy) in enumerate(points):
        x = (cx + t * (7 + 3 * k)) % (WIDTH + 220) - 110
        pygame.draw.ellipse(screen, (255, 255, 255), (x, cy, 110, 32))
        pygame.draw.ellipse(screen, (255, 255, 255), (x + 24, cy - 14, 66, 32))
        pygame.draw.ellipse(screen, (236, 244, 250), (x + 10, cy + 18, 90, 14))

def bg_yard():
    gradient((0, 80, WIDTH, 310), (132, 192, 238), (216, 238, 250))
    glow(900, 130, 90, (255, 230, 120))
    pygame.draw.circle(screen, YELLOW, (900, 130), 34)
    clouds(((120, 120), (560, 100), (780, 180)))
    for hx, hw, hh, col in ((0, 130, 90, (170, 196, 214)), (150, 110, 70, (180, 205, 220)), (760, 120, 80, (172, 198, 215)), (880, 120, 100, (168, 194, 212))):
        pygame.draw.rect(screen, col, (hx, 300 - hh, hw, hh + 92))
    gradient((0, 390, WIDTH, 250), (150, 205, 140), (120, 184, 116))
    pygame.draw.rect(screen, (118, 80, 54), (40, 300, 24, 140))
    sway = int(math.sin(pygame.time.get_ticks() / 700.0) * 4)
    pygame.draw.circle(screen, (84, 160, 96), (52 + sway, 262), 62)
    pygame.draw.circle(screen, (98, 178, 110), (24 + sway, 290), 38)
    pygame.draw.circle(screen, (110, 190, 120), (80 + sway, 240), 26)
    box((246, 218, 176), (300, 212, 400, 228), 6)
    pygame.draw.polygon(screen, (198, 86, 78), [(268, 216), (500, 110), (732, 216)])
    pygame.draw.polygon(screen, OUT, [(268, 216), (500, 110), (732, 216)], 2)
    pygame.draw.rect(screen, BROWN, (620, 130, 34, 60))
    for wx in (330, 620):
        box(SKY, (wx, 262, 76, 66), 4)
        pygame.draw.line(screen, WHITE, (wx + 38, 262), (wx + 38, 328), 3)
        pygame.draw.line(screen, WHITE, (wx, 295), (wx + 76, 295), 3)
    box((150, 100, 70), (500, 332, 70, 108), 6)
    pygame.draw.circle(screen, YELLOW, (556, 388), 4)
    pygame.draw.polygon(screen, (226, 212, 182), [(500, 450), (572, 450), (650, 640), (430, 640)])
    for fx in range(0, WIDTH, 36):
        pygame.draw.rect(screen, (214, 176, 120), (fx, 452, 14, 46))
    pygame.draw.rect(screen, (196, 156, 104), (0, 464, WIDTH, 6))
    pygame.draw.rect(screen, (196, 156, 104), (0, 486, WIDTH, 6))

def bg_inside():
    pygame.draw.rect(screen, (236, 222, 196), (0, 80, WIDTH, 380))
    pygame.draw.rect(screen, (214, 196, 164), (0, 424, WIDTH, 36))
    pygame.draw.rect(screen, (190, 146, 100), (0, 460, WIDTH, 180))
    for fx in range(0, WIDTH, 70):
        pygame.draw.line(screen, (170, 128, 86), (fx, 460), (fx - 30, 640), 2)
    box(SKY, (50, 128, 200, 190), 6, 4)
    pygame.draw.rect(screen, WHITE, (148, 128, 4, 190))
    pygame.draw.rect(screen, (200, 130, 160), (50, 128, 44, 190))
    pygame.draw.rect(screen, (200, 130, 160), (206, 128, 44, 190))
    box((250, 240, 210), (300, 120, 80, 58), 3, 3)
    pygame.draw.circle(screen, (110, 170, 120), (340, 150), 14)
    box((120, 92, 64), (380, 272, 260, 12), 2)
    pygame.draw.rect(screen, (120, 92, 64), (400, 284, 10, 18))
    pygame.draw.rect(screen, (120, 92, 64), (610, 284, 10, 18))
    box((92, 150, 160), (20, 372, 230, 90), 18)
    box((110, 170, 180), (20, 440, 230, 66), 14)
    pygame.draw.ellipse(screen, (196, 120, 110), (280, 560, 400, 70))
    box((150, 108, 70), (290, 410, 260, 16), 3)
    pygame.draw.rect(screen, (120, 84, 54), (302, 426, 12, 76))
    pygame.draw.rect(screen, (120, 84, 54), (526, 426, 12, 76))

def bg_market():
    gradient((0, 80, WIDTH, 370), (132, 192, 238), (216, 238, 250))
    clouds(((90, 110), (520, 100), (800, 130)))
    for x, w, col, sign in ((20, 290, (238, 196, 150), "STORE"), (330, 300, (160, 200, 226), "TEA"), (650, 330, (206, 226, 160), "FRUIT")):
        box(col, (x, 200, w, 240), 4)
        box(NAVY, (x + w // 2 - 62, 212, 124, 38), 8)
        draw_text(sign, x + w // 2, 231, F_BODY_B, WHITE, True)
        for k in range(w // 22):
            pygame.draw.rect(screen, RED if k % 2 == 0 else WHITE, (x + k * 22, 262, 22, 34))
        pygame.draw.rect(screen, (70, 60, 56), (x + w // 2 - 50, 330, 100, 110))
    pygame.draw.rect(screen, (204, 204, 208), (0, 440, WIDTH, 40))
    pygame.draw.rect(screen, (92, 98, 108), (0, 480, WIDTH, 160))
    for dx in range(10, WIDTH, 80):
        pygame.draw.rect(screen, WHITE, (dx, 566, 44, 6))

def bg_site():
    gradient((0, 80, WIDTH, 320), (132, 192, 238), (216, 238, 250))
    clouds(((100, 110), (420, 130)))
    for hx in range(0, 500, 100):
        pygame.draw.rect(screen, (236, 204, 170), (hx + 8, 322, 84, 70))
        pygame.draw.polygon(screen, (190, 90, 80), [(hx + 2, 326), (hx + 50, 288), (hx + 98, 326)])
        pygame.draw.rect(screen, SKY, (hx + 18, 342, 24, 22))
        pygame.draw.rect(screen, BROWN, (hx + 58, 354, 20, 38))
    pygame.draw.rect(screen, (160, 190, 150), (0, 390, WIDTH, 250))
    pygame.draw.rect(screen, (96, 102, 112), (0, 430, WIDTH, 210))
    pygame.draw.ellipse(screen, (120, 108, 92), (30, 470, 380, 140))
    pygame.draw.ellipse(screen, (140, 200, 140), (380, 440, 170, 60))
    for cx in (570, 690, 800):
        pygame.draw.rect(screen, (176, 176, 182), (cx, 200, 16, 190))
    for sy in (200, 280):
        pygame.draw.rect(screen, (150, 150, 158), (560, sy, 270, 14))
    for fx in range(520, 1000, 40):
        pygame.draw.polygon(screen, ORANGE, [(fx, 392), (fx + 20, 392), (fx + 40, 340), (fx + 20, 340)])
    pygame.draw.rect(screen, WHITE, (520, 338, 480, 4))
    pygame.draw.rect(screen, YELLOW, (930, 92, 16, 300))
    pygame.draw.rect(screen, YELLOW, (620, 98, 326, 12))
    pygame.draw.line(screen, OUT, (690, 110), (690, 196), 2)
    pygame.draw.rect(screen, OUT, (680, 196, 20, 8))

SCENE_BG = [bg_inside, bg_yard]

# ----- small drawing helpers for the scenes -----
def draw_spot_ring(index, colour, with_check=True):
    # Highlights one place from SPOTS with a coloured outline and a tick.
    rect = pygame.Rect(SPOTS[index]["rect"])
    pygame.draw.rect(screen, colour, rect.inflate(8, 8), 4, border_radius=14)
    if with_check:
        pygame.draw.circle(screen, colour, (rect.right, rect.top), 14)
        draw_check(rect.right, rect.top, 6, WHITE, 3)
def draw_star(cx, cy, radius, colour):
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.45
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    pygame.draw.polygon(screen, colour, points)

# ============================================================
# GAME VARIABLES (these change while the game is played)
# ============================================================
state = "menu"
dt = 0.0
cur_zone = 0

toast_text = ""
toast_colour = GREEN
toast_time = 0.0

# Stage 1
s1_found = set()
s1_card = None
s1_card_t = 0.0
s1_card_back = None
s1_card_front = None
s1_hint_t = 0.0

# Stage 2 (run)
run_time = 0.0
nutrition = 40
cards_got = set()
px, py = 500, 420
facing = 1
step = 0.0
items = []
mosquitoes = []
floaters = []
boost_t = 0.0
stun_t = 0.0
invul_t = 0.0
fact = None
fact_t = 0.0
foods_eaten = 0
red_hits = 0
mosquito_hits = 0

# Stage 3
s3_tool = None
s3_clean = set()
s3_mistakes = 0
pledge_habits = set()
pledge_day = None
pledge_surface = None
pledge_saved = False

# Stage 4
dress_on = set()
dress_wrong = set()
dress_mistakes = 0
dress_msg = ""
dress_msg_colour = GREEN
fact_page = 0
fact_day = 1
virus_open = set()
virus_t = [0.0, 0.0, 0.0, 0.0]
virus_cards = None
myth_index = 0
myth_score = 0
myth_answered = False
myth_ok = False
quiz_index = 0
quiz_score = 0
quiz_tried = set()
quiz_solved = False
quiz_first_try = True
quiz_msg = ""
quiz_msg_colour = GREEN

# Run effects and Boss fight
fade_t = 0.0
shake_t = 0.0
particles = []
boss_wave = 1
boss_hp = 0
boss_max = 1
boss_x = 500.0
boss_y = -120.0
boss_dir = 1
boss_enter = 0.0
boss_flash = 0.0
boss_atk = 1.5
boss_phase = 0
boss_t = 0.0
boss_px = 500.0
boss_invul = 0.0
boss_result = None
boss_reason = ""
ammo = 0
platelets = 100
shoot_cd = 0.0
shots = []
blobs = []
minis = []
wave_start_ammo = 0
wave_start_plat = 100
boss_hits = 0

ZONE_SHORT = ["Inside the house", "Outside the house"]

# Button rectangles (drawing and clicking use the same numbers)
PLAY_RECT = pygame.Rect(390, 250, 220, 56)
CREDITS_RECT = pygame.Rect(390, 326, 220, 56)
MENU_BACK_RECT = pygame.Rect(390, 628, 220, 54)
BOSS_GO_RECT = pygame.Rect(390, 596, 220, 54)
BOSS_BTN1 = pygame.Rect(240, 420, 240, 54)
BOSS_BTN2 = pygame.Rect(520, 420, 240, 54)
GO_RECT = pygame.Rect(390, 560, 220, 54)
HINT_RECT = pygame.Rect(556, 14, 104, 52)
NEXT_BAR_RECT = pygame.Rect(716, 648, 264, 44)
NEXT3_RECT = pygame.Rect(18, 592, 264, 44)
RUN_END_RECT = pygame.Rect(340, 628, 320, 54)
NUT_GO_RECT = pygame.Rect(390, 630, 220, 54)
TOOL_RECTS = [pygame.Rect(18 + i * 322, 648, 310, 44) for i in range(3)]
HABIT_RECTS = [pygame.Rect(40, 130 + i * 56, 480, 48) for i in range(6)]
DAY_CHIPS = [pygame.Rect(40 + i * 70, 520, 64, 44) for i in range(7)]
PLEDGE_GO_RECT = pygame.Rect(560, 484, 420, 54)
DRESS_RECTS = [pygame.Rect(590, 122 + i * 58, 380, 50) for i in range(6)]
DRESS_NEXT_RECT = pygame.Rect(590, 616, 380, 54)
MYTH_RECT = pygame.Rect(130, 380, 350, 76)
FACT_RECT = pygame.Rect(520, 380, 350, 76)
MYTH_NEXT_RECT = pygame.Rect(700, 600, 170, 50)
QUIZ_RECTS = [pygame.Rect(70, 235 + i * 76, 860, 64) for i in range(3)]
QUIZ_NEXT_RECT = pygame.Rect(740, 604, 190, 52)
AGAIN_RECT = pygame.Rect(390, 628, 220, 54)

def go_to(new_state):
    global state, fade_t
    state = new_state
    fade_t = 0.3

def reset_game():
    global s1_found, s1_card, s1_hint_t, s3_tool, s3_clean, s3_mistakes, cur_zone
    global pledge_habits, pledge_day, pledge_surface, pledge_saved
    global dress_on, dress_wrong, dress_mistakes, dress_msg, fact_page, fact_day, virus_open, virus_t
    global myth_index, myth_score, myth_answered
    global quiz_index, quiz_score, quiz_tried, quiz_solved, quiz_first_try, quiz_msg
    global foods_eaten, red_hits, mosquito_hits, nutrition, cards_got
    s1_found = set()
    s1_card = None
    s1_hint_t = 0.0
    cur_zone = 0
    s3_tool = None
    s3_clean = set()
    s3_mistakes = 0
    pledge_habits = set()
    pledge_day = None
    pledge_surface = None
    pledge_saved = False
    dress_on = set()
    dress_wrong = set()
    dress_mistakes = 0
    dress_msg = ""
    fact_page = 0
    fact_day = 1
    virus_open = set()
    virus_t = [0.0, 0.0, 0.0, 0.0]
    myth_index = 0
    myth_score = 0
    myth_answered = False
    quiz_index = 0
    quiz_score = 0
    quiz_tried = set()
    quiz_solved = False
    quiz_first_try = True
    quiz_msg = ""
    foods_eaten = 0
    red_hits = 0
    mosquito_hits = 0
    nutrition = 40
    cards_got = set()

def set_toast(text, colour, seconds=3.0):
    global toast_text, toast_colour, toast_time
    toast_text = text
    toast_colour = colour
    toast_time = seconds

def show_toast(y=92):
    global toast_time
    if toast_time > 0:
        toast_time -= dt
        toast(toast_text, toast_colour, y)

def real_found_count():
    count = 0
    for i in s1_found:
        if SPOTS[i]["breeding"]:
            count += 1
    return count

def zone_progress(mode, z):
    # (done, total) real places in zone z. mode "s1" = found, "s3" = fixed
    done_set = s1_found if mode == "s1" else s3_clean
    real = zone_real(z)
    done = 0
    for i in real:
        if i in done_set:
            done += 1
    return done, len(real)

def all_done(mode):
    done_set = s1_found if mode == "s1" else s3_clean
    for i in REAL_SPOTS:
        if i not in done_set:
            return False
    return True

def hovered_spot():
    pos = pygame.mouse.get_pos()
    for i in zone_spots(cur_zone):
        if pygame.Rect(SPOTS[i]["rect"]).collidepoint(pos):
            return i
    return None

# ============================================================
# MENU AND CREDITS
# ============================================================
def draw_menu():
    seconds = pygame.time.get_ticks() / 1000.0
    gradient((0, 0, WIDTH, 440), (112, 176, 234), (224, 241, 252))
    glow(880, 90, 110, (255, 230, 120))
    pygame.draw.circle(screen, YELLOW, (880, 90), 38)
    clouds(((60, 200), (420, 170), (700, 240)))
    gradient((0, 440, WIDTH, 260), (150, 205, 140), (104, 170, 104))
    for bx, by, col in ((20, 330, (238, 190, 143)), (760, 340, (215, 202, 170)), (880, 380, (200, 220, 240))):
        soft_shadow((bx + 6, by + 120, 150, 24), 0, 50, True)
        box(col, (bx, by, 140, 130), 6)
        pygame.draw.polygon(screen, (198, 86, 78), [(bx - 10, by + 8), (bx + 70, by - 44), (bx + 150, by + 8)])
        box(SKY, (bx + 22, by + 44, 34, 40), 4)
        box(SKY, (bx + 84, by + 44, 34, 40), 4)
    panel((130, 30, 740, 140), NAVY, BLUE, 24, 4)
    draw_text("DENGUE RESCUE RUN", WIDTH // 2, 88, F_TITLE, WHITE, True)
    draw_text("Learn it. Prevent it. Share it.", WIDTH // 2, 138, F_BODY, (200, 220, 238), True)
    panel((100, 184, 800, 44), WHITE, BLUE, 14, 3)
    draw_text("There is no cure for dengue. Preventing it is the answer.", WIDTH // 2, 206, F_BODY, NAVY, True)
    soft_shadow((120, 470, 150, 22), 0, 60, True)
    draw_player(195, 360 + math.sin(seconds * 6) * 3, 1.9, 1, seconds * 8)
    draw_mosquito(810, 330 + math.sin(seconds * 3) * 14, 2.2, seconds)
    button(PLAY_RECT, "PLAY", GREEN, WHITE, F_H2)
    button(CREDITS_RECT, "CREDITS", PURPLE)
    draw_text("Press ESC to quit", WIDTH // 2, 680, F_TINY, (240, 250, 240), True)

def draw_credits():
    top_bar("CREDITS")
    panel((140, 104, 720, 500))
    draw_text("Made by", WIDTH // 2, 150, F_BODY, GREY, True)
    for i, name in enumerate(["Ashish Kumar", "Kausarali Mustafa Cochinwala", "Sahil Kumar"]):
        draw_text(name, WIDTH // 2, 214 + i * 56, F_H2, NAVY, True)
    draw_text("Supervised by", WIDTH // 2, 410, F_BODY, GREY, True)
    draw_text("Javeria Samad", WIDTH // 2, 458, F_H2, NAVY, True)
    button(MENU_BACK_RECT, "BACK", BLUE)

# ============================================================
# STAGE 1: FIND THE BREEDING PLACES
# ============================================================
def draw_s1_intro():
    seconds = pygame.time.get_ticks() / 1000.0
    top_bar("STAGE 1  |  FIND THE BREEDING PLACES")
    panel((60, 110, 880, 420))
    y = 160
    for line in ["Dengue mosquitoes breed in CLEAN, still water.", "Visit two places: inside and outside the house.", "Tap what holds still water."]:
        pygame.draw.circle(screen, BLUE, (100, y + 14), 8)
        y = paragraph(line, 124, y, 440, F_H2, NAVY, 6) + 30
    draw_player(730, 300, 2.0, -1, 0)
    draw_mosquito(850, 200 + math.sin(seconds * 3) * 10, 1.8, seconds)
    pygame.draw.ellipse(screen, (225, 232, 238), (680, 372, 100, 16))
    button(GO_RECT, "START", GREEN)

BRIEF_LINES = [
    ["Still water indoors can hide mosquito eggs.", "Find the breeding places. Some things are safe!"],
    ["Open water outdoors is the easiest for mosquitoes.", "Find the breeding places. Watch for safe look-alikes!"],
]

def draw_brief(mode):
    # A short card before each place. Stage 1: what to look for. Stage 3: what you will clean.
    seconds = pygame.time.get_ticks() / 1000.0
    stage = "STAGE 1" if mode == "s1" else "STAGE 3"
    top_bar("%s  |  PLACE %d OF 2" % (stage, cur_zone + 1))
    panel((120, 110, 760, 440))
    draw_text(ZONES[cur_zone]["name"].upper(), WIDTH // 2, 150, F_H1, NAVY, True)
    if mode == "s1":
        y = 230
        for line in BRIEF_LINES[cur_zone]:
            y = paragraph(line, 160, y, 680, F_H2, INK, 6) + 28
        draw_text("%d breeding places are hiding here." % len(zone_real(cur_zone)), WIDTH // 2, 420, F_BODY_B, GREEN, True)
    else:
        draw_text("These are the places you will clean:", 160, 214, F_H2, INK)
        y = 264
        for i in zone_real(cur_zone):
            pygame.draw.circle(screen, ORANGE, (190, y + 14), 8)
            draw_text(SPOTS[i]["name"], 214, y, F_H2, NAVY)
            y += 50
        draw_text("Pick a tool at the bottom, then tap the place.", WIDTH // 2, 520, F_BODY, GREY, True)
    draw_mosquito(820, 160 + math.sin(seconds * 3) * 8, 1.2, seconds)
    button(GO_RECT.move(0, 20), "GO", GREEN)

def draw_header_meter(mode, zone=None):
    # top-right widget: Found x/y in Stage 1, outbreak risk bar in Stage 3
    panel((672, 14, 184, 52), WHITE, SKY, 12)
    if mode == "s1":
        if zone is None:
            draw_text("Found  %d / %d" % (real_found_count(), len(REAL_SPOTS)), 764, 40, F_BODY_B, GREEN, True)
        else:
            done, total = zone_progress("s1", zone)
            draw_text("Here  %d / %d" % (done, total), 764, 40, F_BODY_B, GREEN, True)
    else:
        risk = int(100 * (len(REAL_SPOTS) - len(s3_clean)) / len(REAL_SPOTS))
        draw_text("RISK", 700, 40, F_SMALL, GREY, True)
        pygame.draw.rect(screen, (225, 230, 235), (726, 30, 116, 20), border_radius=8)
        pygame.draw.rect(screen, RED if risk > 50 else (ORANGE if risk > 0 else GREEN), (726, 30, int(1.16 * risk), 20), border_radius=8)

def ambient_mosquitoes(count):
    seconds = pygame.time.get_ticks() / 1000.0
    for k in range(count):
        mx = 120 + (k * 211) % 760 + math.sin(seconds * 1.1 + k) * 30
        my = 262 + (k * 97) % 170 + math.cos(seconds * 1.5 + k * 2) * 14
        draw_mosquito(mx, my, 1.0, seconds + k)

def open_card(i):
    global s1_card, s1_card_t, s1_card_back, s1_card_front
    spot = SPOTS[i]
    s1_card = i
    s1_card_t = 0.0
    colour = GREEN if spot["breeding"] else ORANGE
    head = "BREEDING PLACE FOUND!" if spot["breeding"] else "NOT A BREEDING PLACE"
    picture = lambda face: on_surface(face, draw_object, spot["kind"], (44, 100, 190, 160))
    s1_card_back = make_card_back(700, 330, colour)
    s1_card_front = make_card_face(700, 330, head, colour, spot["name"], spot["why"], picture, "Click to continue")

def draw_zone1():
    global s1_card_t, s1_hint_t
    top_bar("%s (%d/2)" % (ZONE_SHORT[cur_zone].upper(), cur_zone + 1))
    SCENE_BG[cur_zone]()
    draw_scene_objects(cur_zone, lambda i: True)
    for i in zone_spots(cur_zone):
        if i in s1_found:
            draw_spot_ring(i, GREEN if SPOTS[i]["breeding"] else ORANGE)
    button(HINT_RECT, "HINT", PURPLE)
    draw_header_meter("s1", cur_zone)
    gradient((0, 640, WIDTH, 60), (30, 50, 80), (18, 32, 52))
    draw_text("Tap things to check them.", 24, 659, F_BODY, WHITE)
    done, total = zone_progress("s1", cur_zone)
    if done == total:
        button(NEXT_BAR_RECT, "NEXT", GREEN)
    over = hovered_spot() if s1_card is None else None
    if over is not None:
        rect = pygame.Rect(SPOTS[over]["rect"])
        pygame.draw.rect(screen, WHITE, rect.inflate(8, 8), 3, border_radius=12)
        tooltip(SPOTS[over]["name"], rect)
    show_toast()
    if s1_card is not None:
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 130))
        screen.blit(shade, (0, 0))
        s1_card_t += dt
        draw_flip(s1_card_back, s1_card_front, WIDTH // 2, 360, min(1.0, s1_card_t / 0.8))

def show_hint():
    # Gives a written clue about the next place you have not found in this zone.
    for i in zone_real(cur_zone):
        if i not in s1_found:
            set_toast("Hint: " + HINTS[SPOTS[i]["name"]], PURPLE, 4.5)
            return
    set_toast("You found everything here. Press NEXT.", GREEN, 3.0)

def s1_event(event):
    global s1_card, s1_hint_t, cur_zone
    if event.type == pygame.KEYDOWN and event.key == pygame.K_h:
        show_hint()
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if s1_card is not None:
            if s1_card_t >= 0.8:
                s1_card = None
            return
        done, total = zone_progress("s1", cur_zone)
        if done == total and NEXT_BAR_RECT.collidepoint(event.pos):
            if cur_zone == 0:
                cur_zone = 1
                go_to("s1_brief")
            else:
                go_to("insight")
            return
        if HINT_RECT.collidepoint(event.pos):
            show_hint()
            return
        for i in zone_spots(cur_zone):
            if pygame.Rect(SPOTS[i]["rect"]).collidepoint(event.pos):
                s1_found.add(i)
                play("good" if SPOTS[i]["breeding"] else "bad")
                open_card(i)
                return
        set_toast("Nothing here. Keep looking!", GREY, 1.5)

def draw_insight():
    top_bar("STAGE 1 COMPLETE")
    panel((180, 120, 640, 400), PALE_GREEN, GREEN)
    draw_text("%d / %d" % (real_found_count(), len(REAL_SPOTS)), WIDTH // 2, 200, F_TITLE, GREEN, True)
    draw_text("breeding places found, all around our homes.", WIDTH // 2, 290, F_H2, NAVY, True)
    draw_text("Fogging cannot empty a vase or a drum.", WIDTH // 2, 380, F_BODY_B, INK, True)
    draw_text("Only we can.", WIDTH // 2, 420, F_BODY_B, INK, True)
    button(GO_RECT.move(0, 36), "NEXT", GREEN)


# ============================================================
# NUTRITION LESSON (before the run)
# ============================================================
def draw_nut_intro():
    top_bar("BEFORE THE RUN  |  WHY FOOD MATTERS")
    panel((30, 98, 620, 520))
    bullets([
        "Eat light foods and drink lots of fluids.",
        "Red fruit is nutritious but can look like blood, so skip it.",
        "There is no cure for dengue. Food only helps your body cope.",
    ], 55, 112, 570, F_BUL, INK, 8)
    draw_text("GOOD", 55, 326, F_BODY_B, GREEN)
    for i, k in enumerate(GOOD_FOODS):
        draw_food(k, 92 + (i % 6) * 100, 382 + (i // 6) * 54, 0.75)
    draw_text("SKIP WHILE ILL", 55, 524, F_BODY_B, RED)
    for i, k in enumerate(BAD_FOODS):
        draw_food(k, 92 + i * 100, 574, 0.75)
    paragraph("Just a game meter. Food does not cure dengue.", 420, 562, 210, F_SMALL, GREY)
    panel((670, 98, 300, 520), PALE_GREEN, GREEN)
    draw_text("HOW TO PLAY", 820, 126, F_H2, GREEN, True)
    y = paragraph("Run with the arrow keys or W A S D.", 692, 166, 256, F_BUL)
    y = paragraph("Grab the good foods. Dodge mosquitoes and red fruit.", 692, y + 14, 256, F_BUL)
    y = paragraph("You have %d seconds." % RUN_SECONDS, 692, y + 14, 256, F_BUL)
    y = paragraph("The more nutrients you collect, the more ammo you get for the boss.", 692, y + 14, 256, F_BUL)
    button(NUT_GO_RECT, "START THE RUN", GREEN)

# ============================================================
# EFFECTS: little bursts of colour
# ============================================================
def burst(x, y, colour, count=10):
    for k in range(count):
        angle = random.uniform(0, 6.28)
        speed = random.uniform(60, 220)
        particles.append({"x": x, "y": y, "vx": math.cos(angle) * speed, "vy": math.sin(angle) * speed, "t": random.uniform(0.35, 0.7), "c": colour})

def update_particles():
    for p in particles[:]:
        p["t"] -= dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["vy"] += 300 * dt
        if p["t"] <= 0:
            particles.remove(p)

def draw_particles():
    for p in particles:
        pygame.draw.circle(screen, p["c"], (int(p["x"]), int(p["y"])), max(2, int(6 * p["t"])))

def shake_screen(amount=6):
    # copies the finished picture and draws it again a little off-centre
    frame = screen.copy()
    screen.fill((0, 0, 0))
    screen.blit(frame, (random.randint(-amount, amount), random.randint(-amount, amount)))

# ============================================================
# STAGE 2: NUTRITION RUN (foods lie on the ground; YOU run to them)
# Mosquitoes get faster AND there are more of them as time passes.
# ============================================================
food_bag = []     # foods waiting to appear, so every good food shows up during a run
RUN_DECOR = []
_decor_random = random.Random(7)
for _i in range(70):
    RUN_DECOR.append((_decor_random.randint(10, 990), _decor_random.randint(190, 690),
                      _decor_random.choice([(255, 255, 255), (255, 225, 120), (240, 160, 190)])))

def start_run():
    global run_time, nutrition, cards_got, px, py, facing, step, items, mosquitoes, floaters
    global boost_t, stun_t, invul_t, fact, foods_eaten, red_hits, mosquito_hits, shake_t, particles
    run_time = 0.0
    nutrition = 40
    cards_got = set()
    px, py = 500, 420
    facing = 1
    step = 0.0
    items = []
    food_bag.clear()
    mosquitoes = []
    floaters = []
    particles = []
    boost_t = 0.0
    stun_t = 0.0
    invul_t = 0.0
    shake_t = 0.0
    fact = None
    foods_eaten = 0
    red_hits = 0
    mosquito_hits = 0
    for i in range(2):
        spawn_mosquito()
    for i in range(8):
        spawn_item()
    go_to("run")

def spawn_item():
    for attempt in range(40):
        x = random.randint(60, 940)
        y = random.randint(215, 590)
        if math.hypot(x - px, y - py) < 120:
            continue
        too_close = False
        for other in items:
            if math.hypot(x - other["x"], y - other["y"]) < 80:
                too_close = True
        if too_close:
            continue
        if random.random() < 0.14:
            kind = random.choice(BAD_FOODS)
        else:
            if not food_bag:
                food_bag.extend(GOOD_FOODS)
                random.shuffle(food_bag)
            kind = food_bag.pop()
        items.append({"kind": kind, "x": x, "y": y})
        return
def spawn_mosquito():
    for attempt in range(40):
        x = random.randint(60, 940)
        y = random.randint(215, 590)
        if math.hypot(x - px, y - py) > 250:
            break
    mosquitoes.append({"x": x, "y": y, "angle": random.uniform(0, 6.28), "turn": random.uniform(0.5, 2.0), "t": random.random() * 5})
def show_fact(title, text, colour, group=""):
    # Builds the small card that pops up after you pick something up.
    global fact, fact_t
    face = pygame.Surface((330, 96), pygame.SRCALPHA)
    panel((0, 0, 330, 96), WHITE, colour, 16, 4, face)
    draw_text(title, 14, 8, F_BODY_B, colour, False, face)
    if group != "":
        tag = group.upper()
        draw_text(tag, 316 - F_TINY.size(tag)[0], 16, F_TINY, GREY, False, face)
    paragraph(text, 14, 42, 304, F_SMALL, INK, 1, face)
    fact = face
    fact_t = 0.0

def update_run():
    global run_time, px, py, facing, step, boost_t, stun_t, invul_t, nutrition
    global foods_eaten, red_hits, mosquito_hits, fact_t, shake_t
    run_time += dt
    keys = pygame.key.get_pressed()
    dx = 0
    dy = 0
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx += 1
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx -= 1
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        dy += 1
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        dy -= 1
    speed = 250
    if boost_t > 0:
        speed += 80
    if stun_t > 0:
        speed *= 0.5
    if dx != 0 and dy != 0:
        speed *= 0.7071
    px += dx * speed * dt
    py += dy * speed * dt
    px = max(35, min(965, px))
    py = max(190, min(595, py))
    if dx != 0:
        facing = dx
    if dx != 0 or dy != 0:
        step += dt * 14
    boost_t = max(0.0, boost_t - dt)
    stun_t = max(0.0, stun_t - dt)
    invul_t = max(0.0, invul_t - dt)
    shake_t = max(0.0, shake_t - dt)
    fact_t += dt
    # mosquitoes: faster and more of them as the seconds pass
    mosquito_speed = min(220, 85 + run_time * 5.0)
    wanted = min(6, 2 + int(run_time // 5))
    while len(mosquitoes) < wanted:
        spawn_mosquito()
    for m in mosquitoes:
        m["t"] += dt
        m["turn"] -= dt
        if m["turn"] <= 0:
            m["angle"] = random.uniform(0, 6.28)
            m["turn"] = random.uniform(0.6, 1.6)
        m["x"] += math.cos(m["angle"]) * mosquito_speed * dt
        m["y"] += math.sin(m["angle"]) * mosquito_speed * dt
        if m["x"] < 40 or m["x"] > 960:
            m["angle"] = math.pi - m["angle"]
            m["x"] = max(40, min(960, m["x"]))
        if m["y"] < 200 or m["y"] > 600:
            m["angle"] = -m["angle"]
            m["y"] = max(200, min(600, m["y"]))
        if invul_t <= 0 and math.hypot(m["x"] - px, m["y"] - (py + 20)) < 36:
            nutrition = max(0, nutrition - 12)
            mosquito_hits += 1
            play("bite")
            stun_t = 0.8
            invul_t = 1.5
            shake_t = 0.35
            burst(px, py + 20, RED, 14)
            cards_got.add("MOSQUITO")
            show_fact(MOSQUITO_CARD[0], MOSQUITO_CARD[1], RED)
            floaters.append({"text": "-12", "x": px, "y": py - 40, "t": 1.0, "colour": RED})
    # pick up food
    for it in items[:]:
        if math.hypot(it["x"] - px, it["y"] - (py + 25)) < 42:
            info = FOODS[it["kind"]]
            if info[0] == "good":
                nutrition = min(100, nutrition + 9)
                foods_eaten += 1
                play("eat")
                floaters.append({"text": "+9", "x": px, "y": py - 40, "t": 1.0, "colour": GREEN})
                burst(it["x"], it["y"], (120, 220, 130), 10)
                colour = GREEN
            else:
                nutrition = max(0, nutrition - 6)
                red_hits += 1
                play("bad")
                floaters.append({"text": "-6", "x": px, "y": py - 40, "t": 1.0, "colour": RED})
                burst(it["x"], it["y"], (230, 110, 110), 8)
                colour = RED
            if it["kind"] == "WATER":
                boost_t = 3.0
            show_fact(info[1], info[2], colour, info[3])
            cards_got.add(it["kind"])
            items.remove(it)
    while len(items) < 8:
        spawn_item()
        if len(items) < 8 and random.random() < 0.5:
            break
    for f in floaters[:]:
        f["t"] -= dt
        f["y"] -= 45 * dt
        if f["t"] <= 0:
            floaters.remove(f)
    update_particles()
    if run_time >= RUN_SECONDS:
        begin_boss()

def nutrition_label():
    if nutrition >= 70:
        return "STRONG", GREEN
    if nutrition >= 40:
        return "OK", ORANGE
    return "LOW", RED

def draw_run():
    seconds = pygame.time.get_ticks() / 1000.0
    screen.fill((170, 212, 150))
    gradient((0, 0, WIDTH, 150), (132, 192, 238), (216, 238, 250))
    clouds(((80, 40), (520, 70), (820, 30)))
    pygame.draw.rect(screen, (110, 170, 105), (0, 140, WIDTH, 50))
    for tx in range(20, WIDTH, 90):
        sway = int(math.sin(seconds * 1.4 + tx) * 3)
        pygame.draw.rect(screen, BROWN, (tx - 5, 140, 10, 36))
        pygame.draw.circle(screen, (84, 150, 92), (tx + sway, 138), 32)
        pygame.draw.circle(screen, (100, 170, 108), (tx - 10 + sway, 128), 18)
    gradient((0, 190, WIDTH, 510), (172, 214, 152), (150, 200, 134))
    pygame.draw.rect(screen, (225, 212, 184), (0, 330, WIDTH, 100))
    pygame.draw.rect(screen, (205, 192, 164), (0, 330, WIDTH, 5))
    pygame.draw.rect(screen, (205, 192, 164), (0, 425, WIDTH, 5))
    for dash in range(0, WIDTH, 80):
        pygame.draw.rect(screen, WHITE, (dash, 378, 40, 6), border_radius=3)
    for fx, fy, fc in RUN_DECOR:
        pygame.draw.circle(screen, fc, (fx, fy), 3)
    for bx, by in ((120, 250), (800, 500), (300, 600)):
        soft_shadow((bx - 4, by + 18, 80, 14), 0, 50, True)
        pygame.draw.rect(screen, (150, 108, 70), (bx, by, 70, 10), border_radius=3)
        pygame.draw.rect(screen, (110, 80, 54), (bx + 6, by + 10, 6, 14))
        pygame.draw.rect(screen, (110, 80, 54), (bx + 58, by + 10, 6, 14))
    for it in items:
        bob = math.sin(seconds * 4 + it["x"]) * 3
        soft_shadow((it["x"] - 18, it["y"] + 18, 36, 10), 0, 55, True)
        draw_food(it["kind"], it["x"], it["y"] + bob, 1.0)
    for m in mosquitoes:
        draw_mosquito(m["x"], m["y"], 1.1, m["t"])
    soft_shadow((px - 26, py + 66, 52, 14), 0, 60, True)
    if invul_t <= 0 or int(seconds * 10) % 2 == 0:
        draw_player(px, py, 1.0, facing, step, "short", "pants", True)
    for f in floaters:
        draw_text(f["text"], f["x"], f["y"], F_H2, f["colour"], True)
    draw_particles()
    panel((14, 12, 972, 94), WHITE, SKY)
    draw_text("TIME", 38, 22, F_SMALL, GREY)
    draw_text("%d" % max(0, int(RUN_SECONDS - run_time) + 1), 38, 44, F_H1, RED if RUN_SECONDS - run_time < 8 else NAVY)
    draw_text("FLASHCARDS", 140, 22, F_SMALL, GREY)
    draw_text("%d / %d" % (len(cards_got), DECK_SIZE), 140, 44, F_H1, PURPLE)
    label, label_colour = nutrition_label()
    draw_text("NUTRITION LEVEL", 300, 22, F_SMALL, GREY)
    pygame.draw.rect(screen, (225, 230, 235), (300, 52, 260, 24), border_radius=10)
    pygame.draw.rect(screen, label_colour, (300, 52, max(6, int(2.6 * nutrition)), 24), border_radius=10)
    draw_text(label, 572, 50, F_BODY_B, label_colour)
    draw_text("GREEN name = collect", 705, 24, F_SMALL, GREEN)
    draw_text("RED name or mosquito = avoid", 705, 48, F_SMALL, RED)
    if boost_t > 0:
        draw_text("WATER BOOST!", 705, 74, F_SMALL, BLUE)
    draw_text("Arrow keys or W A S D to run   |   ESC to skip ahead", WIDTH // 2, 682, F_SMALL, NAVY, True)
    if fact is not None and fact_t < 2.5:
        # the card goes on the side the player is running away from, so it never hides the player
        card_w = fact.get_width()
        on_left = facing > 0
        if on_left and px < 20 + card_w + 60:
            on_left = False
        elif not on_left and px > WIDTH - 20 - card_w - 60:
            on_left = True
        screen.blit(fact, (20 if on_left else WIDTH - 20 - card_w, 112))
    if shake_t > 0:
        shake_screen(6)

def run_event(event):
    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
        begin_boss()

# ============================================================
# STAGE 2B: BOSS FIGHT - THE MOSQUITO QUEEN
# Your nutrition is your ammo. The boss shoots virus blobs back, and every
# hit lowers your platelets. A short slide afterwards explains platelets.
# ============================================================
AMMO_BASE = 30          # every player starts the boss fight with this many shots
AMMO_PER_POINT = 2      # plus this many for every nutrition point

def begin_boss():
    global boss_wave, ammo, platelets
    boss_wave = 1
    ammo = AMMO_BASE + AMMO_PER_POINT * nutrition
    platelets = 100
    go_to("boss_intro")

def start_boss_wave(wave, retry=False):
    global boss_wave, boss_hp, boss_max, boss_x, boss_y, boss_dir, boss_enter, boss_flash, boss_atk, boss_phase
    global boss_t, boss_px, boss_invul, boss_result, boss_reason, shoot_cd, shots, blobs, minis, particles
    global wave_start_ammo, wave_start_plat, ammo, platelets, boss_hits
    boss_wave = wave
    if retry:
        ammo = wave_start_ammo
        platelets = wave_start_plat
    else:
        wave_start_ammo = ammo
        wave_start_plat = platelets
    boss_max = 35
    boss_hp = boss_max
    boss_x = 500.0
    boss_y = -120.0
    boss_dir = 1
    boss_enter = 0.0
    boss_flash = 0.0
    boss_atk = 1.6
    boss_phase = 0
    boss_t = 0.0
    boss_px = 500.0
    boss_invul = 0.0
    boss_result = None
    boss_reason = ""
    shoot_cd = 0.0
    shots = []
    blobs = []
    minis = []
    particles = []
    boss_hits = 0
    go_to("boss")

def update_boss():
    global boss_x, boss_y, boss_dir, boss_enter, boss_flash, boss_atk, boss_phase, boss_t, boss_px, boss_invul
    global boss_result, boss_reason, ammo, platelets, shoot_cd, boss_hp, shake_t, boss_hits
    boss_t += dt
    update_particles()
    shake_t = max(0.0, shake_t - dt)
    boss_flash = max(0.0, boss_flash - dt)
    boss_invul = max(0.0, boss_invul - dt)
    if boss_result is not None:
        return
    keys = pygame.key.get_pressed()
    move = 0
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        move += 1
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        move -= 1
    boss_px = max(45, min(955, boss_px + move * 340 * dt))
    boss_enter = min(1.0, boss_enter + dt / 1.5)
    ease = 1 - (1 - boss_enter) ** 2
    boss_y = -120 + 370 * ease
    fighting = boss_enter >= 1.0
    shoot_cd = max(0.0, shoot_cd - dt)
    if fighting and keys[pygame.K_SPACE] and shoot_cd <= 0 and ammo > 0:
        shots.append({"x": boss_px, "y": 545, "kind": random.choice(GOOD_FOODS)})
        ammo -= 1
        play("shoot")
        shoot_cd = 0.2
    for sh in shots[:]:
        sh["y"] -= 560 * dt
        hit = False
        if fighting and abs(sh["x"] - boss_x) < 135 and abs(sh["y"] - boss_y) < 50:
            boss_hp -= 1
            play("hit")
            boss_hits += 1
            boss_flash = 0.12
            burst(sh["x"], sh["y"], (255, 210, 90), 6)
            hit = True
        else:
            for m in minis[:]:
                if math.hypot(sh["x"] - m["x"], sh["y"] - m["y"]) < 30:
                    minis.remove(m)
                    burst(m["x"], m["y"], (130, 230, 130), 8)
                    hit = True
                    break
        if hit or sh["y"] < 60:
            shots.remove(sh)
    if fighting:
        frac = max(0.0, boss_hp / boss_max)
        speed = 110 + 130 * (1 - frac)
        boss_x += boss_dir * speed * dt
        if boss_x > 850:
            boss_x = 850
            boss_dir = -1
        if boss_x < 150:
            boss_x = 150
            boss_dir = 1
        boss_atk -= dt
        if boss_atk <= 0:
            boss_atk = max(0.55, 1.5 - 0.8 * (1 - frac))
            count = 1
            for k in range(count):
                spread = (k - (count - 1) / 2.0) * 90
                aim = (boss_px - boss_x) * 0.55 + spread
                blobs.append({"x": boss_x + 60, "y": boss_y + 40, "vx": max(-170, min(170, aim)), "vy": 230})
        if (boss_phase == 0 and frac < 0.66) or (boss_phase == 1 and frac < 0.33):
            boss_phase += 1
            for k in range(2):
                minis.append({"x": boss_x - 80 + k * 160, "y": boss_y + 40, "t": random.random() * 5})
    for b in blobs[:]:
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        if b["y"] > 700 or b["x"] < -20 or b["x"] > 1020:
            blobs.remove(b)
        elif boss_invul <= 0 and math.hypot(b["x"] - boss_px, b["y"] - 598) < 34:
            blobs.remove(b)
            platelets = max(0, platelets - 10)
            play("bite")
            boss_invul = 0.9
            shake_t = 0.3
            burst(boss_px, 598, RED, 12)
    for m in minis[:]:
        m["t"] += dt
        m["y"] += 150 * dt
        m["x"] += math.sin(m["t"] * 4) * 90 * dt + (boss_px - m["x"]) * 0.6 * dt
        if m["y"] > 690:
            minis.remove(m)
        elif boss_invul <= 0 and math.hypot(m["x"] - boss_px, m["y"] - 598) < 36:
            minis.remove(m)
            platelets = max(0, platelets - 8)
            play("bite")
            boss_invul = 0.9
            shake_t = 0.3
            burst(boss_px, 598, RED, 12)
    if boss_hp <= 0:
        boss_result = "won"
        play("win")
        burst(boss_x, boss_y, (255, 210, 90), 40)
        blobs.clear()
        minis.clear()
    elif platelets <= 0:
        boss_result = "lost"
        boss_reason = "platelets"
    elif ammo <= 0 and len(shots) == 0 and fighting:
        boss_result = "lost"
        boss_reason = "ammo"

def draw_boss_backdrop(seconds):
    gradient((0, 0, WIDTH, 700), (50, 44, 104), (244, 156, 112))
    for k in range(26):
        if (int(seconds * 2) + k) % 5 != 0:
            pygame.draw.circle(screen, (255, 255, 230), ((k * 97) % WIDTH, 100 + (k * 53) % 220), 1 + k % 2)
    for k in range(16):
        h = 60 + (k * 53) % 90
        pygame.draw.rect(screen, (32, 30, 66), (k * 66, 660 - h, 58, h))
        for wy in range(660 - h + 12, 650, 26):
            if (k + wy) % 3:
                pygame.draw.rect(screen, (255, 214, 120), (k * 66 + 12, wy, 8, 10))
    pygame.draw.rect(screen, (24, 22, 48), (0, 652, WIDTH, 48))

def draw_boss_mosquito(x, y, t, flash):
    wobble = random.randint(-3, 3) if flash > 0 else 0
    draw_mosquito(x + wobble, y + math.sin(t * 5) * 6, 4.2, t)
    cx = x + wobble + 59
    y0 = y - 28 + math.sin(t * 5) * 6
    crown = [(cx - 22, y0), (cx - 22, y0 - 26), (cx - 11, y0 - 12), (cx, y0 - 30), (cx + 11, y0 - 12), (cx + 22, y0 - 26), (cx + 22, y0)]
    pygame.draw.polygon(screen, YELLOW, crown)
    pygame.draw.polygon(screen, OUT, crown, 2)

def draw_virus_blob(x, y):
    for k in range(8):
        angle = k * math.pi / 4
        pygame.draw.line(screen, (120, 40, 150), (x, y), (x + math.cos(angle) * 17, y + math.sin(angle) * 17), 3)
    pygame.draw.circle(screen, OUT, (int(x), int(y)), 13)
    pygame.draw.circle(screen, (170, 70, 190), (int(x), int(y)), 11)
    pygame.draw.circle(screen, (230, 150, 240), (int(x - 3), int(y - 3)), 3)

def draw_boss():
    seconds = pygame.time.get_ticks() / 1000.0
    draw_boss_backdrop(seconds)
    draw_boss_mosquito(boss_x, boss_y, boss_t, boss_flash)
    for m in minis:
        draw_mosquito(m["x"], m["y"], 0.9, m["t"])
    for b in blobs:
        draw_virus_blob(b["x"], b["y"])
    for sh in shots:
        draw_food(sh["kind"], sh["x"], sh["y"], 0.6, False)
    soft_shadow((int(boss_px) - 26, 656, 52, 14), 0, 70, True)
    if boss_invul <= 0 or int(seconds * 12) % 2 == 0:
        draw_player(boss_px, 590, 1.0, 1, 0)
    draw_particles()
    # top panel: platelets, ammo, boss health
    panel((14, 10, 972, 80), WHITE, SKY)
    draw_text("PLATELETS", 34, 16, F_SMALL, GREY)
    bar_colour = GREEN if platelets >= 65 else (ORANGE if platelets >= 35 else RED)
    pygame.draw.rect(screen, (225, 230, 235), (34, 46, 230, 24), border_radius=10)
    pygame.draw.rect(screen, bar_colour, (34, 46, max(0, int(2.3 * platelets)), 24), border_radius=10)
    draw_text(str(platelets), 276, 44, F_BODY_B, bar_colour)
    draw_food("BANANA", 350, 56, 0.6, False)
    draw_text("AMMO", 380, 16, F_SMALL, GREY)
    draw_text(str(ammo), 380, 36, F_H1, NAVY)
    draw_text("MOSQUITO QUEEN", 530, 16, F_SMALL, GREY)
    pygame.draw.rect(screen, (225, 230, 235), (530, 46, 420, 24), border_radius=10)
    pygame.draw.rect(screen, RED, (530, 46, max(0, int(420 * max(0, boss_hp) / boss_max)), 24), border_radius=10)
    draw_text("Left / Right to move   |   Space to shoot", WIDTH // 2, 684, F_SMALL, WHITE, True)
    if boss_enter < 1.0:
        draw_text("The Mosquito Queen arrives...", WIDTH // 2, 330, F_H1, WHITE, True)
    if shake_t > 0:
        shake_screen(6)
    if boss_result is not None:
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 140))
        screen.blit(shade, (0, 0))
        panel((150, 160, 700, 340), WHITE, GREEN if boss_result == "won" else RED, 24, 4)
        if boss_result == "won":
            draw_text("MOSQUITO QUEEN DEFEATED!", WIDTH // 2, 214, F_H1, GREEN, True)
            msg = "Nice shooting. Your platelets are at %d / 100." % platelets
            paragraph(msg, 190, 270, 620, F_BODY, INK, 6)
            button(BOSS_BTN1, "FIGHT AGAIN", BLUE)
            button(BOSS_BTN2, "NEXT", GREEN)
        else:
            if boss_reason == "platelets":
                draw_text("PLATELETS TOO LOW", WIDTH // 2, 214, F_H1, RED, True)
                msg = "The virus blobs got through this time. Dodge them and try again."
            else:
                draw_text("OUT OF AMMO", WIDTH // 2, 214, F_H1, RED, True)
                msg = "Eat more in the run to fight for longer."
            paragraph(msg, 190, 270, 620, F_BODY, INK, 6)
            button(BOSS_BTN1, "COLLECT MORE FOOD", BLUE)
            button(BOSS_BTN2, "CONTINUE", GREY)

def boss_event(event):
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and boss_result is not None:
        if boss_result == "won":
            if BOSS_BTN1.collidepoint(event.pos):
                start_boss_wave(boss_wave, True)
            elif BOSS_BTN2.collidepoint(event.pos):
                go_to("boss_mid")
        elif boss_result == "lost":
            if BOSS_BTN1.collidepoint(event.pos):
                start_run()
            elif BOSS_BTN2.collidepoint(event.pos):
                go_to("boss_mid")

def draw_boss_intro():
    seconds = pygame.time.get_ticks() / 1000.0
    top_bar("STAGE 2  |  BOSS: THE MOSQUITO QUEEN")
    panel((40, 104, 920, 470))
    draw_player(170, 320, 2.4, 1, seconds * 4)
    draw_mosquito(800, 270 + math.sin(seconds * 3) * 10, 3.6, seconds)
    draw_text("The Mosquito Queen is here!", 310, 140, F_H2, NAVY)
    y = paragraph("Your nutrition is your ammo. You have %d shots." % ammo, 310, 196, 340, F_BODY_B, GREEN, 6)
    y = paragraph("Move left and right. Press Space to shoot food at the boss.", 310, y + 14, 340, F_BODY, INK, 6)
    y = paragraph("Dodge the virus blobs. Every hit lowers your platelets.", 310, y + 14, 340, F_BODY, INK, 6)
    button(BOSS_GO_RECT, "FIGHT", RED, WHITE, F_H2)

def draw_boss_mid():
    top_bar("AFTER THE FIGHT  |  PLATELETS")
    panel((40, 104, 920, 470))
    y = paragraph("Platelets help your blood clot. Dengue lowers them.", 70, 130, 860, F_H2, INK, 6)
    y = paragraph("They need 7 to 10 days to recover. If dengue strikes again before that, you have fewer platelets left to fight with.", 70, y + 14, 860, F_H2, INK, 6)
    draw_text("Your platelets", 70, 316, F_BODY_B, NAVY)
    pygame.draw.rect(screen, (225, 230, 235), (70, 354, 860, 44), border_radius=14)
    pygame.draw.rect(screen, ORANGE if platelets >= 35 else RED, (70, 354, max(8, int(8.6 * platelets)), 44), border_radius=14)
    draw_text("Now: %d / 100" % platelets, 70, 408, F_BODY, INK)
    draw_text("That is why a second infection can be more dangerous.", WIDTH // 2, 490, F_BODY_B, RED, True)
    button(BOSS_GO_RECT, "CONTINUE", GREEN, WHITE, F_H2)

def mid_event(event):
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and BOSS_GO_RECT.collidepoint(event.pos):
        go_to("run_end")

def draw_run_end():
    top_bar("STAGE 2  |  COMPLETE")
    panel((30, 96, 940, 218))
    label, label_colour = nutrition_label()
    draw_text("Nutrition: %d / 100 (%s)     Platelets: %d / 100" % (nutrition, label, platelets), 55, 108, F_H2, label_colour)
    draw_text("Foods eaten: %d     Red fruit: %d     Mosquito bites: %d" % (foods_eaten, red_hits, mosquito_hits), 55, 146, F_BODY, INK)
    draw_text("Your flashcard deck: %d / %d" % (len(cards_got), DECK_SIZE), 55, 182, F_BODY_B, PURPLE)
    groups = set()
    for k in cards_got:
        if k in FOODS and FOODS[k][0] == "good":
            groups.add(FOODS[k][3])
    draw_text("Food groups covered: %d / %d" % (len(groups), len(FOOD_GROUPS)), 520, 182, F_BODY_B, GREEN)
    deck = list(FOODS.keys()) + ["MOSQUITO"]
    step_x = 900.0 / len(deck)
    for i in range(len(deck)):
        cx = int(55 + i * step_x)
        got = deck[i] in cards_got
        panel((cx - 21, 218, 42, 84), PALE_GREEN if got else (232, 236, 240), GREEN if got else GREY, 10)
        if got:
            if deck[i] == "MOSQUITO":
                draw_mosquito(cx + 4, 262, 0.5, 0)
            else:
                draw_food(deck[i], cx, 258, 0.55, False)
        else:
            draw_text("?", cx, 260, F_H1, GREY, True)
    panel((30, 326, 940, 290), WHITE, GREEN)
    draw_text("WHAT TO DO", 55, 338, F_H2, GREEN)
    bullets([
        "Drink plenty of fluids and eat light foods.",
        "Fever getting worse on day 3? See a doctor and get tested.",
        "Bleeding or severe stomach pain: go to hospital now.",
        "No cure exists, so stop the mosquitoes. Next, prevent them!",
    ], 55, 384, 880, F_BODY, INK, 14)
    button(RUN_END_RECT, "CONTINUE TO STAGE 3", GREEN)

# ============================================================
# STAGE 3: CLEAN-UP MISSION (pick a tool, then fix a breeding place)
# ============================================================
def draw_zone3():
    top_bar("%s (%d/2)" % (ZONE_SHORT[cur_zone].upper(), cur_zone + 1))
    SCENE_BG[cur_zone]()
    draw_scene_objects(cur_zone, lambda i: i not in s3_clean)
    remaining = len([i for i in zone_real(cur_zone) if i not in s3_clean])
    ambient_mosquitoes(remaining * 2)
    for i in s3_clean:
        if SPOTS[i]["zone"] == cur_zone:
            draw_spot_ring(i, GREEN)
    draw_header_meter("s3")
    pygame.draw.rect(screen, NAVY, (0, 640, WIDTH, 60))
    for i in range(3):
        button(TOOL_RECTS[i], TOOLS[i], ORANGE if s3_tool == i else BLUE)
    done, total = zone_progress("s3", cur_zone)
    if done == total:
        button(NEXT3_RECT, "NEXT", GREEN)
    mouse = pygame.mouse.get_pos()
    for i in range(3):
        if TOOL_RECTS[i].collidepoint(mouse):
            tooltip(TOOL_HELP[i], TOOL_RECTS[i])
    over = hovered_spot()
    if over is not None:
        rect = pygame.Rect(SPOTS[over]["rect"])
        pygame.draw.rect(screen, WHITE, rect.inflate(8, 8), 3, border_radius=12)
        tooltip(SPOTS[over]["name"], rect)
    show_toast()

def s3_event(event):
    global s3_tool, s3_mistakes, cur_zone
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        pos = event.pos
        done, total = zone_progress("s3", cur_zone)
        if done == total and NEXT3_RECT.collidepoint(pos):
            if cur_zone == 0:
                cur_zone = 1
                go_to("s3_brief")
            else:
                go_to("pledge")
            return
        for i in range(3):
            if TOOL_RECTS[i].collidepoint(pos):
                s3_tool = i
                set_toast("%s: %s Now click a breeding place." % (TOOLS[i], TOOL_HELP[i]), BLUE, 4.0)
                return
        for i in zone_spots(cur_zone):
            if pygame.Rect(SPOTS[i]["rect"]).collidepoint(pos):
                spot = SPOTS[i]
                if not spot["breeding"]:
                    set_toast("%s is already safe. %s" % (spot["name"], spot["why"]), ORANGE, 3.5)
                elif i in s3_clean:
                    set_toast("Already fixed.", GREEN, 1.5)
                elif s3_tool is None:
                    set_toast("Choose a tool at the bottom first!", RED, 2.0)
                elif s3_tool == spot["tool"]:
                    s3_clean.add(i)
                    play("good")
                    set_toast("Fixed! " + spot["fix"], GREEN, 3.5)
                    if zone_progress("s3", cur_zone)[0] == zone_progress("s3", cur_zone)[1]:
                        set_toast("All fixed here! Press NEXT.", GREEN, 5.0)
                else:
                    s3_mistakes += 1
                    play("bad")
                    set_toast("That tool does not suit the %s. Check what each tool is for and try again." % spot["name"].lower(), RED, 3.5)
                return

# ============================================================
# STAGE 3B: MAKE IT A HABIT (pledge card)
# Home water habits are the hardest to change,
# so the player picks 3 habits and a weekly clean-up day.
# ============================================================
def make_pledge_card():
    w, h = 420, 340
    card = pygame.Surface((w, h), pygame.SRCALPHA)
    panel((0, 0, w, h), WHITE, GREEN, 20, 5, card)
    pygame.draw.rect(card, GREEN, (0, 0, w, 54), border_top_left_radius=20, border_top_right_radius=20)
    draw_text("MY DENGUE-FREE PLEDGE", w // 2, 27, F_BODY_B, WHITE, True, card)
    on_surface(card, draw_player, 70, 196, 1.3, 1, 0)
    y = 72
    chosen = sorted(pledge_habits)
    for k in range(3):
        if k < len(chosen):
            y = paragraph(HABITS[chosen[k]], 146, y, 250, F_SMALL, INK, 2, card) + 8
        else:
            y = paragraph("(pick a habit)", 146, y, 250, F_SMALL, GREY, 2, card) + 8
    day = FULL_DAYS[pledge_day] if pledge_day is not None else "(pick a day)"
    draw_text("Clean-up day: " + day, 146, 262, F_BODY_B, GREEN, False, card)
    draw_text("Break the breeding cycle!", w // 2, 314, F_SMALL, GREY, True, card)
    return card

def draw_pledge():
    top_bar("STAGE 3  |  MAKE IT A HABIT")
    draw_text("Pick 3 habits", 40, 98, F_H2, NAVY)
    for i in range(len(HABITS)):
        on = i in pledge_habits
        button(HABIT_RECTS[i], HABITS[i], GREEN if on else BLUE)
    draw_text("Weekly clean-up day", 40, 484, F_H2, NAVY)
    for i in range(7):
        button(DAY_CHIPS[i], WEEKDAYS[i], GREEN if pledge_day == i else BLUE)
    screen.blit(make_pledge_card(), (560, 120))
    ready = len(pledge_habits) == 3 and pledge_day is not None
    button(PLEDGE_GO_RECT, "SAVE MY PLEDGE" if ready else "Pick 3 habits and a day", GREEN if ready else GREY)

def pledge_event(event):
    global pledge_day, pledge_surface, pledge_saved
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        for i in range(len(HABITS)):
            if HABIT_RECTS[i].collidepoint(event.pos):
                if i in pledge_habits:
                    pledge_habits.discard(i)
                elif len(pledge_habits) < 3:
                    pledge_habits.add(i)
                return
        for i in range(7):
            if DAY_CHIPS[i].collidepoint(event.pos):
                pledge_day = i
                return
        if PLEDGE_GO_RECT.collidepoint(event.pos) and len(pledge_habits) == 3 and pledge_day is not None:
            pledge_surface = make_pledge_card()
            try:
                pygame.image.save(pledge_surface, os.path.join(BASE_FOLDER, "my_dengue_pledge.png"))
                pledge_saved = True
            except Exception:
                pledge_saved = False
            go_to("dress")


# ============================================================
# STAGE 4A: DRESS-UP GAME
# ============================================================
def draw_dress():
    top_bar("STAGE 4  |  PROTECT YOURSELF")
    seconds = pygame.time.get_ticks() / 1000.0
    pygame.draw.rect(screen, (250, 240, 225), (0, 80, 570, 620))
    pygame.draw.rect(screen, (205, 170, 130), (0, 560, 570, 140))
    box(SKY, (40, 130, 150, 170), 6, 4)
    if 2 in dress_on:
        for gx in range(46, 190, 12):
            pygame.draw.line(screen, GREY, (gx, 134), (gx, 296), 1)
        for gy in range(138, 300, 12):
            pygame.draw.line(screen, GREY, (44, gy), (186, gy), 1)
        draw_text("NET", 115, 215, F_TINY, GREEN, True)
    box((220, 140, 150), (30, 500, 230, 56), 8)
    box(WHITE, (40, 486, 70, 26), 10)
    pygame.draw.rect(screen, BROWN, (30, 556, 12, 24))
    pygame.draw.rect(screen, BROWN, (248, 556, 12, 24))
    if 3 in dress_on:
        for ex in (30, 80, 130, 180, 230, 260):
            pygame.draw.line(screen, GREY, (145, 400), (ex, 560), 1)
        pygame.draw.line(screen, GREY, (30, 560), (260, 560), 1)
        draw_text("BED NET", 145, 440, F_TINY, GREEN, True)
    sleeves = "long" if 0 in dress_on else "short"
    legs = "socks" if 1 in dress_on else "shorts"
    pygame.draw.ellipse(screen, (180, 140, 100), (350, 545, 110, 18))
    draw_player(400, 400, 2.0, 1, 0, sleeves, legs)
    draw_mosquito(420 + math.sin(seconds * 2) * 110, 528 + math.sin(seconds * 6) * 8, 1.3, seconds)
    paragraph("Mosquitoes fly low and bite legs and feet.", 30, 600, 520, F_SMALL, NAVY)
    draw_text("What would help?", 590, 90, F_BODY_B, NAVY)
    for i in range(len(DRESS_ITEMS)):
        label = DRESS_ITEMS[i][0]
        if i in dress_on:
            fill = GREEN
            label = label + "  (ON)"
        elif i in dress_wrong:
            fill = RED
        else:
            fill = BLUE
        button(DRESS_RECTS[i], label, fill)
    if dress_msg != "":
        panel((590, 470, 380, 134), PALE_GREEN if dress_msg_colour == GREEN else PALE_RED, dress_msg_colour, 14, 3)
        paragraph(dress_msg, 606, 482, 350, F_BUL, INK, 2)
    if len(dress_on) == 4:
        button(DRESS_NEXT_RECT, "NEXT: FACT FILES", GREEN)

def dress_event(event):
    global dress_msg, dress_msg_colour, dress_mistakes
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if len(dress_on) == 4 and DRESS_NEXT_RECT.collidepoint(event.pos):
            go_to("myth")
            return
        for i in range(len(DRESS_ITEMS)):
            if DRESS_RECTS[i].collidepoint(event.pos) and i not in dress_on:
                if DRESS_ITEMS[i][1]:
                    dress_on.add(i)
                    play("good")
                    dress_msg = DRESS_ITEMS[i][2]
                    dress_msg_colour = GREEN
                    if len(dress_on) == 4:
                        dress_msg = "All protected! Full sleeves, long socks and nets work best together, especially in the daytime."
                else:
                    dress_wrong.add(i)
                    play("bad")
                    dress_mistakes += 1
                    dress_msg = DRESS_ITEMS[i][2]
                    dress_msg_colour = RED
                return

# ============================================================
# STAGE 4C: MYTH BUSTER
# ============================================================
myth_choice = None

def draw_myth():
    seconds = pygame.time.get_ticks() / 1000.0
    top_bar("STAGE 4  |  TRUE OR FALSE")
    counter = "%d / %d" % (myth_index + 1, len(MYTHS))
    draw_text(counter, 970 - F_H2.size(counter)[0], 24, F_H2, WHITE)
    draw_player(66, 300, 1.4, 1, 0)
    draw_mosquito(930, 230 + math.sin(seconds * 3) * 8, 1.5, seconds)
    panel((130, 110, 740, 240))
    statement, is_fact, why = MYTHS[myth_index]
    paragraph(statement, 160, 140, 680, F_H1, NAVY, 8)
    draw_text("Myth or fact?", 160, 300, F_BODY, GREY)
    myth_fill, fact_fill = RED, GREEN
    if myth_answered:
        myth_fill = GREEN if is_fact is False else ((200, 205, 212) if myth_choice is not False else RED)
        fact_fill = GREEN if is_fact is True else ((200, 205, 212) if myth_choice is not True else RED)
    button(MYTH_RECT, "MYTH", myth_fill, WHITE, F_H2)
    button(FACT_RECT, "FACT", fact_fill, WHITE, F_H2)
    if myth_answered:
        panel((130, 476, 740, 100), PALE_GREEN if myth_ok else PALE_RED, GREEN if myth_ok else RED, 14, 3)
        paragraph(("Correct! " if myth_ok else "Not quite. ") + why, 154, 494, 690, F_BODY, INK, 4)
        button(MYTH_NEXT_RECT, "NEXT" if myth_index < len(MYTHS) - 1 else "QUIZ", GREEN)

def myth_event(event):
    global myth_index, myth_score, myth_answered, myth_ok, myth_choice
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if myth_answered:
            if MYTH_NEXT_RECT.collidepoint(event.pos):
                myth_answered = False
                if myth_index >= len(MYTHS) - 1:
                    go_to("quiz")
                else:
                    myth_index += 1
            return
        for rect, says_fact in ((MYTH_RECT, False), (FACT_RECT, True)):
            if rect.collidepoint(event.pos):
                myth_choice = says_fact
                myth_answered = True
                myth_ok = (says_fact == MYTHS[myth_index][1])
                if myth_ok:
                    myth_score += 1
                    play("good")
                else:
                    play("bad")

# ============================================================
# STAGE 4D: QUIZ (7 questions, an explanation after every answer)
# ============================================================
def draw_quiz():
    top_bar("STAGE 4  |  DENGUE QUIZ")
    counter = "Question %d / %d    Score %d" % (quiz_index + 1, len(QUIZ), quiz_score)
    draw_text(counter, 970 - F_BODY.size(counter)[0], 26, F_BODY, WHITE)
    question, options, correct = QUIZ[quiz_index]
    pygame.draw.rect(screen, (225, 230, 235), (70, 96, 860, 12), border_radius=6)
    pygame.draw.rect(screen, GREEN, (70, 96, int(860 * quiz_index / len(QUIZ)), 12), border_radius=6)
    panel((50, 118, 900, 104), WHITE, SKY)
    paragraph(question, 74, 134, 850, F_H2, NAVY, 4)
    for i in range(3):
        if quiz_solved and i == correct:
            fill = GREEN
        elif i in quiz_tried:
            fill = RED
        elif quiz_solved:
            fill = (190, 200, 210)
        else:
            fill = BLUE
        button(QUIZ_RECTS[i], "%s.  %s" % ("ABC"[i], options[i][0]), fill)
    if quiz_msg != "":
        good = (quiz_msg_colour == GREEN)
        panel((70, 462, 860, 134), PALE_GREEN if good else PALE_RED, quiz_msg_colour, 14, 3)
        draw_text("CORRECT!" if good else "NOT QUITE", 90, 470, F_BODY_B, quiz_msg_colour)
        shown = quiz_msg
        for prefix in ("Not quite. ", "Yes! "):
            if shown.startswith(prefix):
                shown = shown[len(prefix):]
        paragraph(shown, 90, 504, 820, F_BUL, INK, 2)
        if not good:
            pygame.draw.rect(screen, RED, (760, 468, 150, 34), border_radius=10)
            draw_text("TRY AGAIN!", 835, 485, F_BODY_B, WHITE, True)
    if quiz_solved:
        button(QUIZ_NEXT_RECT, "NEXT" if quiz_index < len(QUIZ) - 1 else "SEE RESULTS", GREEN)

def quiz_event(event):
    global quiz_index, quiz_score, quiz_tried, quiz_solved, quiz_first_try, quiz_msg, quiz_msg_colour
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        question, options, correct = QUIZ[quiz_index]
        if quiz_solved:
            if QUIZ_NEXT_RECT.collidepoint(event.pos):
                quiz_index += 1
                quiz_tried = set()
                quiz_solved = False
                quiz_first_try = True
                quiz_msg = ""
                if quiz_index >= len(QUIZ):
                    quiz_index = len(QUIZ) - 1
                    go_to("results")
            return
        for i in range(3):
            if QUIZ_RECTS[i].collidepoint(event.pos) and i not in quiz_tried:
                quiz_msg = options[i][1]
                if i == correct:
                    play("good")
                    quiz_solved = True
                    quiz_msg_colour = GREEN
                    if quiz_first_try:
                        quiz_score += 1
                else:
                    play("bad")
                    quiz_tried.add(i)
                    quiz_first_try = False
                    quiz_msg_colour = RED
                return

# ============================================================
# RESULTS
# ============================================================
def draw_results():
    top_bar("RESULTS")
    panel((30, 96, 490, 520))
    if quiz_score >= 6:
        stars, comment = 3, "Expert!"
    elif quiz_score >= 4:
        stars, comment = 2, "Great work!"
    else:
        stars, comment = 1, "Good start!"
    for i in range(3):
        draw_star(90 + i * 66, 148, 28, YELLOW if i < stars else (220, 226, 232))
    draw_text(comment, 300, 134, F_H2, GREEN)
    rows = ["Places found: %d / %d" % (real_found_count(), len(REAL_SPOTS)),
            "Run: nutrition %d, cards %d / %d" % (nutrition, len(cards_got), DECK_SIZE),
            "Clean-up: %d / %d fixed" % (len(s3_clean), len(REAL_SPOTS)),
            "Protect yourself: 4 / 4 chosen",
            "True or false: %d / %d" % (myth_score, len(MYTHS))]
    for i in range(len(rows)):
        draw_text(rows[i], 56, 200 + i * 40, F_BODY, NAVY)
    draw_text("Quiz: %d / %d" % (quiz_score, len(QUIZ)), 56, 400, F_H2, PURPLE)
    bullets(["Empty, scrub and cover stored water.", "Dress for the daytime.", "Keep your weekly clean-up day."], 56, 470, 440, F_BUL, INK, 12)
    if pledge_surface is not None:
        screen.blit(pledge_surface, (540, 110))
        draw_text("Your pledge", 750, 472, F_SMALL, GREY, True)
    button(AGAIN_RECT, "PLAY AGAIN", GREEN)

# ============================================================
# EVENTS AND DRAWING FOR EVERY STATE
# ============================================================
def handle_event(event):
    global cur_zone
    if state == "menu":
        if event.type == pygame.MOUSEBUTTONDOWN:
            if PLAY_RECT.collidepoint(event.pos):
                reset_game()
                go_to("s1_intro")
            elif CREDITS_RECT.collidepoint(event.pos):
                go_to("credits")
    elif state == "credits":
        if event.type == pygame.MOUSEBUTTONDOWN and MENU_BACK_RECT.collidepoint(event.pos):
            go_to("menu")
    elif state == "s1_intro":
        if event.type == pygame.MOUSEBUTTONDOWN and GO_RECT.collidepoint(event.pos):
            cur_zone = 0
            go_to("s1_brief")
    elif state == "s1_brief":
        if event.type == pygame.MOUSEBUTTONDOWN and GO_RECT.move(0, 20).collidepoint(event.pos):
            go_to("zone1")
    elif state == "s3_brief":
        if event.type == pygame.MOUSEBUTTONDOWN and GO_RECT.move(0, 20).collidepoint(event.pos):
            go_to("zone3")
    elif state == "zone1":
        s1_event(event)
    elif state == "insight":
        if event.type == pygame.MOUSEBUTTONDOWN and GO_RECT.move(0, 36).collidepoint(event.pos):
            go_to("nut_intro")
    elif state == "nut_intro":
        if event.type == pygame.MOUSEBUTTONDOWN and NUT_GO_RECT.collidepoint(event.pos):
            start_run()
    elif state == "run":
        run_event(event)
    elif state == "boss_intro":
        if event.type == pygame.MOUSEBUTTONDOWN and BOSS_GO_RECT.collidepoint(event.pos):
            start_boss_wave(1)
    elif state == "boss":
        boss_event(event)
    elif state == "boss_mid":
        mid_event(event)
    elif state == "run_end":
        if event.type == pygame.MOUSEBUTTONDOWN and RUN_END_RECT.collidepoint(event.pos):
            cur_zone = 0
            go_to("s3_brief")
    elif state == "zone3":
        s3_event(event)
    elif state == "pledge":
        pledge_event(event)
    elif state == "dress":
        dress_event(event)
    elif state == "myth":
        myth_event(event)
    elif state == "quiz":
        quiz_event(event)
    elif state == "results":
        if event.type == pygame.MOUSEBUTTONDOWN and AGAIN_RECT.collidepoint(event.pos):
            reset_game()
            go_to("menu")

def draw_current():
    if state == "menu":
        draw_menu()
    elif state == "credits":
        draw_credits()
    elif state == "s1_intro":
        draw_s1_intro()
    elif state == "s1_brief":
        draw_brief("s1")
    elif state == "s3_brief":
        draw_brief("s3")
    elif state == "zone1":
        draw_zone1()
    elif state == "insight":
        draw_insight()
    elif state == "nut_intro":
        draw_nut_intro()
    elif state == "run":
        update_run()
        draw_run()
    elif state == "boss_intro":
        draw_boss_intro()
    elif state == "boss":
        update_boss()
        draw_boss()
    elif state == "boss_mid":
        draw_boss_mid()
    elif state == "run_end":
        draw_run_end()
    elif state == "zone3":
        draw_zone3()
    elif state == "pledge":
        draw_pledge()
    elif state == "dress":
        draw_dress()
    elif state == "myth":
        draw_myth()
    elif state == "quiz":
        draw_quiz()
    elif state == "results":
        draw_results()

def draw_fade():
    # every screen change fades in from black for a moment
    global fade_t
    if fade_t > 0:
        fade_t = max(0.0, fade_t - dt)
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, int(255 * fade_t / 0.3)))
        screen.blit(shade, (0, 0))

# -------------------------- MAIN LOOP ---------------------------
def main():
    global dt
    load_sounds()
    running = True
    while running:
        dt = min(0.05, clock.tick(FPS) / 1000.0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and state == "menu":
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and state == "credits":
                go_to("menu")
            else:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    play("click")
                handle_event(event)
        draw_current()
        draw_fade()
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
