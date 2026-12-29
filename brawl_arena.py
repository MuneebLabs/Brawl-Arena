import array
from collections import deque
import json
import math
import os
import random
import socket
import threading
import pygame

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================
WIDTH, HEIGHT = 1140, 760
FPS = 60
LEADERBOARD_FILE = "brawl_leaderboard.json"
NET_PORT = 5555

# Palette
C_LOBBY_BG1 = (22, 62, 158)
C_LOBBY_BG2 = (32, 82, 196)
C_PANEL = (16, 30, 68)
C_GOLD = (255, 198, 26)
C_BLUE_TEAM = (46, 152, 255)
C_RED_TEAM = (242, 68, 68)
C_SAND = (226, 194, 146)
C_SAND_GRID = (214, 181, 133)
C_WALL_SOLID = (68, 76, 94)
C_WALL_CRATE = (178, 114, 54)
C_BOX_POWER = (218, 156, 56)
C_CUBE_GREEN = (72, 238, 112)
C_POISON = (42, 196, 68)
C_BUSH = (54, 150, 66)
C_GEM = (188, 66, 255)
C_BOUNTY_STAR = (64, 215, 255)
C_ONLINE_TEAL = (24, 168, 156)
C_WHITE = (255, 255, 255)
C_BLACK = (18, 20, 26)

BRAWLER_ROSTER = ["SHELLY", "COLT", "BARLEY", "EL PRIMO"]

SOLO_P_MODES = [
    {"id": "GEM_GRAB", "tag": "3v3 EVENT", "name": "GEM GRAB", "color": (118, 42, 185), "border": (205, 130, 255)},
    {"id": "SHOWDOWN", "tag": "10-BRAWLER ROYALE", "name": "SOLO SHOWDOWN", "color": (34, 138, 74), "border": (110, 245, 150)},
    {"id": "BOUNTY", "tag": "3v3 • 10 KILLS TO WIN", "name": "BOUNTY", "color": (24, 118, 188), "border": (105, 220, 255)},
]

TWO_P_MODES = [
    {"id": "BOUNTY", "tag": "10 KILLS TO WIN • RESPAWNS ON", "name": "BOUNTY — STAR TEMPLE", "desc": "Grab the center Blue Star (+1) and reach 10 Kills first!", "color": (24, 118, 188), "border": (105, 220, 255)},
    {"id": "GEM_GRAB", "tag": "10 GEMS + 15s COUNTDOWN", "name": "GEM GRAB — CRYSTAL MINE", "desc": "Collect 10 Gems from the center mine and survive the countdown!", "color": (118, 42, 185), "border": (205, 130, 255)},
    {"id": "SHOWDOWN", "tag": "POWER CUBES + POISON FOG", "name": "SHOWDOWN — POISON CANYON", "desc": "Break Power Boxes, dodge shrinking toxic fog, last one standing wins!", "color": (34, 138, 74), "border": (110, 245, 150)},
    {"id": "DUEL_1V1", "tag": "SUDDEN DEATH 1v1", "name": "1v1 DUEL — GRAND STADIUM", "desc": "Pure 1v1 tactical arena showdown—eliminate your rival to win!", "color": (196, 68, 42), "border": (255, 185, 95)},
]

ONLINE_MODES = [
    {"id": "DUEL_1V1", "format": "1V1", "tag": "1v1 ONLINE • GRAND STADIUM", "name": "1v1 DUEL", "desc": "Pure 1v1 battle across two laptops—first elimination wins!", "color": (196, 68, 42), "border": (255, 185, 95)},
    {"id": "BOUNTY", "format": "1V1", "tag": "1v1 ONLINE • 10 KILLS TO WIN", "name": "1v1 BOUNTY", "desc": "Grab the center Blue Star (+1) and score 10 Kills first!", "color": (24, 118, 188), "border": (105, 220, 255)},
    {"id": "GEM_GRAB", "format": "1V1", "tag": "1v1 ONLINE • 10 GEMS + 15s", "name": "1v1 GEM GRAB", "desc": "Hold 10 Gems from the center mine for 15 seconds to win!", "color": (118, 42, 185), "border": (205, 130, 255)},
    {"id": "SHOWDOWN", "format": "1V1", "tag": "1v1 ONLINE • CUBES & POISON FOG", "name": "1v1 SHOWDOWN", "desc": "Break Power Boxes, outrun toxic fog, survive to win!", "color": (34, 138, 74), "border": (110, 245, 150)},
    {"id": "GEM_GRAB", "format": "3V3_VS", "tag": "3v3 VERSUS • HOST (BLUE) vs FRIEND (RED)", "name": "3v3 GEM GRAB (VERSUS)", "desc": "You + 2 Blue AI Bots vs Your Friend + 2 Red AI Bots!", "color": (118, 42, 185), "border": (205, 130, 255)},
    {"id": "BOUNTY", "format": "3V3_VS", "tag": "3v3 VERSUS • 10 TEAM KILLS TO WIN", "name": "3v3 BOUNTY (VERSUS)", "desc": "You + 2 Blue AI Bots vs Your Friend + 2 Red AI Bots!", "color": (24, 118, 188), "border": (105, 220, 255)},
    {"id": "GEM_GRAB", "format": "3V3_COOP", "tag": "3v3 CO-OP • YOU & FRIEND ON BLUE TEAM", "name": "3v3 GEM GRAB (CO-OP)", "desc": "Team up on Blue with 1 AI ally against 3 Red AI Bots!", "color": (24, 154, 142), "border": (120, 250, 230)},
    {"id": "BOUNTY", "format": "3V3_COOP", "tag": "3v3 CO-OP • YOU & FRIEND ON BLUE TEAM", "name": "3v3 BOUNTY (CO-OP)", "desc": "Team up on Blue to reach 10 Kills against 3 Red AI Bots!", "color": (24, 154, 142), "border": (120, 250, 230)},
]

BRAWLER_STATS = {
    "SHELLY": {
        "role": "DAMAGE DEALER", "color": (165, 75, 235), "accent": (255, 210, 60),
        "hp": 1450, "speed": 3.7, "ammo_regen": 0.015, "range": 245, "aim_type": "CONE", "spread": 0.22,
        "desc": "Blasts a wide spread of buckshot. Heavy damage up close!",
        "super_desc": "SUPER SHELL: 7-pellet shockwave that destroys cover.", "stats_bars": (4, 4, 2),
    },
    "COLT": {
        "role": "SHARPSHOOTER", "color": (235, 65, 65), "accent": (65, 165, 255),
        "hp": 1100, "speed": 4.0, "ammo_regen": 0.014, "range": 395, "aim_type": "LINE", "spread": 0.04,
        "desc": "Fires 6 rapid long-range bullets from dual revolvers.",
        "super_desc": "BULLET STORM: 10 high-velocity shots that shred crates.", "stats_bars": (2, 5, 2),
    },
    "BARLEY": {
        "role": "ARTILLERY", "color": (45, 145, 220), "accent": (90, 235, 110),
        "hp": 980, "speed": 3.6, "ammo_regen": 0.013, "range": 350, "aim_type": "LOB", "spread": 0.15,
        "desc": "Lobs acid bottles over walls, leaving burning puddles.",
        "super_desc": "LAST CALL: Hurls a 5-bottle barrage over a wide zone.", "stats_bars": (2, 4, 5),
    },
    "EL PRIMO": {
        "role": "TANK / BRAWLER", "color": (52, 128, 235), "accent": (255, 85, 75),
        "hp": 2100, "speed": 4.1, "ammo_regen": 0.020, "range": 135, "aim_type": "CONE", "spread": 0.35,
        "desc": "Unleashes a rapid 4-punch flurry with fast reload.",
        "super_desc": "FLYING ELBOW: Leaps through the air and slams enemies!", "stats_bars": (5, 3, 3),
    },
}


# ==========================================
# LAN / IP SOCKET NETWORKING ENGINE
# ==========================================
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class NetSession:
    def __init__(self):
        self.srv = None
        self.conn = None
        self.role = None
        self.connected = False
        self.connecting = False
        self.status_msg = "Idle"
        self.msg_queue = deque(maxlen=96)
        self._lock = threading.Lock()
        self._send_lock = threading.Lock()

    def close(self):
        self.connected = False
        self.connecting = False
        self.role = None
        for s in (self.conn, self.srv):
            if s:
                try:
                    s.close()
                except OSError:
                    pass
        self.conn = None
        self.srv = None
        with self._lock:
            self.msg_queue.clear()

    def start_host(self, port=NET_PORT):
        self.close()
        self.role = "HOST"
        self.status_msg = f"Waiting for friend on port {port}..."
        try:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("0.0.0.0", port))
            srv.listen(1)
            self.srv = srv
        except OSError as exc:
            self.status_msg = f"Port error: {exc}"
            return

        def accept_worker():
            try:
                conn, addr = srv.accept()
                conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                self.conn = conn
                self.connected = True
                self.status_msg = f"Friend connected from {addr[0]}!"
                self._recv_loop()
            except OSError:
                pass

        threading.Thread(target=accept_worker, daemon=True).start()

    def connect_client(self, host_ip, port=NET_PORT):
        self.close()
        self.role = "CLIENT"
        self.connecting = True
        self.status_msg = f"Connecting to {host_ip}:{port}..."

        def connect_worker():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5.0)
                sock.connect((host_ip.strip(), port))
                sock.settimeout(None)
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                self.conn = sock
                self.connected = True
                self.connecting = False
                self.status_msg = f"Connected to Host ({host_ip})!"
                self._recv_loop()
            except OSError:
                self.connecting = False
                self.connected = False
                self.status_msg = "Connection failed! Check IP & Windows Firewall."

        threading.Thread(target=connect_worker, daemon=True).start()

    def send(self, payload_dict):
        if not self.connected or not self.conn:
            return
        try:
            raw = (json.dumps(payload_dict, separators=(",", ":")) + "\n").encode("utf-8")
            with self._send_lock:
                self.conn.sendall(raw)
        except OSError:
            self.connected = False
            self.status_msg = "Disconnected from peer."

    def pop_all(self):
        with self._lock:
            msgs = list(self.msg_queue)
            self.msg_queue.clear()
            return msgs

    def pop_latest(self):
        with self._lock:
            if not self.msg_queue:
                return None
            msg = self.msg_queue[-1]
            self.msg_queue.clear()
            return msg

    def _recv_loop(self):
        buf = ""
        try:
            while self.connected and self.conn:
                data = self.conn.recv(16384)
                if not data:
                    break
                buf += data.decode("utf-8", errors="ignore")
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    if line.strip():
                        try:
                            parsed = json.loads(line)
                            with self._lock:
                                self.msg_queue.append(parsed)
                        except json.JSONDecodeError:
                            pass
        except OSError:
            pass
        finally:
            self.connected = False
            self.status_msg = "Peer disconnected."


# ==========================================
# PLAYER PROFILE & LEADERBOARD MANAGER
# ==========================================
class LeaderboardManager:
    """Stores players by unique ID, prevents duplicate entries, and syncs multiplayer peers."""

    def __init__(self, filepath=LEADERBOARD_FILE):
        self.filepath = filepath
        self.data = {"next_id": 1, "last_ip": get_local_ip(), "players": []}
        self.load()

    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict) and "players" in loaded:
                        self.data["next_id"] = int(loaded.get("next_id", len(loaded["players"]) + 1))
                        self.data["last_ip"] = loaded.get("last_ip", get_local_ip())
                        self.data["players"] = loaded.get("players", [])
            except Exception:
                pass

    def save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except Exception:
            pass

    def login_or_register(self, raw_name):
        clean_name = " ".join(raw_name.strip().split())
        if not clean_name:
            clean_name = "PLAYER"
        norm = clean_name.lower()

        # Match existing player case-insensitively to prevent duplicates
        for p in self.data["players"]:
            if p.get("name", "").strip().lower() == norm:
                if p.get("selected") not in BRAWLER_ROSTER:
                    p["selected"] = "SHELLY"
                if p.get("selected_p2") not in BRAWLER_ROSTER:
                    p["selected_p2"] = "COLT"
                return p, False

        pid = f"ID-{self.data['next_id']:03d}"
        self.data["next_id"] += 1
        new_player = {
            "id": pid,
            "name": clean_name,
            "trophies": 120,
            "coins": 450,
            "wins": 0,
            "kills": 0,
            "selected": "SHELLY",
            "selected_p2": "COLT",
        }
        self.data["players"].append(new_player)
        self.save()
        return new_player, True

    def apply_match_stats(self, player_name, trophy_change, coin_reward, won, kills, brawler_name=None):
        if not player_name:
            return
        profile, _ = self.login_or_register(player_name)
        profile["trophies"] = max(0, profile.get("trophies", 0) + trophy_change)
        profile["coins"] = profile.get("coins", 0) + coin_reward
        if won:
            profile["wins"] = profile.get("wins", 0) + 1
        profile["kills"] = profile.get("kills", 0) + max(0, int(kills))
        if brawler_name in BRAWLER_ROSTER:
            profile["selected"] = brawler_name
        self.save()

    def sync_from_remote(self, remote_players, active_player_name=None):
        """Merges authoritative Host leaderboard records into the local leaderboard."""
        if not isinstance(remote_players, list):
            return None
        for rp in remote_players:
            rname = " ".join(str(rp.get("name", "")).strip().split())
            if not rname:
                continue
            local_p, _ = self.login_or_register(rname)
            local_p["trophies"] = int(rp.get("trophies", local_p["trophies"]))
            local_p["coins"] = int(rp.get("coins", local_p["coins"]))
            local_p["wins"] = int(rp.get("wins", local_p["wins"]))
            local_p["kills"] = int(rp.get("kills", local_p["kills"]))
            if rp.get("selected") in BRAWLER_ROSTER:
                local_p["selected"] = rp["selected"]
        self.save()
        if active_player_name:
            updated_active, _ = self.login_or_register(active_player_name)
            return updated_active
        return None

    def get_ranked_players(self):
        return sorted(
            self.data["players"],
            key=lambda p: (p.get("trophies", 0), p.get("wins", 0), p.get("kills", 0)),
            reverse=True,
        )

    def get_rank_of(self, player_id):
        ranked = self.get_ranked_players()
        for idx, p in enumerate(ranked, start=1):
            if p.get("id") == player_id:
                return idx
        return len(ranked)


# ==========================================
# PROCEDURAL RETRO SOUND SYNTHESIZER
# ==========================================
class SoundEngine:
    def __init__(self, sample_rate=22050):
        self.sample_rate = sample_rate
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.last_played = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=sample_rate, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(16)
            self.enabled = True
            self._build_sound_bank()
        except pygame.error:
            self.enabled = False

    def _build_sound_bank(self):
        self.sounds["ui_click"] = self._synth_sweep(660, 920, 0.055, wave="square", vol=0.22)
        self.sounds["play_start"] = self._synth_notes([(523.25, 0.07), (659.25, 0.07), (783.99, 0.12)], wave="square", vol=0.28)
        self.sounds["shoot_shelly"] = self._synth_sweep(230, 52, 0.14, wave="saw", noise_mix=0.45, vol=0.34)
        self.sounds["shoot_colt"] = self._synth_sweep(820, 210, 0.065, wave="square", noise_mix=0.15, vol=0.24)
        self.sounds["shoot_barley"] = self._synth_sweep(310, 690, 0.13, wave="triangle", vol=0.26)
        self.sounds["glass_break"] = self._synth_sweep(1250, 320, 0.14, wave="square", noise_mix=0.65, vol=0.26)
        self.sounds["shoot_primo"] = self._synth_sweep(340, 95, 0.075, wave="triangle", noise_mix=0.35, vol=0.26)
        self.sounds["super_ready"] = self._synth_notes([(587.33, 0.06), (783.99, 0.06), (1046.50, 0.11)], wave="square", vol=0.28)
        self.sounds["super_cast"] = self._synth_sweep(190, 740, 0.26, wave="saw", noise_mix=0.25, vol=0.36)
        self.sounds["primo_slam"] = self._synth_sweep(175, 36, 0.28, wave="saw", noise_mix=0.55, vol=0.42)
        self.sounds["hit"] = self._synth_sweep(310, 130, 0.045, wave="square", vol=0.18)
        self.sounds["gem_pickup"] = self._synth_notes([(880.0, 0.055), (1318.5, 0.095)], wave="sine", vol=0.32)
        self.sounds["cube_pickup"] = self._synth_notes([(440.0, 0.05), (659.25, 0.05), (880.0, 0.09)], wave="triangle", vol=0.34)
        self.sounds["box_break"] = self._synth_sweep(260, 75, 0.16, wave="square", noise_mix=0.5, vol=0.30)
        self.sounds["elimination"] = self._synth_sweep(440, 58, 0.34, wave="saw", noise_mix=0.45, vol=0.36)
        self.sounds["countdown_tick"] = self._synth_sweep(987.77, 987.77, 0.065, wave="square", vol=0.22)
        self.sounds["victory"] = self._synth_notes([(523.25, 0.10), (659.25, 0.10), (783.99, 0.10), (1046.50, 0.24)], wave="square", vol=0.32)
        self.sounds["defeat"] = self._synth_notes([(392.00, 0.13), (369.99, 0.13), (349.23, 0.13), (261.63, 0.26)], wave="saw", vol=0.28)

    def _oscillator(self, phase, wave):
        if wave == "square":
            return 1.0 if math.sin(phase) >= 0 else -1.0
        if wave == "saw":
            return 2.0 * ((phase / math.tau) % 1.0) - 1.0
        if wave == "triangle":
            return (2.0 / math.pi) * math.asin(math.sin(phase))
        return math.sin(phase)

    def _synth_sweep(self, f_start, f_end, duration, wave="square", noise_mix=0.0, vol=0.3):
        n_samples = int(self.sample_rate * duration)
        buf = array.array("h")
        phase = 0.0
        for i in range(n_samples):
            t = i / max(1, n_samples - 1)
            freq = f_start + (f_end - f_start) * t
            phase += math.tau * freq / self.sample_rate
            attack = min(1.0, i / max(1, int(self.sample_rate * 0.008)))
            decay = (1.0 - t) ** 1.4
            tone = self._oscillator(phase, wave)
            sample = tone * (1.0 - noise_mix) + random.uniform(-1.0, 1.0) * noise_mix if noise_mix > 0 else tone
            val = int(max(-32767, min(32767, sample * attack * decay * vol * 32767)))
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _synth_notes(self, notes, wave="square", vol=0.3):
        buf = array.array("h")
        for freq, dur in notes:
            n_samples = int(self.sample_rate * dur)
            phase = 0.0
            for i in range(n_samples):
                t = i / max(1, n_samples - 1)
                phase += math.tau * freq / self.sample_rate
                attack = min(1.0, i / max(1, int(self.sample_rate * 0.006)))
                decay = (1.0 - t) ** 1.1
                sample = self._oscillator(phase, wave) * attack * decay
                val = int(max(-32767, min(32767, sample * vol * 32767)))
                buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, name, volume=1.0, min_gap_ms=35):
        if not self.enabled or self.muted or name not in self.sounds:
            return
        now = pygame.time.get_ticks()
        if now - self.last_played.get(name, -9999) < min_gap_ms:
            return
        self.last_played[name] = now
        snd = self.sounds[name]
        snd.set_volume(max(0.0, min(1.0, volume)))
        snd.play()

    def toggle_mute(self):
        self.muted = not self.muted
        if not self.muted:
            self.play("ui_click", 0.8)


# ==========================================
# GEOMETRY & ARTICULATED SPRITE RENDERER
# ==========================================
def to_world(cx, cy, angle, fwd, side, scale=1.0):
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    return (int(cx + (fwd * cos_a - side * sin_a) * scale), int(cy + (fwd * sin_a + side * cos_a) * scale))


def draw_star_shape(surface, cx, cy, outer_r, inner_r, fill_col, border_col=C_BLACK):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * (math.pi / 5)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(surface, fill_col, pts)
    pygame.draw.polygon(surface, border_col, pts, 2)


def draw_character_model(
    surface, name, cx, cy, angle, scale=1.0, walk_phase=0.0,
    left_recoil=0.0, right_recoil=0.0, hit_flash=False, z_height=0.0,
    ring_color=None, invuln=False,
):
    shadow_w, shadow_h = int(38 * scale), int(22 * scale)
    pygame.draw.ellipse(surface, (140, 120, 92), (int(cx - shadow_w // 2), int(cy + 8 * scale - shadow_h // 2), shadow_w, shadow_h))

    if ring_color:
        pygame.draw.circle(surface, ring_color, (int(cx), int(cy)), int(23 * scale), max(2, int(3 * scale)))

    by = cy - z_height
    stride_l = math.sin(walk_phase) * 7.5
    stride_r = -stride_l
    foot_col = (42, 44, 52) if not hit_flash else C_WHITE
    for side, st in ((-9, stride_l), (9, stride_r)):
        ft = to_world(cx, by, angle, st, side, scale)
        pygame.draw.circle(surface, foot_col, ft, int(6 * scale))
        pygame.draw.circle(surface, C_BLACK, ft, int(6 * scale), max(1, int(1.5 * scale)))

    if name == "SHELLY":
        body_col = C_WHITE if hit_flash else (156, 68, 228)
        skin_col = C_WHITE if hit_flash else (238, 186, 148)
        hair_col = C_WHITE if hit_flash else (112, 36, 178)
        band_col = C_WHITE if hit_flash else (255, 206, 48)
        for s in (-13, 13):
            pygame.draw.circle(surface, body_col, to_world(cx, by, angle, 2, s, scale), int(8 * scale))
        pygame.draw.circle(surface, body_col, (int(cx), int(by)), int(16 * scale))
        pygame.draw.circle(surface, C_BLACK, (int(cx), int(by)), int(16 * scale), max(2, int(2 * scale)))

        gun_start = to_world(cx, by, angle, 4 - right_recoil, 9, scale)
        gun_end = to_world(cx, by, angle, 26 - right_recoil, 9, scale)
        stock_end = to_world(cx, by, angle, -4 - right_recoil, 9, scale)
        pygame.draw.line(surface, (135, 78, 38), stock_end, gun_start, max(4, int(6 * scale)))
        pygame.draw.line(surface, (55, 62, 74), gun_start, gun_end, max(4, int(6 * scale)))
        pygame.draw.circle(surface, (30, 34, 42), gun_end, int(3.5 * scale))

        pony = to_world(cx, by, angle, -14, 0, scale)
        pygame.draw.circle(surface, hair_col, pony, int(9 * scale))
        pygame.draw.circle(surface, C_BLACK, pony, int(9 * scale), max(1, int(2 * scale)))

        head = to_world(cx, by, angle, 2, 0, scale)
        pygame.draw.circle(surface, skin_col, head, int(11 * scale))
        pygame.draw.circle(surface, hair_col, to_world(cx, by, angle, -2, 0, scale), int(11 * scale))
        pygame.draw.line(surface, band_col, to_world(cx, by, angle, 5, -9, scale), to_world(cx, by, angle, 5, 9, scale), max(3, int(4 * scale)))
        pygame.draw.circle(surface, C_BLACK, head, int(11 * scale), max(1, int(2 * scale)))

    elif name == "COLT":
        jacket_col = C_WHITE if hit_flash else (44, 126, 226)
        skin_col = C_WHITE if hit_flash else (246, 200, 166)
        hair_col = C_WHITE if hit_flash else (232, 54, 54)
        pygame.draw.circle(surface, jacket_col, (int(cx), int(by)), int(15 * scale))
        pygame.draw.circle(surface, C_BLACK, (int(cx), int(by)), int(15 * scale), max(2, int(2 * scale)))
        for side, rec in ((-13, left_recoil), (13, right_recoil)):
            pygame.draw.circle(surface, jacket_col, to_world(cx, by, angle, 6 - rec * 0.6, side, scale), int(6 * scale))
            g1, g2 = to_world(cx, by, angle, 10 - rec, side, scale), to_world(cx, by, angle, 24 - rec, side, scale)
            pygame.draw.line(surface, (195, 205, 218), g1, g2, max(3, int(5 * scale)))
            pygame.draw.line(surface, C_BLACK, g1, g2, max(1, int(1.5 * scale)))
        head = to_world(cx, by, angle, 2, 0, scale)
        pygame.draw.circle(surface, skin_col, head, int(11 * scale))
        pomp_b, pomp_f = to_world(cx, by, angle, -5, 0, scale), to_world(cx, by, angle, 7, 0, scale)
        pygame.draw.line(surface, hair_col, pomp_b, pomp_f, max(6, int(13 * scale)))
        pygame.draw.circle(surface, hair_col, pomp_b, int(8 * scale))
        pygame.draw.circle(surface, C_BLACK, head, int(11 * scale), max(1, int(2 * scale)))

    elif name == "BARLEY":
        vest_col = C_WHITE if hit_flash else (38, 118, 198)
        brass_col = C_WHITE if hit_flash else (218, 168, 92)
        hat_col = C_WHITE if hit_flash else (36, 40, 48)
        pygame.draw.circle(surface, vest_col, (int(cx), int(by)), int(16 * scale))
        pygame.draw.circle(surface, C_BLACK, (int(cx), int(by)), int(16 * scale), max(2, int(2 * scale)))
        pygame.draw.circle(surface, brass_col, to_world(cx, by, angle, 6 + right_recoil * 1.1, 13, scale), int(6 * scale))
        if right_recoil < 4.0:
            bp = to_world(cx, by, angle, 15 + right_recoil, 14, scale)
            pygame.draw.circle(surface, (82, 238, 108), bp, int(6 * scale))
            pygame.draw.circle(surface, C_BLACK, bp, int(6 * scale), max(1, int(1.5 * scale)))
        head = to_world(cx, by, angle, 1, 0, scale)
        pygame.draw.circle(surface, brass_col, head, int(11 * scale))
        pygame.draw.circle(surface, (255, 240, 120), to_world(cx, by, angle, 8, 0, scale), int(4.5 * scale))
        hat = to_world(cx, by, angle, -2, 0, scale)
        pygame.draw.circle(surface, hat_col, hat, int(8.5 * scale))
        pygame.draw.circle(surface, C_GOLD, hat, int(8.5 * scale), max(1, int(2 * scale)))

    elif name == "EL PRIMO":
        skin_col = C_WHITE if hit_flash else (228, 164, 118)
        mask_col = C_WHITE if hit_flash else (44, 118, 224)
        flame_col = C_WHITE if hit_flash else (245, 78, 52)
        for side in (-14, 14):
            sh = to_world(cx, by, angle, 0, side, scale)
            pygame.draw.circle(surface, skin_col, sh, int(9 * scale))
            pygame.draw.circle(surface, C_BLACK, sh, int(9 * scale), max(1, int(2 * scale)))
        pygame.draw.circle(surface, skin_col, (int(cx), int(by)), int(18 * scale))
        pygame.draw.circle(surface, C_BLACK, (int(cx), int(by)), int(18 * scale), max(2, int(2.5 * scale)))
        pygame.draw.line(surface, C_GOLD, to_world(cx, by, angle, 10, -12, scale), to_world(cx, by, angle, 10, 12, scale), max(3, int(4 * scale)))
        for side, rec in ((-14, left_recoil), (14, right_recoil)):
            fist = to_world(cx, by, angle, 11 + rec * 1.4, side, scale)
            pygame.draw.circle(surface, flame_col if rec > 1 else skin_col, fist, int(7 * scale))
            pygame.draw.circle(surface, C_BLACK, fist, int(7 * scale), max(1, int(2 * scale)))
        head = to_world(cx, by, angle, 2, 0, scale)
        pygame.draw.circle(surface, mask_col, head, int(11.5 * scale))
        pygame.draw.line(surface, flame_col, to_world(cx, by, angle, -6, 0, scale), to_world(cx, by, angle, 8, 0, scale), max(3, int(5 * scale)))
        pygame.draw.circle(surface, C_BLACK, head, int(11.5 * scale), max(1, int(2 * scale)))

    if invuln:
        pygame.draw.circle(surface, C_WHITE, (int(cx), int(by)), int(26 * scale), 2)


# ==========================================
# GAME ENTITIES
# ==========================================
class FloatingText:
    def __init__(self, x, y, text, color=(255, 255, 255), size=16):
        self.x, self.y, self.text, self.color, self.size, self.life = x, y, text, color, size, 45

    def update(self):
        self.y -= 0.9
        self.life -= 1


class Particle:
    def __init__(self, x, y, color, speed=3.5, life=22, radius=4):
        angle = random.uniform(0, math.tau)
        spd = random.uniform(0.6, speed)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * spd, math.sin(angle) * spd
        self.color, self.life, self.radius = color, life, radius

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.91
        self.vy *= 0.91
        self.life -= 1


class Shockwave:
    def __init__(self, x, y, max_r, color):
        self.x, self.y, self.r, self.max_r, self.color, self.life = x, y, 12, max_r, color, 18

    def update(self):
        self.r += (self.max_r - self.r) * 0.28
        self.life -= 1


class Wall:
    def __init__(self, x, y, w, h, destructible=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.destructible = destructible


class PowerBox:
    def __init__(self, x, y, hp=650):
        self.rect = pygame.Rect(x - 22, y - 22, 44, 44)
        self.hp = self.max_hp = hp
        self.hit_flash = 0


class PowerCube:
    def __init__(self, x, y, vx=0.0, vy=0.0):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.bob = random.uniform(0, math.tau)

    def update(self, world_w, world_h):
        self.x = max(45, min(world_w - 45, self.x + self.vx))
        self.y = max(45, min(world_h - 45, self.y + self.vy))
        self.vx *= 0.87
        self.vy *= 0.87
        self.bob += 0.12


class Gem:
    def __init__(self, x, y, vx=0.0, vy=0.0):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.bob = random.uniform(0, math.tau)

    def update(self, world_w, world_h):
        self.x = max(40, min(world_w - 40, self.x + self.vx))
        self.y = max(40, min(world_h - 40, self.y + self.vy))
        self.vx *= 0.88
        self.vy *= 0.88
        self.bob += 0.1


class Bullet:
    def __init__(self, x, y, angle, speed, damage, max_range, owner, is_super=False, is_melee=False):
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.speed, self.damage, self.dist_left = speed, damage, max_range
        self.owner, self.is_super, self.is_melee = owner, is_super, is_melee
        self.radius = 12 if is_melee else (8 if is_super else 5)
        self.hit_ids = set()


class LobBottle:
    def __init__(self, sx, sy, tx, ty, damage, owner, is_super=False):
        self.sx, self.sy, self.tx, self.ty = sx, sy, tx, ty
        self.x, self.y, self.progress = sx, sy, 0.0
        self.speed = 0.030 if not is_super else 0.026
        self.damage, self.owner, self.is_super = damage, owner, is_super


class AcidPuddle:
    def __init__(self, x, y, radius, damage, owner):
        self.x, self.y, self.radius, self.damage, self.owner = x, y, radius, damage, owner
        self.life = 150
        self.hit_cooldowns = {}


class Brawler:
    def __init__(self, name, x, y, team, player_num=0, label=""):
        self.name = name
        cfg = BRAWLER_STATS[name]
        self.spawn_x = self.x = x
        self.spawn_y = self.y = y
        self.vx = self.vy = 0.0
        self.team, self.player_num, self.label = team, player_num, label
        self.radius = 20

        self.base_hp = self.max_hp = self.hp = cfg["hp"]
        self.speed = cfg["speed"]
        self.ammo_regen = cfg["ammo_regen"]
        self.attack_range = cfg["range"]
        self.color, self.accent = cfg["color"], cfg["accent"]

        self.aim_angle = -math.pi / 2
        self.ammo = 3.0
        self.max_ammo = 3
        self.super_charge = 0
        self.shoot_cd = 0
        self.burst_queue = []

        self.walk_phase = random.uniform(0, math.tau)
        self.left_recoil = self.right_recoil = self.z_height = 0.0
        self.hit_flash = 0
        self.leap_state = None

        self.combat_timer = self.reveal_timer = self.poison_tick = self.respawn_timer = 0
        self.invuln_timer = 90
        self.dead = False
        self.gems = self.cubes = self.bounty_points = self.kills = self.damage_dealt = 0
        self.stars = 2

        self.ai_strafe_dir = random.choice([-1, 1])
        self.ai_timer = random.randint(20, 60)

    @property
    def is_human(self):
        return self.player_num > 0

    @property
    def damage_mult(self):
        return 1.0 + self.cubes * 0.12

    def add_power_cube(self):
        self.cubes += 1
        self.max_hp += 160
        self.hp = min(self.max_hp, self.hp + 160)

    def respawn(self):
        self.x, self.y = self.spawn_x, self.spawn_y
        self.vx = self.vy = self.z_height = 0.0
        self.hp = self.max_hp
        self.ammo = 3.0
        self.dead = False
        self.invuln_timer = 115
        self.leap_state = None
        self.burst_queue.clear()

    def in_bush(self, bushes):
        return any(b.collidepoint(self.x, self.y) for b in bushes)

    def is_visible_to(self, viewer_team, bushes, all_brawlers):
        if self.dead:
            return False
        if self.team == viewer_team or self.leap_state is not None:
            return True
        if not self.in_bush(bushes) or self.reveal_timer > 0 or self.gems > 0:
            return True
        return any(
            not b.dead and b.team == viewer_team and math.hypot(b.x - self.x, b.y - self.y) < 110
            for b in all_brawlers
        )

    def fire_primary(self, bullets, lobs, sfx, target_pos=None):
        if self.dead or self.leap_state or self.ammo < 1.0 or self.shoot_cd > 0:
            return
        self.ammo -= 1.0
        self.shoot_cd = 15
        self.combat_timer = 0
        self.reveal_timer = 45
        vol = 1.0 if self.is_human else 0.28
        mult = self.damage_mult

        if self.name == "SHELLY":
            self.right_recoil = 8.0
            sfx.play("shoot_shelly", vol)
            for off in (-0.18, -0.06, 0.06, 0.18):
                bullets.append(Bullet(self.x, self.y, self.aim_angle + off, 11.0, int(140 * mult), self.attack_range, self))
        elif self.name == "COLT":
            for i in range(6):
                self.burst_queue.append((i * 3, self.aim_angle, False, i % 2 == 0))
        elif self.name == "BARLEY":
            self.right_recoil = 9.0
            sfx.play("shoot_barley", vol)
            tx, ty = self._get_lob_target(target_pos, self.attack_range)
            lobs.append(LobBottle(self.x, self.y, tx, ty, int(150 * mult), self, is_super=False))
        elif self.name == "EL PRIMO":
            for i in range(4):
                self.burst_queue.append((i * 3, self.aim_angle, False, i % 2 == 0))

    def fire_super(self, bullets, lobs, sfx, target_pos=None, world_w=WIDTH, world_h=HEIGHT):
        if self.dead or self.leap_state or self.super_charge < 100:
            return
        self.super_charge = 0
        self.shoot_cd = 18
        self.combat_timer = 0
        self.reveal_timer = 60
        vol = 1.0 if self.is_human else 0.38
        mult = self.damage_mult
        sfx.play("super_cast", vol)

        if self.name == "SHELLY":
            self.right_recoil = 11.0
            sfx.play("shoot_shelly", vol)
            for off in (-0.27, -0.18, -0.09, 0.0, 0.09, 0.18, 0.27):
                bullets.append(Bullet(self.x, self.y, self.aim_angle + off, 12.5, int(180 * mult), 275, self, is_super=True))
        elif self.name == "COLT":
            for i in range(10):
                self.burst_queue.append((i * 2, self.aim_angle, True, i % 2 == 0))
        elif self.name == "BARLEY":
            self.right_recoil = 10.0
            tx, ty = self._get_lob_target(target_pos, self.attack_range)
            for ox, oy in [(0, 0), (-58, -38), (58, -38), (-58, 38), (58, 38)]:
                lobs.append(LobBottle(self.x, self.y, tx + ox, ty + oy, int(170 * mult), self, is_super=True))
        elif self.name == "EL PRIMO":
            tx, ty = self._get_lob_target(target_pos, 290)
            self.leap_state = [self.x, self.y, max(45, min(world_w - 45, tx)), max(45, min(world_h - 45, ty)), 0.0]

    def _get_lob_target(self, target_pos, max_r):
        if target_pos:
            dx, dy = target_pos[0] - self.x, target_pos[1] - self.y
            dist = math.hypot(dx, dy)
            if dist > max_r and dist > 0:
                dx, dy = (dx / dist) * max_r, (dy / dist) * max_r
            return self.x + dx, self.y + dy
        return self.x + math.cos(self.aim_angle) * (max_r * 0.82), self.y + math.sin(self.aim_angle) * (max_r * 0.82)


# ==========================================
# MAP BUILDERS & COLLISION HELPERS
# ==========================================
def build_gem_grab_map(w, h, horizontal_2p=False):
    if not horizontal_2p:
        walls = [
            Wall(180, 180, 140, 36, False), Wall(820, 180, 140, 36, False),
            Wall(180, 544, 140, 36, False), Wall(820, 544, 140, 36, False),
            Wall(365, 260, 36, 100, False), Wall(739, 400, 36, 100, False),
            Wall(470, 300, 40, 40, True), Wall(630, 300, 40, 40, True),
            Wall(470, 420, 40, 40, True), Wall(630, 420, 40, 40, True),
            Wall(550, 250, 40, 36, True), Wall(550, 474, 40, 36, True),
        ]
        bushes = [
            pygame.Rect(80, 290, 130, 180), pygame.Rect(930, 290, 130, 180),
            pygame.Rect(345, 440, 110, 90), pygame.Rect(685, 230, 110, 90),
        ]
        return walls, bushes

    cx, cy = w // 2, h // 2
    walls = [
        Wall(310, 210, 42, 160, False), Wall(310, h - 370, 42, 160, False),
        Wall(w - 352, 210, 42, 160, False), Wall(w - 352, h - 370, 42, 160, False),
        Wall(cx - 170, cy - 130, 42, 95, False), Wall(cx + 128, cy + 35, 42, 95, False),
        Wall(cx - 105, cy - 105, 40, 40, True), Wall(cx + 65, cy - 105, 40, 40, True),
        Wall(cx - 105, cy + 65, 40, 40, True), Wall(cx + 65, cy + 65, 40, 40, True),
    ]
    bushes = [
        pygame.Rect(460, 90, 210, 115), pygame.Rect(w - 670, 90, 210, 115),
        pygame.Rect(460, h - 205, 210, 115), pygame.Rect(w - 670, h - 205, 210, 115),
    ]
    return walls, bushes


def build_bounty_map(w, h, horizontal_2p=False):
    cx, cy = w // 2, h // 2
    if not horizontal_2p:
        walls = [
            Wall(220, 185, 130, 36, False), Wall(w - 350, 185, 130, 36, False),
            Wall(220, h - 221, 130, 36, False), Wall(w - 350, h - 221, 130, 36, False),
            Wall(cx - 170, cy - 20, 95, 40, False), Wall(cx + 75, cy - 20, 95, 40, False),
            Wall(cx - 20, cy - 155, 40, 75, True), Wall(cx - 20, cy + 80, 40, 75, True),
        ]
        bushes = [
            pygame.Rect(75, 270, 120, 220), pygame.Rect(w - 195, 270, 120, 220),
            pygame.Rect(cx - 130, 165, 260, 75), pygame.Rect(cx - 130, h - 240, 260, 75),
        ]
        return walls, bushes

    walls = [
        Wall(330, 200, 44, 155, False), Wall(330, h - 355, 44, 155, False),
        Wall(w - 374, 200, 44, 155, False), Wall(w - 374, h - 355, 44, 155, False),
        Wall(cx - 22, cy - 220, 44, 115, False), Wall(cx - 22, cy + 105, 44, 115, False),
        Wall(cx - 175, cy - 22, 75, 44, True), Wall(cx + 100, cy - 22, 75, 44, True),
    ]
    bushes = [
        pygame.Rect(450, 110, 195, 120), pygame.Rect(w - 645, 110, 195, 120),
        pygame.Rect(450, h - 230, 195, 120), pygame.Rect(w - 645, h - 230, 195, 120),
        pygame.Rect(cx - 120, cy - 75, 240, 150),
    ]
    return walls, bushes


def build_duel_1v1_map(w, h):
    cx, cy = w // 2, h // 2
    walls = [
        Wall(330, 215, 44, 150, False), Wall(330, h - 365, 44, 150, False),
        Wall(w - 374, 215, 44, 150, False), Wall(w - 374, h - 365, 44, 150, False),
        Wall(cx - 140, cy - 36, 90, 72, False), Wall(cx + 50, cy - 36, 90, 72, False),
        Wall(cx - 22, cy - 150, 44, 44, True), Wall(cx - 22, cy + 106, 44, 44, True),
        Wall(cx - 22, cy - 22, 44, 44, True),
    ]
    bushes = [
        pygame.Rect(450, 105, 180, 110), pygame.Rect(w - 630, 105, 180, 110),
        pygame.Rect(450, h - 215, 180, 110), pygame.Rect(w - 630, h - 215, 180, 110),
        pygame.Rect(cx - 75, 215, 150, 95), pygame.Rect(cx - 75, h - 310, 150, 95),
    ]
    return walls, bushes


def build_showdown_map(w, h, compact_2p=False):
    cx, cy = w // 2, h // 2
    if compact_2p:
        walls = [
            Wall(300, 190, 140, 40, False), Wall(300, 190, 40, 140, False),
            Wall(w - 440, 190, 140, 40, False), Wall(w - 340, 190, 40, 140, False),
            Wall(300, h - 230, 140, 40, False), Wall(300, h - 330, 40, 140, False),
            Wall(w - 440, h - 230, 140, 40, False), Wall(w - 340, h - 330, 40, 140, False),
            Wall(cx - 180, cy - 85, 38, 170, False), Wall(cx + 142, cy - 85, 38, 170, False),
        ]
        bushes = [
            pygame.Rect(490, 110, 170, 110), pygame.Rect(w - 660, 110, 170, 110),
            pygame.Rect(490, h - 220, 170, 110), pygame.Rect(w - 660, h - 220, 170, 110),
        ]
        box_coords = [
            (cx - 48, cy - 48), (cx + 48, cy - 48), (cx - 48, cy + 48), (cx + 48, cy + 48),
            (400, 290), (w - 400, 290), (400, h - 290), (w - 400, h - 290), (cx, 170), (cx, h - 170),
        ]
        return walls, bushes, [PowerBox(bx, by) for bx, by in box_coords]

    walls = [
        Wall(380, 380, 170, 42, False), Wall(380, 380, 42, 170, False),
        Wall(w - 550, 380, 170, 42, False), Wall(w - 422, 380, 42, 170, False),
        Wall(380, h - 422, 170, 42, False), Wall(380, h - 550, 42, 170, False),
        Wall(w - 550, h - 422, 170, 42, False), Wall(w - 422, h - 550, 42, 170, False),
        Wall(cx - 240, cy - 110, 40, 220, False), Wall(cx + 200, cy - 110, 40, 220, False),
        Wall(cx - 110, cy - 240, 220, 40, False), Wall(cx - 110, cy + 200, 220, 40, False),
        Wall(cx - 320, cy - 22, 44, 44, True), Wall(cx + 276, cy - 22, 44, 44, True),
    ]
    bushes = [
        pygame.Rect(210, 780, 140, 280), pygame.Rect(w - 350, 780, 140, 280),
        pygame.Rect(780, 210, 280, 140), pygame.Rect(780, h - 350, 280, 140),
        pygame.Rect(580, 580, 160, 160), pygame.Rect(w - 740, 580, 160, 160),
        pygame.Rect(580, h - 740, 160, 160), pygame.Rect(w - 740, h - 740, 160, 160),
    ]
    box_coords = [
        (cx - 50, cy - 50), (cx + 50, cy - 50), (cx - 50, cy + 50), (cx + 50, cy + 50),
        (480, 480), (w - 480, 480), (480, h - 480), (w - 480, h - 480),
        (cx, 310), (cx, h - 310), (310, cy), (w - 310, cy), (650, 270), (w - 650, h - 270),
    ]
    return walls, bushes, [PowerBox(bx, by) for bx, by in box_coords]


def resolve_wall_collisions(brawler, walls, boxes, world_w, world_h):
    brawler.x = max(brawler.radius + 10, min(world_w - brawler.radius - 10, brawler.x))
    brawler.y = max(brawler.radius + 10, min(world_h - brawler.radius - 10, brawler.y))
    for rect in [w.rect for w in walls] + [bx.rect for bx in boxes]:
        cx = max(rect.left, min(brawler.x, rect.right))
        cy = max(rect.top, min(brawler.y, rect.bottom))
        dx, dy = brawler.x - cx, brawler.y - cy
        d2 = dx * dx + dy * dy
        if d2 < brawler.radius ** 2:
            if d2 == 0:
                brawler.y -= brawler.radius
            else:
                d = math.sqrt(d2)
                ov = brawler.radius - d
                brawler.x += (dx / d) * ov
                brawler.y += (dy / d) * ov


def line_blocked_by_wall(x1, y1, x2, y2, walls):
    return any(w.rect.clipline((x1, y1), (x2, y2)) for w in walls)


# ==========================================
# MAIN GAME APPLICATION
# ==========================================
class BrawlGame:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        # Resizable window (enables the maximize button); the game draws on a fixed-size canvas
        # Open small enough to leave the title bar and taskbar visible
        desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
        fit = min(1.0, (desk_w - 40) / WIDTH, (desk_h - 110) / HEIGHT)
        pygame.display.set_mode((int(WIDTH * fit), int(HEIGHT * fit)), pygame.RESIZABLE)
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        pygame.display.set_caption("Brawl Arena — Leaderboards | Solo | Local 2P | Online Multiplayer")
        self.clock = pygame.time.Clock()
        self.sfx = SoundEngine(22050)
        self.net = NetSession()
        self.lb = LeaderboardManager(LEADERBOARD_FILE)

        self.font_xs = pygame.font.SysFont("segoeui", 14, bold=True)
        self.font_sm = pygame.font.SysFont("segoeui", 18, bold=True)
        self.font_md = pygame.font.SysFont("segoeui", 26, bold=True)
        self.font_lg = pygame.font.SysFont("segoeui", 40, bold=True)
        self.font_xl = pygame.font.SysFont("segoeui", 62, bold=True)

        self.active_player = None
        last_name = self.lb.data["players"][-1]["name"] if self.lb.data["players"] else ""
        self.name_input = last_name
        self.login_feedback = ""
        self.quick_profile_rects = []

        self.p1_idx = 0
        self.p2_idx = 1
        self.solo_mode_idx = 0
        self.two_p_mode_idx = 0
        self.online_mode_idx = 0

        self.is_2p = False
        self.net_role = None
        self.local_ip = get_local_ip()
        self.ip_input = self.lb.data.get("last_ip", self.local_ip)
        self.remote_brawler_name = "COLT"
        self.remote_player_name = "FRIEND"
        self.remote_ready = False

        self.state = "NAME_ENTRY"
        self.mm_timer = 0
        self.bg_scroll = 0.0

        self.reset_match_vars()

    def submit_player_name(self, name_to_use=None):
        chosen = self.name_input if name_to_use is None else name_to_use
        if not chosen.strip():
            self.login_feedback = "Please type a player name first!"
            return
        self.sfx.play("play_start")
        profile, is_new = self.lb.login_or_register(chosen)
        self.active_player = profile
        self.name_input = profile["name"]
        self.p1_idx = BRAWLER_ROSTER.index(profile.get("selected", "SHELLY"))
        self.p2_idx = BRAWLER_ROSTER.index(profile.get("selected_p2", "COLT"))
        if is_new:
            self.login_feedback = f"Registered {profile['name']} ({profile['id']}) on Leaderboards!"
        else:
            self.login_feedback = f"Welcome back {profile['name']}! Loaded {profile['id']}."
        self.state = "LOBBY"

    @property
    def current_mode(self):
        if self.net_role in ("HOST", "CLIENT"):
            return ONLINE_MODES[self.online_mode_idx]["id"]
        if self.is_2p:
            return TWO_P_MODES[self.two_p_mode_idx]["id"]
        return SOLO_P_MODES[self.solo_mode_idx]["id"]

    @property
    def online_format(self):
        return ONLINE_MODES[self.online_mode_idx]["format"]

    @property
    def my_brawler(self):
        if self.net_role == "CLIENT" and self.player2:
            return self.player2
        return self.player

    def reset_match_vars(self):
        self.world_w, self.world_h = WIDTH, HEIGHT
        self.cam_x = self.cam_y = 0.0
        self.view_zoom = 1.0

        self.walls, self.bushes, self.boxes, self.brawlers = [], [], [], []
        self.player = self.player2 = None
        self.bullets, self.lobs, self.puddles, self.gems, self.cubes = [], [], [], [], []
        self.particles, self.shockwaves, self.texts, self.kill_feed = [], [], [], []

        self.gem_spawn_timer = 110
        self.countdown_active = False
        self.countdown_team = None
        self.countdown_frames = 15 * FPS
        self.last_countdown_sec = 15

        self.safe_radius = 1280.0
        self.min_safe_radius = 135.0
        self.player_rank = 1

        self.bounty_star_active = False
        self.bounty_target_kills = 10

        self.winner_headline = "VICTORY!"
        self.winner_color = C_GOLD
        self.trophy_delta = 0
        self.match_start_buffer = 18

        self.aim_mode = "MOUSE"
        self.auto_aim_target = self.auto_aim_target_p2 = None
        self.shake_timer = self.shake_intensity = 0

    # ------------------------------------------
    # WINDOW SCALING
    # ------------------------------------------
    def get_view_rect(self):
        """Area of the window that shows the game, keeping its aspect ratio."""
        win_w, win_h = pygame.display.get_surface().get_size()
        scale = min(win_w / WIDTH, win_h / HEIGHT)
        view = pygame.Rect(0, 0, max(1, round(WIDTH * scale)), max(1, round(HEIGHT * scale)))
        view.center = (win_w // 2, win_h // 2)
        return view

    def to_game_pos(self, pos):
        """Converts a window pixel position into game coordinates."""
        view = self.get_view_rect()
        return ((pos[0] - view.x) * WIDTH // view.width, (pos[1] - view.y) * HEIGHT // view.height)

    def mouse_pos(self):
        return self.to_game_pos(pygame.mouse.get_pos())

    def present(self):
        window = pygame.display.get_surface()
        view = self.get_view_rect()
        window.fill((0, 0, 0))
        if view.size == (WIDTH, HEIGHT):
            window.blit(self.screen, view)
        else:
            window.blit(pygame.transform.smoothscale(self.screen, view.size), view)
        pygame.display.flip()

    def trigger_shake(self, frames=8, intensity=5):
        self.shake_timer = max(self.shake_timer, frames)
        self.shake_intensity = max(self.shake_intensity, intensity)

    # ------------------------------------------
    # MATCH INITIALIZATION
    # ------------------------------------------
    def start_match(self):
        self.reset_match_vars()
        mode = self.current_mode
        p1_name = BRAWLER_ROSTER[self.p1_idx]
        p2_name = self.remote_brawler_name if self.net_role in ("HOST", "CLIENT") else BRAWLER_ROSTER[self.p2_idx]
        my_tag = self.active_player["name"].upper() if self.active_player else "YOU"

        # 1) ONLINE 2-LAPTOP MULTIPLAYER
        if self.net_role in ("HOST", "CLIENT"):
            fmt = self.online_format
            host_lbl = my_tag if self.net_role == "HOST" else self.remote_player_name.upper()
            client_lbl = self.remote_player_name.upper() if self.net_role == "HOST" else my_tag

            if fmt == "1V1":
                self.world_w, self.world_h = 1440, 960
                self.view_zoom = WIDTH / self.world_w
                self.player = Brawler(p1_name, 160, self.world_h // 2, "P1", player_num=1, label=host_lbl)
                self.player.aim_angle = 0.0
                self.player2 = Brawler(p2_name, self.world_w - 160, self.world_h // 2, "P2", player_num=2, label=client_lbl)
                self.player2.aim_angle = math.pi
                self.brawlers = [self.player, self.player2]

                if mode == "BOUNTY":
                    self.walls, self.bushes = build_bounty_map(self.world_w, self.world_h, horizontal_2p=True)
                    self.bounty_star_active = True
                elif mode == "GEM_GRAB":
                    self.walls, self.bushes = build_gem_grab_map(self.world_w, self.world_h, horizontal_2p=True)
                elif mode == "SHOWDOWN":
                    self.walls, self.bushes, self.boxes = build_showdown_map(self.world_w, self.world_h, compact_2p=True)
                    self.safe_radius, self.min_safe_radius = 860.0, 120.0
                elif mode == "DUEL_1V1":
                    self.walls, self.bushes = build_duel_1v1_map(self.world_w, self.world_h)

            elif fmt in ("3V3_VS", "3V3_COOP"):
                self.world_w, self.world_h = WIDTH, HEIGHT
                self.view_zoom = 1.0
                if mode == "BOUNTY":
                    self.walls, self.bushes = build_bounty_map(self.world_w, self.world_h, horizontal_2p=False)
                    self.bounty_star_active = True
                else:
                    self.walls, self.bushes = build_gem_grab_map(self.world_w, self.world_h, horizontal_2p=False)

                self.player = Brawler(p1_name, WIDTH // 2 - 110, HEIGHT - 75, "BLUE", player_num=1, label=host_lbl)
                self.player.aim_angle = -math.pi / 2

                if fmt == "3V3_COOP":
                    self.player2 = Brawler(p2_name, WIDTH // 2 + 110, HEIGHT - 75, "BLUE", player_num=2, label=client_lbl)
                    self.player2.aim_angle = -math.pi / 2
                    ally_bot = random.choice([b for b in BRAWLER_ROSTER if b not in (p1_name, p2_name)])
                    a1 = Brawler(ally_bot, WIDTH // 2, HEIGHT - 75, "BLUE", label=ally_bot)
                    reds = random.sample(BRAWLER_ROSTER, 3)
                    e1, e2, e3 = (
                        Brawler(reds[0], WIDTH // 2 - 210, 75, "RED", label=reds[0]),
                        Brawler(reds[1], WIDTH // 2, 75, "RED", label=reds[1]),
                        Brawler(reds[2], WIDTH // 2 + 210, 75, "RED", label=reds[2]),
                    )
                    for e in (e1, e2, e3):
                        e.aim_angle = math.pi / 2
                    self.brawlers = [self.player, self.player2, a1, e1, e2, e3]
                else:
                    self.player2 = Brawler(p2_name, WIDTH // 2, 75, "RED", player_num=2, label=client_lbl)
                    self.player2.aim_angle = math.pi / 2
                    blues = random.sample([b for b in BRAWLER_ROSTER if b != p1_name], 2)
                    a1 = Brawler(blues[0], WIDTH // 2 + 110, HEIGHT - 75, "BLUE", label=blues[0])
                    a2 = Brawler(blues[1], WIDTH // 2 + 240, HEIGHT - 75, "BLUE", label=blues[1])
                    reds = random.sample([b for b in BRAWLER_ROSTER if b != p2_name], 2)
                    e1 = Brawler(reds[0], WIDTH // 2 - 210, 75, "RED", label=reds[0])
                    e2 = Brawler(reds[1], WIDTH // 2 + 210, 75, "RED", label=reds[1])
                    for e in (e1, e2):
                        e.aim_angle = math.pi / 2
                    self.brawlers = [self.player, self.player2, a1, a2, e1, e2]

            self.aim_mode = "MOUSE"
            self.state = "PLAYING"
            return

        # 2) LOCAL SAME-KEYBOARD 2P
        if self.is_2p:
            self.world_w, self.world_h = 1440, 960
            self.view_zoom = WIDTH / self.world_w
            self.aim_mode = "AUTO"
            self.player = Brawler(p1_name, 160, self.world_h // 2, "P1", player_num=1, label=my_tag)
            self.player.aim_angle = 0.0
            self.player2 = Brawler(p2_name, self.world_w - 160, self.world_h // 2, "P2", player_num=2, label="P2")
            self.player2.aim_angle = math.pi
            self.brawlers = [self.player, self.player2]

            if mode == "BOUNTY":
                self.walls, self.bushes = build_bounty_map(self.world_w, self.world_h, horizontal_2p=True)
                self.bounty_star_active = True
            elif mode == "GEM_GRAB":
                self.walls, self.bushes = build_gem_grab_map(self.world_w, self.world_h, horizontal_2p=True)
            elif mode == "SHOWDOWN":
                self.walls, self.bushes, self.boxes = build_showdown_map(self.world_w, self.world_h, compact_2p=True)
                self.safe_radius, self.min_safe_radius = 860.0, 120.0
            elif mode == "DUEL_1V1":
                self.walls, self.bushes = build_duel_1v1_map(self.world_w, self.world_h)

            self.state = "PLAYING"
            return

        # 3) 1-PLAYER SOLO / 3v3 BOT MATCHES
        if mode in ("GEM_GRAB", "BOUNTY"):
            self.world_w, self.world_h = WIDTH, HEIGHT
            self.view_zoom = 1.0
            if mode == "BOUNTY":
                self.bounty_star_active = True
                self.walls, self.bushes = build_bounty_map(self.world_w, self.world_h, horizontal_2p=False)
            else:
                self.walls, self.bushes = build_gem_grab_map(self.world_w, self.world_h, horizontal_2p=False)

            self.player = Brawler(p1_name, WIDTH // 2, HEIGHT - 75, "BLUE", player_num=1, label=my_tag)
            self.player.aim_angle = -math.pi / 2
            ally_choices = random.sample([b for b in BRAWLER_ROSTER if b != p1_name], 2)
            a1 = Brawler(ally_choices[0], WIDTH // 2 - 200, HEIGHT - 75, "BLUE", label=ally_choices[0])
            a2 = Brawler(ally_choices[1], WIDTH // 2 + 200, HEIGHT - 75, "BLUE", label=ally_choices[1])
            red_choices = random.sample(BRAWLER_ROSTER, 3)
            e1, e2, e3 = (
                Brawler(red_choices[0], WIDTH // 2 - 200, 75, "RED", label=red_choices[0]),
                Brawler(red_choices[1], WIDTH // 2, 75, "RED", label=red_choices[1]),
                Brawler(red_choices[2], WIDTH // 2 + 200, 75, "RED", label=red_choices[2]),
            )
            for e in (e1, e2, e3):
                e.aim_angle = math.pi / 2
            self.brawlers = [self.player, a1, a2, e1, e2, e3]
            self.aim_mode = "MOUSE"

        elif mode == "SHOWDOWN":
            self.world_w, self.world_h = 1850, 1850
            self.view_zoom = 1.0
            self.safe_radius, self.min_safe_radius = 1280.0, 135.0
            self.walls, self.bushes, self.boxes = build_showdown_map(self.world_w, self.world_h, compact_2p=False)

            spawn_points = [
                (925, 1660), (220, 220), (925, 190), (1630, 220), (190, 680),
                (1660, 680), (190, 1170), (1660, 1170), (240, 1610), (1610, 1610),
            ]
            self.player = Brawler(p1_name, spawn_points[0][0], spawn_points[0][1], "SOLO_0", player_num=1, label=my_tag)
            self.player.aim_angle = -math.pi / 2
            self.brawlers.append(self.player)

            bot_names = ["SPIKE_BOT", "LEON_BOT", "CROW_BOT", "NITA_BOT", "JESSIE_BOT", "BULL_BOT", "PIPER_BOT", "BO_BOT", "POCO_BOT"]
            for idx in range(1, 10):
                b_type = random.choice(BRAWLER_ROSTER)
                sx, sy = spawn_points[idx]
                bot = Brawler(b_type, sx, sy, f"SOLO_{idx}", player_num=0, label=bot_names[idx - 1])
                bot.aim_angle = math.atan2(self.world_h / 2 - sy, self.world_w / 2 - sx)
                self.brawlers.append(bot)

            self.cam_x = max(0, min(self.world_w - WIDTH, self.player.x - WIDTH // 2))
            self.cam_y = max(0, min(self.world_h - HEIGHT, self.player.y - HEIGHT // 2))
            self.aim_mode = "MOUSE"

        self.state = "PLAYING"

    def find_auto_aim_target(self, brawler):
        visible_enemies = [
            e for e in self.brawlers
            if not e.dead and e.team != brawler.team
            and (self.is_2p or self.net_role is not None or e.is_visible_to(brawler.team, self.bushes, self.brawlers))
        ]
        if visible_enemies:
            closest = min(visible_enemies, key=lambda e: math.hypot(e.x - brawler.x, e.y - brawler.y))
            if math.hypot(closest.x - brawler.x, closest.y - brawler.y) <= brawler.attack_range + 45:
                return closest
        if self.current_mode == "SHOWDOWN" and self.boxes:
            closest_box = min(self.boxes, key=lambda bx: math.hypot(bx.rect.centerx - brawler.x, bx.rect.centery - brawler.y))
            if math.hypot(closest_box.rect.centerx - brawler.x, closest_box.rect.centery - brawler.y) <= brawler.attack_range + 20:
                return closest_box
        return None

    def get_target_coords(self, target):
        if target is None:
            return None
        return (target.rect.centerx, target.rect.centery) if isinstance(target, PowerBox) else (target.x, target.y)

    # ------------------------------------------
    # UPDATE & NETWORK SYNCHRONIZATION
    # ------------------------------------------
    def update(self):
        self.bg_scroll = (self.bg_scroll + 0.6) % 80
        if self.shake_timer > 0:
            self.shake_timer -= 1

        if self.state == "ONLINE_HOST":
            self.update_online_host_lobby()
        elif self.state == "ONLINE_JOIN":
            self.update_online_join_lobby()
        elif self.state == "MATCHMAKING":
            self.mm_timer -= 1
            if self.mm_timer <= 0:
                self.start_match()
        elif self.state == "PLAYING":
            if self.net_role == "CLIENT":
                self.update_online_client_match()
            else:
                self.update_match()
                if self.net_role == "HOST":
                    self.broadcast_host_state()

    def update_online_host_lobby(self):
        for msg in self.net.pop_all():
            if msg.get("t") == "hello":
                new_brawler = msg.get("brawler", "COLT")
                new_pname = " ".join(str(msg.get("pname", "FRIEND")).strip().split()) or "FRIEND"
                changed = (new_brawler != self.remote_brawler_name) or (new_pname != self.remote_player_name) or (not self.remote_ready)
                self.remote_brawler_name = new_brawler
                self.remote_player_name = new_pname
                self.remote_ready = True
                if changed:
                    fp, _ = self.lb.login_or_register(self.remote_player_name)
                    if self.remote_brawler_name in BRAWLER_ROSTER:
                        fp["selected"] = self.remote_brawler_name
                    self.lb.save()

        if self.net.connected:
            self.net.send({
                "t": "lobby",
                "host_brawler": BRAWLER_ROSTER[self.p1_idx],
                "host_name": self.active_player["name"] if self.active_player else "HOST",
                "mode_idx": self.online_mode_idx,
                "lb": self.lb.data["players"],
            })

    def update_online_join_lobby(self):
        if not self.net.connected:
            return
        self.net.send({
            "t": "hello",
            "brawler": BRAWLER_ROSTER[self.p1_idx],
            "pname": self.active_player["name"] if self.active_player else "FRIEND",
        })
        for msg in self.net.pop_all():
            t = msg.get("t")
            if t == "lobby":
                self.remote_brawler_name = msg.get("host_brawler", "SHELLY")
                self.remote_player_name = msg.get("host_name", "HOST")
                self.online_mode_idx = msg.get("mode_idx", 0) % len(ONLINE_MODES)
                if "lb" in msg and self.active_player:
                    self.active_player = self.lb.sync_from_remote(msg["lb"], self.active_player["name"])
            elif t == "start":
                self.online_mode_idx = msg.get("mode_idx", 0) % len(ONLINE_MODES)
                host_b = msg.get("host_brawler", "SHELLY")
                client_b = msg.get("client_brawler", BRAWLER_ROSTER[self.p1_idx])
                self.remote_player_name = msg.get("host_name", "HOST")
                saved_p1 = self.p1_idx
                self.p1_idx = BRAWLER_ROSTER.index(host_b) if host_b in BRAWLER_ROSTER else 0
                self.remote_brawler_name = client_b
                self.start_match()
                self.p1_idx = saved_p1
                self.sfx.play("play_start")
                return
            elif t == "state":
                # Fallback if first arena state frame arrives immediately after start
                saved_p1 = self.p1_idx
                b_rows = msg.get("b", [])
                if b_rows:
                    host_b = b_rows[0][18]
                    self.remote_player_name = b_rows[0][20]
                    self.p1_idx = BRAWLER_ROSTER.index(host_b) if host_b in BRAWLER_ROSTER else 0
                self.remote_brawler_name = BRAWLER_ROSTER[saved_p1]
                self.start_match()
                self.p1_idx = saved_p1
                self.sfx.play("play_start")
                return

    def broadcast_host_state(self):
        if not self.net.connected:
            return
        b_list = [
            [
                round(b.x, 1), round(b.y, 1), round(b.aim_angle, 3), int(b.hp), int(b.max_hp),
                round(b.ammo, 2), int(b.super_charge), 1 if b.dead else 0, b.gems, b.cubes,
                b.stars, b.bounty_points, round(b.z_height, 1), b.hit_flash, round(b.left_recoil, 1),
                round(b.right_recoil, 1), round(b.walk_phase, 2), b.invuln_timer, b.name, b.team,
                b.label, b.kills, b.damage_dealt,
            ]
            for b in self.brawlers
        ]
        payload = {
            "t": "state", "st": self.state, "wh": self.winner_headline,
            "sr": round(self.safe_radius, 1), "bs": 1 if self.bounty_star_active else 0,
            "cd": [1 if self.countdown_active else 0, self.countdown_team, self.countdown_frames],
            "b": b_list,
            "bul": [[round(p.x, 1), round(p.y, 1), p.radius, 1 if p.is_super else 0, 1 if p.is_melee else 0] for p in self.bullets],
            "lob": [[round(l.x, 1), round(l.y, 1), round(l.progress, 3)] for l in self.lobs],
            "pud": [[round(p.x, 1), round(p.y, 1), p.radius] for p in self.puddles],
            "gem": [[round(g.x, 1), round(g.y, 1)] for g in self.gems],
            "cub": [[round(c.x, 1), round(c.y, 1)] for c in self.cubes],
            "box": [[bx.rect.x, bx.rect.y, bx.hp, bx.max_hp, bx.hit_flash] for bx in self.boxes],
            "wal": [[w.rect.x, w.rect.y, w.rect.w, w.rect.h, 1 if w.destructible else 0] for w in self.walls],
            "kf": [m for m, _ in self.kill_feed[-3:]],
        }
        if self.state == "GAME_OVER":
            payload["lb"] = self.lb.data["players"]
        self.net.send(payload)

    def update_online_client_match(self):
        if not self.net.connected:
            self.state = "ONLINE_JOIN"
            return

        keys = pygame.key.get_pressed()
        mouse_btns = pygame.mouse.get_pressed()
        ix = int(keys[pygame.K_d] - keys[pygame.K_a])
        iy = int(keys[pygame.K_s] - keys[pygame.K_w])

        me = self.player2
        shoot_req = bool(keys[pygame.K_o] or keys[pygame.K_0] or keys[pygame.K_KP0] or mouse_btns[0])
        super_req = bool(keys[pygame.K_SPACE] or keys[pygame.K_p] or mouse_btns[2])

        if keys[pygame.K_o] or keys[pygame.K_0] or keys[pygame.K_KP0]:
            self.aim_mode = "AUTO"
        if mouse_btns[0] or mouse_btns[2]:
            self.aim_mode = "MOUSE"

        aim_ang = me.aim_angle if me else 0.0
        target_pt = None
        if me and not me.dead:
            if self.aim_mode == "AUTO":
                tgt = self.find_auto_aim_target(me)
                self.auto_aim_target = tgt
                aim_pt = self.get_target_coords(tgt)
                if aim_pt:
                    aim_ang = math.atan2(aim_pt[1] - me.y, aim_pt[0] - me.x)
                    target_pt = [round(aim_pt[0], 1), round(aim_pt[1], 1)]
                elif ix != 0 or iy != 0:
                    aim_ang = math.atan2(iy, ix)
            else:
                self.auto_aim_target = None
                mx, my = self.mouse_pos()
                wx, wy = (mx / self.view_zoom) + self.cam_x, (my / self.view_zoom) + self.cam_y
                aim_ang = math.atan2(wy - me.y, wx - me.x)
                target_pt = [round(wx, 1), round(wy, 1)]
            me.aim_angle = aim_ang

        self.net.send({"t": "inp", "ix": ix, "iy": iy, "aim": round(aim_ang, 3), "sh": 1 if shoot_req else 0, "sp": 1 if super_req else 0, "tp": target_pt})

        state_msgs = [m for m in self.net.pop_all() if m.get("t") == "state"]
        if not state_msgs:
            return
        msg = state_msgs[-1]

        self.safe_radius = msg.get("sr", self.safe_radius)
        self.bounty_star_active = bool(msg.get("bs", 0))
        cd = msg.get("cd", [0, None, 0])
        self.countdown_active, self.countdown_team, self.countdown_frames = bool(cd[0]), cd[1], cd[2]
        self.kill_feed = [(m, 120) for m in msg.get("kf", [])]

        for idx, row in enumerate(msg.get("b", [])):
            if idx >= len(self.brawlers):
                break
            b = self.brawlers[idx]
            prev_hp, prev_dead = b.hp, b.dead
            b.x, b.y, b.aim_angle, b.hp, b.max_hp = row[0], row[1], row[2], row[3], row[4]
            b.ammo, b.super_charge, b.dead = row[5], row[6], bool(row[7])
            b.gems, b.cubes, b.stars, b.bounty_points = row[8], row[9], row[10], row[11]
            b.z_height, b.hit_flash = row[12], row[13]
            b.left_recoil, b.right_recoil, b.walk_phase, b.invuln_timer = row[14], row[15], row[16], row[17]
            b.kills, b.damage_dealt = row[21], row[22]

            if b == me and b.hp < prev_hp and not b.dead:
                self.sfx.play("hit", 0.75, min_gap_ms=50)
            if not prev_dead and b.dead:
                self.sfx.play("elimination", 0.9)
                self.spawn_particles(b.x, b.y, b.color, 20, 26, 5)
                if b == me:
                    self.trigger_shake(8, 5)

        dummy_owner = self.player or Brawler("SHELLY", 0, 0, "BLUE")
        self.bullets = []
        for px, py, rad, is_s, is_m in msg.get("bul", []):
            bl = Bullet(px, py, 0, 0, 0, 0, dummy_owner, is_super=bool(is_s), is_melee=bool(is_m))
            bl.radius = rad
            self.bullets.append(bl)

        self.lobs = []
        for lx, ly, prog in msg.get("lob", []):
            lb = LobBottle(lx, ly, lx, ly, 0, dummy_owner)
            lb.progress = prog
            self.lobs.append(lb)

        self.puddles = [AcidPuddle(px, py, rad, 0, dummy_owner) for px, py, rad in msg.get("pud", [])]
        self.gems = [Gem(gx, gy) for gx, gy in msg.get("gem", [])]
        self.cubes = [PowerCube(cx, cy) for cx, cy in msg.get("cub", [])]
        self.boxes = []
        for bx, by, bhp, bmhp, bhf in msg.get("box", []):
            pb = PowerBox(bx + 22, by + 22, bmhp)
            pb.hp, pb.hit_flash = bhp, bhf
            self.boxes.append(pb)
        self.walls = [Wall(wx, wy, ww, wh, bool(wd)) for wx, wy, ww, wh, wd in msg.get("wal", [])]

        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

        if msg.get("st") == "GAME_OVER":
            self.winner_headline = msg.get("wh", "MATCH OVER!")
            if self.online_format == "3V3_COOP":
                client_won = "BLUE" in self.winner_headline
            else:
                client_won = (me and me.label in self.winner_headline) or ("RED" in self.winner_headline and "BOT" not in self.winner_headline)
            self.winner_color = C_GOLD if client_won else C_RED_TEAM
            self.trophy_delta = 5 if client_won else -2
            self.sfx.play("victory" if client_won else "defeat", 1.0)
            if "lb" in msg and self.active_player:
                self.active_player = self.lb.sync_from_remote(msg["lb"], self.active_player["name"])
            else:
                self.record_profile_result(won=client_won, trophy_change=self.trophy_delta, coin_reward=20 if client_won else 8)
            self.state = "GAME_OVER"

    def update_match(self):
        if self.match_start_buffer > 0:
            self.match_start_buffer -= 1

        mode = self.current_mode
        keys = pygame.key.get_pressed()
        mouse_btns = pygame.mouse.get_pressed()

        if mode == "GEM_GRAB":
            self.gem_spawn_timer -= 1
            if self.gem_spawn_timer <= 0:
                self.gem_spawn_timer = 310
                angle = random.uniform(0, math.tau)
                self.gems.append(Gem(self.world_w // 2, self.world_h // 2, math.cos(angle) * 3.2, math.sin(angle) * 3.2))
                self.spawn_particles(self.world_w // 2, self.world_h // 2, C_GEM, 10)
        elif mode == "SHOWDOWN":
            shrink_rate = 0.14 if (self.is_2p or self.net_role == "HOST") else 0.19
            if self.safe_radius > self.min_safe_radius:
                self.safe_radius = max(self.min_safe_radius, self.safe_radius - shrink_rate)
        elif mode == "BOUNTY" and self.bounty_star_active:
            cx_s, cy_s = self.world_w // 2, self.world_h // 2
            for b in self.brawlers:
                if not b.dead and not b.leap_state and math.hypot(b.x - cx_s, b.y - cy_s) < b.radius + 18:
                    self.bounty_star_active = False
                    b.bounty_points += 1
                    b.stars = min(7, b.stars + 1)
                    self.sfx.play("gem_pickup", 1.0 if b.is_human else 0.5)
                    self.spawn_particles(cx_s, cy_s, C_BOUNTY_STAR, 16, 24, 5)
                    self.texts.append(FloatingText(b.x, b.y - 30, "+1 BOUNTY STAR!", C_BOUNTY_STAR, 16))
                    break

        # Player 1 / Host controls
        if self.player and not self.player.dead and not self.player.leap_state:
            ix, iy = keys[pygame.K_d] - keys[pygame.K_a], keys[pygame.K_s] - keys[pygame.K_w]
            if ix != 0 or iy != 0:
                ln = math.hypot(ix, iy)
                tvx, tvy = (ix / ln) * self.player.speed, (iy / ln) * self.player.speed
            else:
                tvx = tvy = 0.0
            self.player.vx += (tvx - self.player.vx) * 0.35
            self.player.vy += (tvy - self.player.vy) * 0.35
            self.player.x += self.player.vx
            self.player.y += self.player.vy

            p1_shoot = keys[pygame.K_o] or keys[pygame.K_0] or keys[pygame.K_KP0]
            p1_super = keys[pygame.K_SPACE] or keys[pygame.K_p]
            if p1_shoot or p1_super or self.is_2p:
                if p1_shoot or p1_super:
                    self.aim_mode = "AUTO"
                if self.aim_mode == "AUTO":
                    target = self.find_auto_aim_target(self.player)
                    self.auto_aim_target = target
                    aim_pt = self.get_target_coords(target)
                    if aim_pt:
                        self.player.aim_angle = math.atan2(aim_pt[1] - self.player.y, aim_pt[0] - self.player.x)
                    elif math.hypot(self.player.vx, self.player.vy) > 0.4:
                        self.player.aim_angle = math.atan2(self.player.vy, self.player.vx)
                    if self.match_start_buffer <= 0:
                        if p1_super and self.player.super_charge >= 100:
                            self.player.fire_super(self.bullets, self.lobs, self.sfx, aim_pt, self.world_w, self.world_h)
                            self.trigger_shake(7, 4)
                        elif p1_shoot:
                            self.player.fire_primary(self.bullets, self.lobs, self.sfx, aim_pt)

            if self.aim_mode == "MOUSE" and not self.is_2p:
                self.auto_aim_target = None
                mx, my = self.mouse_pos()
                wx, wy = (mx / self.view_zoom) + self.cam_x, (my / self.view_zoom) + self.cam_y
                self.player.aim_angle = math.atan2(wy - self.player.y, wx - self.player.x)
                if self.match_start_buffer <= 0 and mouse_btns[0]:
                    self.player.fire_primary(self.bullets, self.lobs, self.sfx, (wx, wy))

        # Player 2 (Online Client or Same-Keyboard P2)
        if self.net_role == "HOST" and self.player2 and not self.player2.dead and not self.player2.leap_state:
            inp_msgs = [m for m in self.net.pop_all() if m.get("t") == "inp"]
            if inp_msgs:
                latest_inp = inp_msgs[-1]
                ix2 = max(-1, min(1, latest_inp.get("ix", 0)))
                iy2 = max(-1, min(1, latest_inp.get("iy", 0)))
                if ix2 != 0 or iy2 != 0:
                    ln2 = math.hypot(ix2, iy2)
                    tvx2, tvy2 = (ix2 / ln2) * self.player2.speed, (iy2 / ln2) * self.player2.speed
                else:
                    tvx2 = tvy2 = 0.0
                self.player2.vx += (tvx2 - self.player2.vx) * 0.35
                self.player2.vy += (tvy2 - self.player2.vy) * 0.35
                self.player2.aim_angle = latest_inp.get("aim", self.player2.aim_angle)
                tp = latest_inp.get("tp")
                aim_pt2 = (tp[0], tp[1]) if tp else None
                any_shoot = any(m.get("sh") for m in inp_msgs)
                any_super = any(m.get("sp") for m in inp_msgs)
                if self.match_start_buffer <= 0:
                    if any_super and self.player2.super_charge >= 100:
                        self.player2.fire_super(self.bullets, self.lobs, self.sfx, aim_pt2, self.world_w, self.world_h)
                    elif any_shoot:
                        self.player2.fire_primary(self.bullets, self.lobs, self.sfx, aim_pt2)
            self.player2.x += self.player2.vx
            self.player2.y += self.player2.vy

        elif self.is_2p and self.player2 and not self.player2.dead and not self.player2.leap_state:
            ix2, iy2 = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT], keys[pygame.K_DOWN] - keys[pygame.K_UP]
            if ix2 != 0 or iy2 != 0:
                ln2 = math.hypot(ix2, iy2)
                tvx2, tvy2 = (ix2 / ln2) * self.player2.speed, (iy2 / ln2) * self.player2.speed
            else:
                tvx2 = tvy2 = 0.0
            self.player2.vx += (tvx2 - self.player2.vx) * 0.35
            self.player2.vy += (tvy2 - self.player2.vy) * 0.35
            self.player2.x += self.player2.vx
            self.player2.y += self.player2.vy

            target2 = self.find_auto_aim_target(self.player2)
            self.auto_aim_target_p2 = target2
            aim_pt2 = self.get_target_coords(target2)
            if aim_pt2:
                self.player2.aim_angle = math.atan2(aim_pt2[1] - self.player2.y, aim_pt2[0] - self.player2.x)
            elif math.hypot(self.player2.vx, self.player2.vy) > 0.4:
                self.player2.aim_angle = math.atan2(self.player2.vy, self.player2.vx)

            p2_shoot = keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]
            p2_super = keys[pygame.K_RSHIFT] or keys[pygame.K_LSHIFT]
            if self.match_start_buffer <= 0:
                if p2_super and self.player2.super_charge >= 100:
                    self.player2.fire_super(self.bullets, self.lobs, self.sfx, aim_pt2, self.world_w, self.world_h)
                    self.trigger_shake(7, 4)
                elif p2_shoot:
                    self.player2.fire_primary(self.bullets, self.lobs, self.sfx, aim_pt2)

        # Update Brawlers
        cx_map, cy_map = self.world_w / 2, self.world_h / 2
        for b in self.brawlers:
            if b.dead:
                if mode in ("GEM_GRAB", "BOUNTY"):
                    b.respawn_timer -= 1
                    if b.respawn_timer <= 0:
                        b.respawn()
                continue

            prev_x, prev_y = b.x, b.y
            if b.leap_state is not None:
                sx, sy, tx, ty, prog = b.leap_state
                prog += 0.042
                b.leap_state[4] = prog
                b.x = sx + (tx - sx) * min(1.0, prog)
                b.y = sy + (ty - sy) * min(1.0, prog)
                b.z_height = math.sin(min(1.0, prog) * math.pi) * 95
                if prog >= 1.0:
                    b.leap_state = None
                    b.z_height = 0.0
                    self.sfx.play("primo_slam", 1.0 if b.is_human else 0.45)
                    self.shockwaves.append(Shockwave(b.x, b.y, 95, C_GOLD))
                    self.spawn_particles(b.x, b.y, (255, 130, 50), 18, 24, 5)
                    self.trigger_shake(10, 6)
                    for w in self.walls[:]:
                        if w.destructible and math.hypot(w.rect.centerx - b.x, w.rect.centery - b.y) < 95:
                            self.walls.remove(w)
                    for bx in self.boxes[:]:
                        if math.hypot(bx.rect.centerx - b.x, bx.rect.centery - b.y) < 95:
                            self.damage_power_box(bx, int(420 * b.damage_mult))
                    for target in self.brawlers:
                        if not target.dead and target.team != b.team and math.hypot(target.x - b.x, target.y - b.y) < 95:
                            self.apply_damage(b, target, int(420 * b.damage_mult), is_super=True)
                continue

            b.left_recoil = max(0.0, b.left_recoil - 0.75)
            b.right_recoil = max(0.0, b.right_recoil - 0.75)
            b.hit_flash = max(0, b.hit_flash - 1)
            b.ammo = min(b.max_ammo, b.ammo + b.ammo_regen)
            b.shoot_cd = max(0, b.shoot_cd - 1)
            b.reveal_timer = max(0, b.reveal_timer - 1)
            b.invuln_timer = max(0, b.invuln_timer - 1)
            b.combat_timer += 1

            if b.combat_timer > 180 and b.hp < b.max_hp:
                b.hp = min(b.max_hp, b.hp + 3.4)

            if mode == "SHOWDOWN":
                if math.hypot(b.x - cx_map, b.y - cy_map) > self.safe_radius:
                    b.poison_tick += 1
                    if b.poison_tick >= 48:
                        b.poison_tick = 0
                        self.spawn_particles(b.x, b.y, C_POISON, 6, 16, 4)
                        self.apply_damage(None, b, 150, is_super=False)
                else:
                    b.poison_tick = 0

            for item in b.burst_queue[:]:
                delay, ang, is_sup, is_left = item
                b.burst_queue.remove(item)
                if delay <= 0:
                    if is_left:
                        b.left_recoil = 7.0
                    else:
                        b.right_recoil = 7.0
                    vol = 0.85 if b.is_human else 0.22
                    mult = b.damage_mult
                    if b.name == "COLT":
                        self.sfx.play("shoot_colt", vol, min_gap_ms=40)
                        self.bullets.append(Bullet(b.x, b.y, ang, 14.0 if is_sup else 12.5, int((125 if is_sup else 95) * mult), 445 if is_sup else b.attack_range, b, is_super=is_sup))
                    elif b.name == "EL PRIMO":
                        self.sfx.play("shoot_primo", vol, min_gap_ms=45)
                        self.bullets.append(Bullet(b.x, b.y, ang + random.uniform(-0.18, 0.18), 11.5, int(130 * mult), b.attack_range, b, is_melee=True))
                else:
                    b.burst_queue.append((delay - 1, ang, is_sup, is_left))

            if not b.is_human:
                self.update_bot_ai(b)

            resolve_wall_collisions(b, self.walls, self.boxes, self.world_w, self.world_h)
            moved = math.hypot(b.x - prev_x, b.y - prev_y)
            if moved > 0.2:
                b.walk_phase += moved * 0.16

        for i in range(len(self.brawlers)):
            for j in range(i + 1, len(self.brawlers)):
                a, c = self.brawlers[i], self.brawlers[j]
                if a.dead or c.dead or a.leap_state or c.leap_state:
                    continue
                dx, dy = c.x - a.x, c.y - a.y
                dist = math.hypot(dx, dy)
                min_d = a.radius + c.radius
                if 0 < dist < min_d:
                    push = (min_d - dist) * 0.5
                    nx, ny = dx / dist, dy / dist
                    a.x -= nx * push
                    a.y -= ny * push
                    c.x += nx * push
                    c.y += ny * push

        for g in self.gems[:]:
            g.update(self.world_w, self.world_h)
            for b in self.brawlers:
                if not b.dead and not b.leap_state and math.hypot(b.x - g.x, b.y - g.y) < b.radius + 15:
                    b.gems += 1
                    self.gems.remove(g)
                    self.sfx.play("gem_pickup", 1.0 if b.is_human else 0.45)
                    self.texts.append(FloatingText(b.x, b.y - 26, "+1 GEM", C_GEM, 16))
                    break

        for cb in self.cubes[:]:
            cb.update(self.world_w, self.world_h)
            for b in self.brawlers:
                if not b.dead and not b.leap_state and math.hypot(b.x - cb.x, b.y - cb.y) < b.radius + 16:
                    b.add_power_cube()
                    self.cubes.remove(cb)
                    self.sfx.play("cube_pickup", 1.0 if b.is_human else 0.35)
                    self.texts.append(FloatingText(b.x, b.y - 28, "+1 POWER CUBE", C_CUBE_GREEN, 16))
                    break

        for bx in self.boxes:
            bx.hit_flash = max(0, bx.hit_flash - 1)

        for proj in self.bullets[:]:
            proj.x += proj.vx
            proj.y += proj.vy
            proj.dist_left -= proj.speed
            if proj.dist_left <= 0 or not (0 <= proj.x <= self.world_w and 0 <= proj.y <= self.world_h):
                self.bullets.remove(proj)
                continue

            hit_obstacle = False
            for w in self.walls[:]:
                if w.rect.collidepoint(proj.x, proj.y):
                    if proj.is_super and w.destructible:
                        self.walls.remove(w)
                        self.spawn_particles(w.rect.centerx, w.rect.centery, C_WALL_CRATE, 12)
                    elif not proj.is_melee:
                        hit_obstacle = True
                        self.spawn_particles(proj.x, proj.y, C_GOLD, 4, 12, 3)
                        break

            if not hit_obstacle:
                for bx in self.boxes[:]:
                    if bx.rect.collidepoint(proj.x, proj.y):
                        self.damage_power_box(bx, proj.damage)
                        if not proj.is_melee:
                            hit_obstacle = True
                        break

            if hit_obstacle:
                self.bullets.remove(proj)
                continue

            for target in self.brawlers:
                if target.dead or target.leap_state or target.team == proj.owner.team or id(target) in proj.hit_ids:
                    continue
                if math.hypot(target.x - proj.x, target.y - proj.y) < target.radius + proj.radius:
                    self.apply_damage(proj.owner, target, proj.damage, is_super=proj.is_super)
                    proj.hit_ids.add(id(target))
                    if not proj.is_melee and proj in self.bullets:
                        self.bullets.remove(proj)
                    break

        for lob in self.lobs[:]:
            lob.progress += lob.speed
            lob.x = lob.sx + (lob.tx - lob.sx) * lob.progress
            lob.y = lob.sy + (lob.ty - lob.sy) * lob.progress
            if lob.progress >= 1.0:
                self.sfx.play("glass_break", 0.9 if lob.owner.is_human else 0.30, min_gap_ms=60)
                self.puddles.append(AcidPuddle(lob.tx, lob.ty, 60, lob.damage, lob.owner))
                self.shockwaves.append(Shockwave(lob.tx, lob.ty, 60, (90, 235, 110)))
                self.spawn_particles(lob.tx, lob.ty, (90, 235, 110), 12, 20, 5)
                self.lobs.remove(lob)

        for pud in self.puddles[:]:
            pud.life -= 1
            if pud.life <= 0:
                self.puddles.remove(pud)
                continue
            for bx in self.boxes[:]:
                if math.hypot(bx.rect.centerx - pud.x, bx.rect.centery - pud.y) < pud.radius + 20:
                    if pud.hit_cooldowns.get(id(bx), 0) <= 0:
                        self.damage_power_box(bx, pud.damage)
                        pud.hit_cooldowns[id(bx)] = 35
            for target in self.brawlers:
                if target.dead or target.leap_state or target.team == pud.owner.team:
                    continue
                if math.hypot(target.x - pud.x, target.y - pud.y) < pud.radius + target.radius:
                    if pud.hit_cooldowns.get(id(target), 0) <= 0:
                        self.apply_damage(pud.owner, target, pud.damage)
                        pud.hit_cooldowns[id(target)] = 35
            for k in list(pud.hit_cooldowns.keys()):
                pud.hit_cooldowns[k] = max(0, pud.hit_cooldowns[k] - 1)

        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)
        for sw in self.shockwaves[:]:
            sw.update()
            if sw.life <= 0:
                self.shockwaves.remove(sw)
        for t in self.texts[:]:
            t.update()
            if t.life <= 0:
                self.texts.remove(t)
        self.kill_feed = [(msg, ttl - 1) for msg, ttl in self.kill_feed if ttl > 1]

        if mode == "SHOWDOWN" and not self.is_2p and self.net_role is None and self.player:
            target_cx = max(0, min(self.world_w - WIDTH, self.player.x - WIDTH // 2))
            target_cy = max(0, min(self.world_h - HEIGHT, self.player.y - HEIGHT // 2))
            self.cam_x += (target_cx - self.cam_x) * 0.18
            self.cam_y += (target_cy - self.cam_y) * 0.18

        # Check Win Conditions
        is_1v1_arena = self.is_2p or (self.net_role == "HOST" and self.online_format == "1V1")
        t1 = "P1" if is_1v1_arena else "BLUE"
        t2 = "P2" if is_1v1_arena else "RED"
        p1_tag = self.player.label if self.player else "PLAYER 1"
        p2_tag = self.player2.label if self.player2 else "PLAYER 2"

        if mode == "GEM_GRAB":
            blue_gems = sum(b.gems for b in self.brawlers if b.team == t1)
            red_gems = sum(b.gems for b in self.brawlers if b.team == t2)
            if blue_gems >= 10 and blue_gems > red_gems:
                if not self.countdown_active or self.countdown_team != t1:
                    self.countdown_active, self.countdown_team, self.countdown_frames, self.last_countdown_sec = True, t1, 15 * FPS, 15
            elif red_gems >= 10 and red_gems > blue_gems:
                if not self.countdown_active or self.countdown_team != t2:
                    self.countdown_active, self.countdown_team, self.countdown_frames, self.last_countdown_sec = True, t2, 15 * FPS, 15
            else:
                self.countdown_active, self.countdown_team = False, None

            if self.countdown_active:
                self.countdown_frames -= 1
                cur_sec = math.ceil(self.countdown_frames / FPS)
                if cur_sec < self.last_countdown_sec and 0 < cur_sec <= 5:
                    self.sfx.play("countdown_tick", 0.85)
                self.last_countdown_sec = cur_sec
                if self.countdown_frames <= 0:
                    if self.net_role == "HOST":
                        if self.online_format == "3V3_COOP":
                            self.finish_2p_match("BLUE TEAM WINS!" if self.countdown_team == "BLUE" else "RED BOT TEAM WINS!")
                        else:
                            self.finish_2p_match(f"{p1_tag} (BLUE) WINS!" if self.countdown_team in ("P1", "BLUE") else f"{p2_tag} (RED) WINS!")
                    elif self.is_2p:
                        self.finish_2p_match(f"{p1_tag} WINS!" if self.countdown_team == "P1" else "PLAYER 2 WINS!")
                    else:
                        self.finish_gem_grab(self.countdown_team)

        elif mode == "BOUNTY":
            s1 = sum(b.bounty_points for b in self.brawlers if b.team == t1)
            s2 = sum(b.bounty_points for b in self.brawlers if b.team == t2)
            if s1 >= self.bounty_target_kills:
                if self.net_role == "HOST":
                    self.finish_2p_match("BLUE TEAM WINS!" if self.online_format == "3V3_COOP" else f"{p1_tag} (BLUE) WINS!")
                elif self.is_2p:
                    self.finish_2p_match(f"{p1_tag} WINS!")
                else:
                    self.finish_bounty("BLUE")
            elif s2 >= self.bounty_target_kills:
                if self.net_role == "HOST":
                    self.finish_2p_match("RED BOT TEAM WINS!" if self.online_format == "3V3_COOP" else f"{p2_tag} (RED) WINS!")
                elif self.is_2p:
                    self.finish_2p_match("PLAYER 2 WINS!")
                else:
                    self.finish_bounty("RED")

        elif mode == "SHOWDOWN":
            if is_1v1_arena:
                if self.player.dead:
                    self.finish_2p_match(f"{p2_tag} WINS!")
                elif self.player2.dead:
                    self.finish_2p_match(f"{p1_tag} WINS!")
            else:
                alive = [b for b in self.brawlers if not b.dead]
                if self.player.dead:
                    self.finish_showdown(len(alive) + 1)
                elif len(alive) == 1 and alive[0] == self.player:
                    self.finish_showdown(1)

        elif mode == "DUEL_1V1":
            if self.player.dead:
                self.finish_2p_match(f"{p2_tag} WINS!")
            elif self.player2.dead:
                self.finish_2p_match(f"{p1_tag} WINS!")

    def damage_power_box(self, box, amount):
        box.hp -= amount
        box.hit_flash = 5
        self.texts.append(FloatingText(box.rect.centerx, box.rect.top - 8, f"-{amount}", C_GOLD, 14))
        if box.hp <= 0 and box in self.boxes:
            self.boxes.remove(box)
            self.sfx.play("box_break", 0.75)
            self.spawn_particles(box.rect.centerx, box.rect.centery, C_BOX_POWER, 14, 24, 5)
            ang = random.uniform(0, math.tau)
            self.cubes.append(PowerCube(box.rect.centerx, box.rect.centery, math.cos(ang) * 2.5, math.sin(ang) * 2.5))

    def update_bot_ai(self, bot):
        bot.ai_timer -= 1
        if bot.ai_timer <= 0:
            bot.ai_strafe_dir *= -1
            bot.ai_timer = random.randint(35, 85)

        mode = self.current_mode
        cx_map, cy_map = self.world_w / 2, self.world_h / 2
        enemies = [e for e in self.brawlers if not e.dead and e.team != bot.team and e.is_visible_to(bot.team, self.bushes, self.brawlers)]
        nearest_enemy = min(enemies, key=lambda e: math.hypot(e.x - bot.x, e.y - bot.y), default=None)
        goal_x, goal_y = cx_map, cy_map

        if mode == "SHOWDOWN":
            dist_center = math.hypot(bot.x - cx_map, bot.y - cy_map)
            nearest_cube = min(self.cubes, key=lambda c: math.hypot(c.x - bot.x, c.y - bot.y), default=None)
            nearest_box = min(self.boxes, key=lambda bx: math.hypot(bx.rect.centerx - bot.x, bx.rect.centery - bot.y), default=None)
            if dist_center > self.safe_radius - 110:
                goal_x, goal_y = cx_map, cy_map
            elif nearest_cube and math.hypot(nearest_cube.x - bot.x, nearest_cube.y - bot.y) < 360:
                goal_x, goal_y = nearest_cube.x, nearest_cube.y
            elif nearest_enemy and math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y) < 420:
                edist = math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y)
                if bot.hp < bot.max_hp * 0.30:
                    ang = math.atan2(bot.y - nearest_enemy.y, bot.x - nearest_enemy.x)
                    goal_x, goal_y = bot.x + math.cos(ang) * 140, bot.y + math.sin(ang) * 140
                elif edist > bot.attack_range * 0.72:
                    goal_x, goal_y = nearest_enemy.x, nearest_enemy.y
                else:
                    ang = math.atan2(nearest_enemy.y - bot.y, nearest_enemy.x - bot.x) + (math.pi / 2) * bot.ai_strafe_dir
                    goal_x, goal_y = bot.x + math.cos(ang) * 90, bot.y + math.sin(ang) * 90
            elif nearest_box and math.hypot(nearest_box.rect.centerx - bot.x, nearest_box.rect.centery - bot.y) < 460:
                goal_x, goal_y = nearest_box.rect.centerx, nearest_box.rect.centery
            else:
                ang = (id(bot) % 10) * 0.62 + pygame.time.get_ticks() * 0.0004
                roam_r = min(340, self.safe_radius * 0.55)
                goal_x, goal_y = cx_map + math.cos(ang) * roam_r, cy_map + math.sin(ang) * roam_r

            if nearest_box and (not nearest_enemy or math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y) > bot.attack_range + 40):
                if math.hypot(nearest_box.rect.centerx - bot.x, nearest_box.rect.centery - bot.y) <= bot.attack_range and bot.ammo >= 1.0:
                    bot.aim_angle = math.atan2(nearest_box.rect.centery - bot.y, nearest_box.rect.centerx - bot.x)
                    bot.fire_primary(self.bullets, self.lobs, self.sfx, (nearest_box.rect.centerx, nearest_box.rect.centery))

        elif mode == "BOUNTY":
            if self.bounty_star_active:
                goal_x, goal_y = cx_map, cy_map
            elif bot.hp < bot.max_hp * 0.32:
                goal_x, goal_y = bot.spawn_x, self.world_h - 110 if bot.team == "BLUE" else 110
            elif nearest_enemy:
                dist = math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y)
                ang = math.atan2(nearest_enemy.y - bot.y, nearest_enemy.x - bot.x)
                if dist > bot.attack_range * 0.72:
                    goal_x, goal_y = nearest_enemy.x, nearest_enemy.y
                else:
                    strafe_ang = ang + (math.pi / 2) * bot.ai_strafe_dir
                    goal_x, goal_y = bot.x + math.cos(strafe_ang) * 85, bot.y + math.sin(strafe_ang) * 85
        else:
            nearest_gem = min(self.gems, key=lambda g: math.hypot(g.x - bot.x, g.y - bot.y), default=None)
            if bot.gems >= 5 or bot.hp < bot.max_hp * 0.35:
                goal_x, goal_y = bot.spawn_x, self.world_h - 120 if bot.team == "BLUE" else 120
            elif nearest_gem and math.hypot(nearest_gem.x - bot.x, nearest_gem.y - bot.y) < 350:
                goal_x, goal_y = nearest_gem.x, nearest_gem.y
            elif nearest_enemy:
                dist = math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y)
                ang = math.atan2(nearest_enemy.y - bot.y, nearest_enemy.x - bot.x)
                if dist > bot.attack_range * 0.72:
                    goal_x, goal_y = nearest_enemy.x, nearest_enemy.y
                else:
                    strafe_ang = ang + (math.pi / 2) * bot.ai_strafe_dir
                    goal_x, goal_y = bot.x + math.cos(strafe_ang) * 85, bot.y + math.sin(strafe_ang) * 85

        dx, dy = goal_x - bot.x, goal_y - bot.y
        dist_g = math.hypot(dx, dy)
        if dist_g > 10:
            bot.x += (dx / dist_g) * (bot.speed * 0.88)
            bot.y += (dy / dist_g) * (bot.speed * 0.88)

        if nearest_enemy:
            edist = math.hypot(nearest_enemy.x - bot.x, nearest_enemy.y - bot.y)
            bot.aim_angle = math.atan2(nearest_enemy.y - bot.y, nearest_enemy.x - bot.x)
            if edist <= bot.attack_range + 25:
                if bot.name == "BARLEY" or not line_blocked_by_wall(bot.x, bot.y, nearest_enemy.x, nearest_enemy.y, self.walls):
                    if bot.super_charge >= 100:
                        bot.fire_super(self.bullets, self.lobs, self.sfx, (nearest_enemy.x, nearest_enemy.y), self.world_w, self.world_h)
                    elif bot.ammo >= 1.0:
                        bot.fire_primary(self.bullets, self.lobs, self.sfx, (nearest_enemy.x, nearest_enemy.y))

    def apply_damage(self, attacker, target, amount, is_super=False):
        if target.invuln_timer > 0 or target.dead:
            return
        target.hp -= amount
        target.combat_timer = 0
        target.reveal_timer = 50
        target.hit_flash = 5

        if attacker:
            attacker.damage_dealt += amount
            if attacker.is_human or target.is_human:
                self.sfx.play("hit", 0.7, min_gap_ms=45)
            if not is_super:
                was_ready = attacker.super_charge >= 100
                attacker.super_charge = min(100, attacker.super_charge + 18)
                if attacker == self.my_brawler and not was_ready and attacker.super_charge >= 100:
                    self.sfx.play("super_ready", 1.0)

        self.texts.append(FloatingText(target.x + random.randint(-12, 12), target.y - 26, f"-{amount}", C_POISON if attacker is None else (C_GOLD if is_super else C_WHITE), 20 if is_super else 16))
        self.spawn_particles(target.x, target.y, target.color, 6, 15, 4)

        if target.hp <= 0:
            target.dead = True
            target.respawn_timer = 150 if (self.is_2p or self.net_role is not None) else 190
            if attacker:
                attacker.kills += 1
                if self.current_mode == "BOUNTY":
                    attacker.bounty_points += 1
                    attacker.stars = min(7, attacker.stars + 1)
            target.stars = 2

            is_human_involved = target.is_human or (attacker and attacker.is_human)
            self.sfx.play("elimination", 1.0 if is_human_involved else 0.40)
            self.spawn_particles(target.x, target.y, target.color, 24, 30, 6)
            self.shockwaves.append(Shockwave(target.x, target.y, 55, target.color))
            if is_human_involved:
                self.trigger_shake(8, 5)

            for _ in range(target.gems):
                ang = random.uniform(0, math.tau)
                self.gems.append(Gem(target.x, target.y, math.cos(ang) * 4.5, math.sin(ang) * 4.5))
            target.gems = 0

            if self.current_mode == "SHOWDOWN":
                for _ in range(max(1, target.cubes // 2 + 1)):
                    ang = random.uniform(0, math.tau)
                    self.cubes.append(PowerCube(target.x, target.y, math.cos(ang) * 4.0, math.sin(ang) * 4.0))

            tag_a = attacker.label if attacker else "TOXIC FOG"
            self.kill_feed.append((f"{tag_a} eliminated {target.label}!", 180))

    def spawn_particles(self, x, y, color, count=10, life=22, radius=4):
        for _ in range(count):
            self.particles.append(Particle(x, y, color, 4.0, life, radius))

    def record_profile_result(self, won, trophy_change, coin_reward):
        self.trophy_delta = trophy_change
        if not self.active_player:
            return
        me = self.my_brawler
        self.active_player["trophies"] = max(0, self.active_player.get("trophies", 0) + trophy_change)
        self.active_player["coins"] = self.active_player.get("coins", 0) + coin_reward
        if won:
            self.active_player["wins"] = self.active_player.get("wins", 0) + 1
        if me:
            self.active_player["kills"] = self.active_player.get("kills", 0) + me.kills
            self.active_player["selected"] = BRAWLER_ROSTER[self.p1_idx]
        self.lb.save()

    def finish_gem_grab(self, winning_team):
        self.state = "GAME_OVER"
        if winning_team == "BLUE":
            self.sfx.play("victory", 1.0)
            self.winner_headline, self.winner_color = "VICTORY!", C_GOLD
            self.record_profile_result(won=True, trophy_change=8, coin_reward=25)
        else:
            self.sfx.play("defeat", 1.0)
            self.winner_headline, self.winner_color = "DEFEAT!", C_RED_TEAM
            self.record_profile_result(won=False, trophy_change=-4, coin_reward=10)

    def finish_bounty(self, winning_team):
        self.state = "GAME_OVER"
        if winning_team == "BLUE":
            self.sfx.play("victory", 1.0)
            self.winner_headline, self.winner_color = "BOUNTY VICTORY!", C_GOLD
            self.record_profile_result(won=True, trophy_change=8, coin_reward=25)
        else:
            self.sfx.play("defeat", 1.0)
            self.winner_headline, self.winner_color = "DEFEAT!", C_RED_TEAM
            self.record_profile_result(won=False, trophy_change=-4, coin_reward=10)

    def finish_showdown(self, rank):
        self.state = "GAME_OVER"
        self.player_rank = rank
        rank_trophies = {1: 10, 2: 8, 3: 6, 4: 4, 5: 2, 6: 0, 7: -2, 8: -3, 9: -5, 10: -6}
        delta = rank_trophies.get(rank, 0)
        coins = max(5, (11 - rank) * 4)
        self.record_profile_result(won=(rank <= 4), trophy_change=delta, coin_reward=coins)
        if rank <= 4:
            self.sfx.play("victory", 1.0)
            self.winner_headline, self.winner_color = f"RANK #{rank}!", C_GOLD
        else:
            self.sfx.play("defeat", 1.0)
            self.winner_headline, self.winner_color = f"RANK #{rank}", C_RED_TEAM

    def finish_2p_match(self, headline):
        self.state = "GAME_OVER"
        self.sfx.play("victory", 1.0)
        self.winner_headline = headline

        if self.net_role == "HOST":
            if self.online_format == "3V3_COOP":
                host_won = client_won = "BLUE" in headline
            else:
                host_won = (self.player and self.player.label in headline) or ("BLUE" in headline and "BOT" not in headline)
                client_won = not host_won

            self.winner_color = C_GOLD if host_won else C_RED_TEAM
            self.record_profile_result(won=host_won, trophy_change=5 if host_won else -2, coin_reward=20 if host_won else 8)

            # Update and persist friend's stats on the Host Leaderboard too
            friend_name = self.remote_player_name or (self.player2.label if self.player2 else "FRIEND")
            friend_kills = self.player2.kills if self.player2 else 0
            friend_brawler = self.player2.name if self.player2 else self.remote_brawler_name
            self.lb.apply_match_stats(
                friend_name,
                trophy_change=5 if client_won else -2,
                coin_reward=20 if client_won else 8,
                won=client_won,
                kills=friend_kills,
                brawler_name=friend_brawler,
            )
            return

        p1_won = (self.player and self.player.label in headline) or ("PLAYER 1" in headline) or ("BLUE" in headline)
        self.winner_color = C_BLUE_TEAM if p1_won else C_RED_TEAM
        self.record_profile_result(won=p1_won, trophy_change=5 if p1_won else -2, coin_reward=20 if p1_won else 8)

    # ------------------------------------------
    # INPUT HANDLING
    # ------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if hasattr(event, "pos"):
                event = pygame.event.Event(event.type, {**event.dict, "pos": self.to_game_pos(event.pos)})

            if event.type == pygame.QUIT:
                self.net.close()
                return False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m and self.state not in ("NAME_ENTRY", "ONLINE_JOIN"):
                self.sfx.toggle_mute()

            if self.state == "NAME_ENTRY":
                self.handle_name_entry_events(event)
            elif self.state == "LOBBY":
                self.handle_lobby_events(event)
            elif self.state == "LEADERBOARD":
                self.handle_leaderboard_events(event)
            elif self.state == "SETUP_2P":
                self.handle_setup_2p_events(event)
            elif self.state == "ONLINE_HOST":
                self.handle_online_host_events(event)
            elif self.state == "ONLINE_JOIN":
                self.handle_online_join_events(event)
            elif self.state == "PLAYING":
                self.handle_match_events(event)
            elif self.state == "GAME_OVER":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_continue.collidepoint(event.pos):
                        self.sfx.play("ui_click")
                        self.return_from_game_over()
                    elif self.btn_go_lb.collidepoint(event.pos):
                        self.sfx.play("ui_click")
                        self.state = "LEADERBOARD"
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.sfx.play("ui_click")
                    self.return_from_game_over()

        return True

    def handle_name_entry_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.submit_player_name()
            elif event.key == pygame.K_BACKSPACE:
                self.name_input = self.name_input[:-1]
            elif event.unicode and event.unicode.isprintable() and len(self.name_input) < 16:
                self.name_input += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_name_submit.collidepoint(event.pos):
                self.submit_player_name()
            for rect, p_name in self.quick_profile_rects:
                if rect.collidepoint(event.pos):
                    self.submit_player_name(p_name)

    def handle_leaderboard_events(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_l):
            self.sfx.play("ui_click")
            self.state = "LOBBY"
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_lb_back.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.state = "LOBBY"

    def return_from_game_over(self):
        if self.net_role == "HOST":
            self.state = "ONLINE_HOST"
        elif self.net_role == "CLIENT":
            self.state = "ONLINE_JOIN"
        elif self.is_2p:
            self.state = "SETUP_2P"
        else:
            self.state = "LOBBY"

    def handle_lobby_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.cycle_p1(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.cycle_p1(1)
            elif event.key == pygame.K_TAB:
                self.cycle_solo_mode(1)
            elif event.key == pygame.K_l:
                self.sfx.play("ui_click")
                self.state = "LEADERBOARD"
            elif event.key == pygame.K_n:
                self.sfx.play("ui_click")
                self.state = "NAME_ENTRY"
            elif event.key == pygame.K_2:
                self.open_2p_setup()
            elif event.key == pygame.K_h:
                self.open_online_host()
            elif event.key == pygame.K_j:
                self.open_online_join()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.begin_1p_matchmaking()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_switch_player.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.state = "NAME_ENTRY"
            elif self.btn_leaderboards.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.state = "LEADERBOARD"
            elif self.btn_prev.collidepoint(event.pos):
                self.cycle_p1(-1)
            elif self.btn_next.collidepoint(event.pos):
                self.cycle_p1(1)
            elif self.btn_mode_prev.collidepoint(event.pos):
                self.cycle_solo_mode(-1)
            elif self.btn_mode_next.collidepoint(event.pos) or self.event_card_rect.collidepoint(event.pos):
                self.cycle_solo_mode(1)
            elif self.btn_play.collidepoint(event.pos):
                self.begin_1p_matchmaking()
            elif self.btn_2p_lobby.collidepoint(event.pos):
                self.open_2p_setup()
            elif self.btn_host_online.collidepoint(event.pos):
                self.open_online_host()
            elif self.btn_join_online.collidepoint(event.pos):
                self.open_online_join()

    def handle_setup_2p_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.sfx.play("ui_click")
                self.is_2p = False
                self.state = "LOBBY"
            elif event.key == pygame.K_a:
                self.cycle_p1(-1)
            elif event.key == pygame.K_d:
                self.cycle_p1(1)
            elif event.key == pygame.K_LEFT:
                self.cycle_p2(-1)
            elif event.key == pygame.K_RIGHT:
                self.cycle_p2(1)
            elif event.key in (pygame.K_TAB, pygame.K_UP, pygame.K_DOWN):
                self.cycle_2p_mode(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.sfx.play("play_start")
                self.start_match()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_2p_back.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.is_2p = False
                self.state = "LOBBY"
            elif self.btn_2p_p1_prev.collidepoint(event.pos):
                self.cycle_p1(-1)
            elif self.btn_2p_p1_next.collidepoint(event.pos):
                self.cycle_p1(1)
            elif self.btn_2p_p2_prev.collidepoint(event.pos):
                self.cycle_p2(-1)
            elif self.btn_2p_p2_next.collidepoint(event.pos):
                self.cycle_p2(1)
            elif self.btn_2p_map_prev.collidepoint(event.pos):
                self.cycle_2p_mode(-1)
            elif self.btn_2p_map_next.collidepoint(event.pos) or self.rect_2p_map_card.collidepoint(event.pos):
                self.cycle_2p_mode(1)
            elif self.btn_2p_start.collidepoint(event.pos):
                self.sfx.play("play_start")
                self.start_match()

    def handle_online_host_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.sfx.play("ui_click")
                self.net.close()
                self.net_role = None
                self.state = "LOBBY"
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.cycle_p1(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.cycle_p1(1)
            elif event.key == pygame.K_TAB:
                self.cycle_online_mode(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.net.connected:
                self.launch_online_match_as_host()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_on_back.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.net.close()
                self.net_role = None
                self.state = "LOBBY"
            elif self.btn_on_p1_prev.collidepoint(event.pos):
                self.cycle_p1(-1)
            elif self.btn_on_p1_next.collidepoint(event.pos):
                self.cycle_p1(1)
            elif self.btn_on_map_prev.collidepoint(event.pos):
                self.cycle_online_mode(-1)
            elif self.btn_on_map_next.collidepoint(event.pos) or self.rect_on_map_card.collidepoint(event.pos):
                self.cycle_online_mode(1)
            elif self.btn_on_start.collidepoint(event.pos) and self.net.connected:
                self.launch_online_match_as_host()

    def handle_online_join_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.sfx.play("ui_click")
                self.net.close()
                self.net_role = None
                self.state = "LOBBY"
            elif event.key == pygame.K_LEFT:
                self.cycle_p1(-1)
            elif event.key == pygame.K_RIGHT:
                self.cycle_p1(1)
            elif not self.net.connected:
                if event.key == pygame.K_BACKSPACE:
                    self.ip_input = self.ip_input[:-1]
                elif event.key == pygame.K_RETURN:
                    self.trigger_client_connect()
                elif event.unicode and (event.unicode.isdigit() or event.unicode == ".") and len(self.ip_input) < 22:
                    self.ip_input += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_join_back.collidepoint(event.pos):
                self.sfx.play("ui_click")
                self.net.close()
                self.net_role = None
                self.state = "LOBBY"
            elif self.btn_join_b_prev.collidepoint(event.pos):
                self.cycle_p1(-1)
            elif self.btn_join_b_next.collidepoint(event.pos):
                self.cycle_p1(1)
            elif not self.net.connected and self.btn_join_connect.collidepoint(event.pos):
                self.trigger_client_connect()

    def handle_match_events(self, event):
        if event.type == pygame.MOUSEMOTION and not self.is_2p:
            self.aim_mode = "MOUSE"
            self.auto_aim_target = None

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.sfx.play("ui_click")
            self.return_from_game_over()
            return

        if self.match_start_buffer > 0 or self.net_role == "CLIENT":
            return

        if self.player and not self.player.dead and not self.player.leap_state:
            if event.type == pygame.MOUSEBUTTONDOWN and not self.is_2p:
                self.aim_mode = "MOUSE"
                wx, wy = (event.pos[0] / self.view_zoom) + self.cam_x, (event.pos[1] / self.view_zoom) + self.cam_y
                if event.button == 1:
                    self.player.fire_primary(self.bullets, self.lobs, self.sfx, (wx, wy))
                elif event.button == 3:
                    self.player.fire_super(self.bullets, self.lobs, self.sfx, (wx, wy), self.world_w, self.world_h)
                    self.trigger_shake(7, 4)
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_o, pygame.K_0, pygame.K_KP0):
                    self.aim_mode = "AUTO"
                    aim_pt = self.get_target_coords(self.find_auto_aim_target(self.player))
                    if aim_pt:
                        self.player.aim_angle = math.atan2(aim_pt[1] - self.player.y, aim_pt[0] - self.player.x)
                    elif math.hypot(self.player.vx, self.player.vy) > 0.4:
                        self.player.aim_angle = math.atan2(self.player.vy, self.player.vx)
                    self.player.fire_primary(self.bullets, self.lobs, self.sfx, aim_pt)
                elif event.key in (pygame.K_SPACE, pygame.K_p):
                    if self.aim_mode == "AUTO":
                        aim_pt = self.get_target_coords(self.find_auto_aim_target(self.player))
                    else:
                        mx, my = self.mouse_pos()
                        aim_pt = ((mx / self.view_zoom) + self.cam_x, (my / self.view_zoom) + self.cam_y)
                    self.player.fire_super(self.bullets, self.lobs, self.sfx, aim_pt, self.world_w, self.world_h)
                    self.trigger_shake(7, 4)

        if self.is_2p and self.player2 and not self.player2.dead and not self.player2.leap_state and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                aim_pt2 = self.get_target_coords(self.find_auto_aim_target(self.player2))
                if aim_pt2:
                    self.player2.aim_angle = math.atan2(aim_pt2[1] - self.player2.y, aim_pt2[0] - self.player2.x)
                elif math.hypot(self.player2.vx, self.player2.vy) > 0.4:
                    self.player2.aim_angle = math.atan2(self.player2.vy, self.player2.vx)
                self.player2.fire_primary(self.bullets, self.lobs, self.sfx, aim_pt2)
            elif event.key in (pygame.K_RSHIFT, pygame.K_LSHIFT):
                aim_pt2 = self.get_target_coords(self.find_auto_aim_target(self.player2))
                if aim_pt2:
                    self.player2.aim_angle = math.atan2(aim_pt2[1] - self.player2.y, aim_pt2[0] - self.player2.x)
                self.player2.fire_super(self.bullets, self.lobs, self.sfx, aim_pt2, self.world_w, self.world_h)
                self.trigger_shake(7, 4)

    def cycle_p1(self, step):
        self.sfx.play("ui_click")
        self.p1_idx = (self.p1_idx + step) % len(BRAWLER_ROSTER)
        if self.active_player:
            self.active_player["selected"] = BRAWLER_ROSTER[self.p1_idx]
            self.lb.save()

    def cycle_p2(self, step):
        self.sfx.play("ui_click")
        self.p2_idx = (self.p2_idx + step) % len(BRAWLER_ROSTER)
        if self.active_player:
            self.active_player["selected_p2"] = BRAWLER_ROSTER[self.p2_idx]
            self.lb.save()

    def cycle_solo_mode(self, step):
        self.sfx.play("ui_click")
        self.solo_mode_idx = (self.solo_mode_idx + step) % len(SOLO_P_MODES)

    def cycle_2p_mode(self, step):
        self.sfx.play("ui_click")
        self.two_p_mode_idx = (self.two_p_mode_idx + step) % len(TWO_P_MODES)

    def cycle_online_mode(self, step):
        self.sfx.play("ui_click")
        self.online_mode_idx = (self.online_mode_idx + step) % len(ONLINE_MODES)

    def open_2p_setup(self):
        self.sfx.play("ui_click")
        self.net.close()
        self.net_role = None
        self.is_2p = True
        self.state = "SETUP_2P"

    def open_online_host(self):
        self.sfx.play("ui_click")
        self.is_2p = False
        self.net_role = "HOST"
        self.remote_ready = False
        self.local_ip = get_local_ip()
        self.net.start_host(NET_PORT)
        self.state = "ONLINE_HOST"

    def open_online_join(self):
        self.sfx.play("ui_click")
        self.is_2p = False
        self.net.close()
        self.net_role = "CLIENT"
        self.net.status_msg = "Enter Host laptop IP address and click CONNECT"
        self.state = "ONLINE_JOIN"

    def trigger_client_connect(self):
        self.sfx.play("ui_click")
        self.lb.data["last_ip"] = self.ip_input.strip()
        self.lb.save()
        self.net.connect_client(self.ip_input.strip(), NET_PORT)

    def launch_online_match_as_host(self):
        self.sfx.play("play_start")
        self.net.send({
            "t": "start",
            "mode_idx": self.online_mode_idx,
            "host_brawler": BRAWLER_ROSTER[self.p1_idx],
            "host_name": self.active_player["name"] if self.active_player else "HOST",
            "client_brawler": self.remote_brawler_name,
        })
        self.start_match()

    def begin_1p_matchmaking(self):
        self.sfx.play("play_start")
        self.net.close()
        self.net_role = None
        self.is_2p = False
        self.state = "MATCHMAKING"
        self.mm_timer = 65

    # ------------------------------------------
    # RENDERING
    # ------------------------------------------
    def draw_button(self, rect, text, bg_color, border_color, text_color=C_WHITE, font=None):
        font = font or self.font_md
        pygame.draw.rect(self.screen, (12, 16, 28), rect.move(0, 5), border_radius=12)
        pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
        pygame.draw.rect(self.screen, border_color, rect, 3, border_radius=12)
        lbl = font.render(text, True, text_color)
        self.screen.blit(lbl, lbl.get_rect(center=rect.center))

    def draw_lobby_bg(self):
        self.screen.fill(C_LOBBY_BG1)
        offset = int(self.bg_scroll)
        for i in range(-HEIGHT, WIDTH + HEIGHT, 80):
            pygame.draw.line(self.screen, C_LOBBY_BG2, (i + offset, 0), (i - HEIGHT + offset, HEIGHT), 28)

    def draw_name_entry(self):
        self.draw_lobby_bg()
        ticks = pygame.time.get_ticks()

        card = pygame.Rect(WIDTH // 2 - 350, 110, 700, 540)
        pygame.draw.rect(self.screen, C_PANEL, card, border_radius=20)
        pygame.draw.rect(self.screen, C_GOLD, card, 3, border_radius=20)

        title = self.font_xl.render("BRAWL ARENA", True, C_GOLD)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 175)))

        sub = self.font_md.render("ENTER YOUR PLAYER NAME", True, C_WHITE)
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 232)))

        hint = self.font_xs.render("New names get a unique Leaderboard ID • Existing names load your saved ID!", True, (175, 215, 255))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 266)))

        inp_box = pygame.Rect(card.x + 65, 298, card.width - 130, 68)
        pygame.draw.rect(self.screen, (10, 18, 42), inp_box, border_radius=14)
        pygame.draw.rect(self.screen, C_BLUE_TEAM, inp_box, 3, border_radius=14)

        cursor = "_" if (ticks // 450) % 2 == 0 else ""
        name_surf = self.font_lg.render(self.name_input + cursor, True, C_WHITE)
        self.screen.blit(name_surf, (inp_box.x + 22, inp_box.y + 10))

        norm = " ".join(self.name_input.strip().split()).lower()
        matched_player = next((p for p in self.lb.data["players"] if p["name"].strip().lower() == norm), None)
        if matched_player:
            match_txt = f"EXISTING PROFILE FOUND: {matched_player['id']}  ({matched_player['trophies']} Trophies)"
            match_col = (85, 240, 145)
        elif norm:
            match_txt = f"NEW PLAYER ID WILL BE CREATED: ID-{self.lb.data['next_id']:03d}"
            match_col = C_GOLD
        else:
            match_txt = self.login_feedback or "Type a name above and press ENTER"
            match_col = (200, 215, 245)

        m_surf = self.font_xs.render(match_txt, True, match_col)
        self.screen.blit(m_surf, m_surf.get_rect(center=(WIDTH // 2, 386)))

        self.btn_name_submit = pygame.Rect(card.x + 140, 412, card.width - 280, 68)
        self.draw_button(self.btn_name_submit, "ENTER ARENA [ENTER]", C_GOLD, C_WHITE, C_BLACK, self.font_md)

        self.quick_profile_rects = []
        ranked = self.lb.get_ranked_players()[:4]
        if ranked:
            q_lbl = self.font_xs.render("OR CLICK AN EXISTING LEADERBOARD PROFILE:", True, (185, 205, 240))
            self.screen.blit(q_lbl, q_lbl.get_rect(center=(WIDTH // 2, 512)))
            pill_w = 148
            gap = 12
            total_w = len(ranked) * pill_w + (len(ranked) - 1) * gap
            start_x = WIDTH // 2 - total_w // 2
            for idx, p in enumerate(ranked):
                pr = pygame.Rect(start_x + idx * (pill_w + gap), 535, pill_w, 72)
                pygame.draw.rect(self.screen, (28, 52, 112), pr, border_radius=12)
                pygame.draw.rect(self.screen, (95, 165, 255), pr, 2, border_radius=12)
                self.screen.blit(self.font_xs.render(p["id"], True, C_GOLD), (pr.x + 12, pr.y + 8))
                self.screen.blit(self.font_sm.render(p["name"][:10], True, C_WHITE), (pr.x + 12, pr.y + 26))
                self.screen.blit(self.font_xs.render(f"🏆 {p['trophies']}", True, (150, 240, 180)), (pr.x + 12, pr.y + 48))
                self.quick_profile_rects.append((pr, p["name"]))

    def draw_leaderboard(self):
        self.draw_lobby_bg()
        pygame.draw.rect(self.screen, C_PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(self.screen, (60, 110, 210), (0, 66), (WIDTH, 66), 3)

        self.btn_lb_back = pygame.Rect(20, 12, 145, 44)
        self.draw_button(self.btn_lb_back, "< LOBBY", (42, 74, 150), C_WHITE, C_WHITE, self.font_sm)

        title = self.font_lg.render("GLOBAL ARENA LEADERBOARDS", True, C_GOLD)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))

        board = pygame.Rect(70, 88, WIDTH - 140, HEIGHT - 118)
        pygame.draw.rect(self.screen, C_PANEL, board, border_radius=18)
        pygame.draw.rect(self.screen, (75, 130, 235), board, 3, border_radius=18)

        hy = board.y + 18
        cols = [
            (board.x + 28, "RANK"),
            (board.x + 115, "PLAYER ID"),
            (board.x + 250, "PLAYER NAME"),
            (board.x + 510, "MAIN BRAWLER"),
            (board.x + 710, "TROPHIES"),
            (board.x + 845, "WINS"),
            (board.x + 930, "KILLS"),
        ]
        for cx, label in cols:
            self.screen.blit(self.font_xs.render(label, True, C_GOLD), (cx, hy))
        pygame.draw.line(self.screen, (55, 95, 185), (board.x + 20, hy + 28), (board.right - 20, hy + 28), 2)

        ranked = self.lb.get_ranked_players()
        active_id = self.active_player["id"] if self.active_player else ""

        for idx, p in enumerate(ranked[:10]):
            ry = board.y + 58 + idx * 54
            row_rect = pygame.Rect(board.x + 18, ry, board.width - 36, 46)
            is_me = p["id"] == active_id

            if is_me:
                pygame.draw.rect(self.screen, (36, 92, 185), row_rect, border_radius=10)
                pygame.draw.rect(self.screen, C_GOLD, row_rect, 2, border_radius=10)
            else:
                pygame.draw.rect(self.screen, (22, 42, 92) if idx % 2 == 0 else (26, 48, 104), row_rect, border_radius=10)

            rank_num = idx + 1
            rank_col = C_GOLD if rank_num == 1 else ((215, 225, 240) if rank_num == 2 else ((225, 155, 95) if rank_num == 3 else C_WHITE))
            self.screen.blit(self.font_sm.render(f"#{rank_num}", True, rank_col), (board.x + 30, ry + 10))
            self.screen.blit(self.font_sm.render(p["id"], True, (140, 225, 255)), (board.x + 115, ry + 10))

            disp_name = f"{p['name']} (YOU)" if is_me else p["name"]
            self.screen.blit(self.font_sm.render(disp_name, True, C_WHITE), (board.x + 250, ry + 10))

            fav = p.get("selected", "SHELLY")
            self.screen.blit(self.font_xs.render(fav, True, BRAWLER_STATS[fav]["accent"]), (board.x + 510, ry + 13))
            self.screen.blit(self.font_sm.render(str(p.get("trophies", 0)), True, C_GOLD), (board.x + 715, ry + 10))
            self.screen.blit(self.font_sm.render(str(p.get("wins", 0)), True, (85, 240, 145)), (board.x + 850, ry + 10))
            self.screen.blit(self.font_sm.render(str(p.get("kills", 0)), True, (255, 165, 120)), (board.x + 935, ry + 10))

    def draw_lobby(self):
        self.draw_lobby_bg()

        pygame.draw.rect(self.screen, C_PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(self.screen, (60, 110, 210), (0, 66), (WIDTH, 66), 3)

        p_name = self.active_player["name"] if self.active_player else "PLAYER"
        p_id = self.active_player["id"] if self.active_player else "ID-001"
        p_trophies = self.active_player["trophies"] if self.active_player else 120
        p_coins = self.active_player["coins"] if self.active_player else 450
        p_rank = self.lb.get_rank_of(p_id)

        pygame.draw.rect(self.screen, (30, 58, 120), (16, 12, 235, 44), border_radius=10)
        self.screen.blit(self.font_xs.render(f"{p_name} [{p_id}]", True, C_WHITE), (28, 15))
        self.screen.blit(self.font_xs.render(f"RANK #{p_rank} • 🏆 {p_trophies}", True, C_GOLD), (28, 34))

        self.btn_switch_player = pygame.Rect(258, 12, 108, 44)
        self.draw_button(self.btn_switch_player, "SWITCH [N]", (42, 82, 168), C_WHITE, C_WHITE, self.font_xs)

        title = self.font_lg.render("BRAWL ARENA", True, C_WHITE)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2 - 20, 34)))

        self.btn_leaderboards = pygame.Rect(WIDTH - 455, 12, 175, 44)
        self.draw_button(self.btn_leaderboards, "LEADERBOARDS [L]", (185, 115, 22), C_GOLD, C_WHITE, self.font_xs)

        sfx_status = "MUTE [M]" if self.sfx.muted else "SFX [M]"
        sfx_col = C_RED_TEAM if self.sfx.muted else (80, 225, 130)
        pygame.draw.rect(self.screen, (30, 58, 120), (WIDTH - 272, 12, 95, 44), border_radius=10)
        self.screen.blit(self.font_xs.render(sfx_status, True, sfx_col), (WIDTH - 255, 24))

        pygame.draw.rect(self.screen, (30, 58, 120), (WIDTH - 170, 12, 154, 44), border_radius=10)
        self.screen.blit(self.font_sm.render(f"COINS: {p_coins}", True, (255, 225, 90)), (WIDTH - 156, 22))

        ticks = pygame.time.get_ticks()
        bob = math.sin(ticks * 0.005) * 4
        sway_angle = math.pi / 2 + math.sin(ticks * 0.0025) * 0.25

        b_name = BRAWLER_ROSTER[self.p1_idx]
        cfg = BRAWLER_STATS[b_name]
        cx, cy = WIDTH // 2, HEIGHT // 2 - 52

        pygame.draw.ellipse(self.screen, (15, 28, 62), (cx - 135, cy + 68, 270, 60))
        pygame.draw.ellipse(self.screen, (75, 165, 255), (cx - 122, cy + 74, 244, 46), 4)
        draw_character_model(self.screen, b_name, cx, cy + 16, sway_angle, scale=3.0, walk_phase=ticks * 0.004, z_height=bob)

        self.screen.blit(self.font_lg.render(b_name, True, C_WHITE), self.font_lg.render(b_name, True, C_WHITE).get_rect(center=(cx, cy - 140)))
        self.screen.blit(self.font_sm.render(cfg["role"], True, C_GOLD), self.font_sm.render(cfg["role"], True, C_GOLD).get_rect(center=(cx, cy - 106)))

        self.btn_prev = pygame.Rect(cx - 270, cy - 25, 64, 64)
        self.btn_next = pygame.Rect(cx + 206, cy - 25, 64, 64)
        self.draw_button(self.btn_prev, "<", (42, 92, 196), C_WHITE, C_WHITE, self.font_lg)
        self.draw_button(self.btn_next, ">", (42, 92, 196), C_WHITE, C_WHITE, self.font_lg)

        card = pygame.Rect(25, HEIGHT - 245, 445, 215)
        pygame.draw.rect(self.screen, C_PANEL, card, border_radius=14)
        pygame.draw.rect(self.screen, (70, 120, 220), card, 2, border_radius=14)

        for idx, s_label in enumerate(["HEALTH", "OFFENSE", "UTILITY"]):
            sy = card.top + 16 + idx * 27
            self.screen.blit(self.font_xs.render(s_label, True, C_WHITE), (card.left + 18, sy))
            val = cfg["stats_bars"][idx]
            for bar_i in range(5):
                bx = card.left + 112 + bar_i * 34
                pygame.draw.rect(self.screen, C_GOLD if bar_i < val else (45, 62, 105), (bx, sy + 2, 28, 14), border_radius=4)

        self.screen.blit(self.font_xs.render(cfg["desc"], True, (200, 220, 255)), (card.left + 18, card.top + 106))
        self.screen.blit(self.font_xs.render(cfg["super_desc"], True, C_GOLD), (card.left + 18, card.top + 132))
        self.screen.blit(self.font_xs.render("1P: WASD Move | O/0 Auto-Aim | Mouse Aim | Space Super", True, (150, 240, 180)), (card.left + 18, card.top + 160))
        self.screen.blit(self.font_xs.render("2-Laptop LAN/IP: Click HOST ONLINE [H] or JOIN ONLINE [J]", True, (115, 235, 230)), (card.left + 18, card.top + 184))

        m_cfg = SOLO_P_MODES[self.solo_mode_idx]
        self.btn_mode_prev = pygame.Rect(485, HEIGHT - 245, 42, 74)
        self.event_card_rect = pygame.Rect(532, HEIGHT - 245, 306, 74)
        self.btn_mode_next = pygame.Rect(843, HEIGHT - 245, 42, 74)

        self.draw_button(self.btn_mode_prev, "<", (35, 58, 125), C_WHITE, C_WHITE, self.font_md)
        pygame.draw.rect(self.screen, m_cfg["color"], self.event_card_rect, border_radius=14)
        pygame.draw.rect(self.screen, m_cfg["border"], self.event_card_rect, 3, border_radius=14)
        self.screen.blit(self.font_xs.render(m_cfg["tag"], True, (240, 240, 255)), (self.event_card_rect.x + 14, self.event_card_rect.y + 10))
        self.screen.blit(self.font_md.render(m_cfg["name"], True, C_WHITE), (self.event_card_rect.x + 14, self.event_card_rect.y + 32))
        self.draw_button(self.btn_mode_next, ">", (35, 58, 125), C_WHITE, C_WHITE, self.font_md)

        self.btn_play = pygame.Rect(900, HEIGHT - 245, 215, 74)
        self.draw_button(self.btn_play, "PLAY (1P)", C_GOLD, C_WHITE, C_BLACK, self.font_md)

        self.btn_host_online = pygame.Rect(485, HEIGHT - 160, 310, 62)
        self.draw_button(self.btn_host_online, "HOST ONLINE [H]", C_ONLINE_TEAL, (140, 255, 240), C_WHITE, self.font_sm)

        self.btn_join_online = pygame.Rect(805, HEIGHT - 160, 310, 62)
        self.draw_button(self.btn_join_online, "JOIN ONLINE [J]", (42, 118, 212), (140, 215, 255), C_WHITE, self.font_sm)

        self.btn_2p_lobby = pygame.Rect(485, HEIGHT - 88, 630, 58)
        self.draw_button(self.btn_2p_lobby, "2 PLAYER (1v1) SAME-KEYBOARD MODE [2]", (196, 54, 62), (255, 200, 95), C_WHITE, self.font_sm)

    def draw_setup_2p(self):
        self.draw_lobby_bg()
        pygame.draw.rect(self.screen, C_PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(self.screen, (60, 110, 210), (0, 66), (WIDTH, 66), 3)

        self.btn_2p_back = pygame.Rect(20, 12, 145, 44)
        self.draw_button(self.btn_2p_back, "< LOBBY", (42, 74, 150), C_WHITE, C_WHITE, self.font_sm)

        title = self.font_lg.render("2-PLAYER (SAME KEYBOARD) SETUP", True, C_GOLD)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))

        ticks = pygame.time.get_ticks()
        bob = math.sin(ticks * 0.005) * 4
        sway_angle = math.pi / 2 + math.sin(ticks * 0.0025) * 0.25

        p1_name = BRAWLER_ROSTER[self.p1_idx]
        p1_cfg = BRAWLER_STATS[p1_name]
        c1x, cy = 285, 285
        p1_box = pygame.Rect(45, 84, 480, 390)
        pygame.draw.rect(self.screen, (14, 32, 78), p1_box, border_radius=16)
        pygame.draw.rect(self.screen, C_BLUE_TEAM, p1_box, 3, border_radius=16)

        p1_hdr = f"{self.active_player['name'].upper()} (BLUE)" if self.active_player else "PLAYER 1 (BLUE)"
        self.screen.blit(self.font_sm.render(p1_hdr, True, C_BLUE_TEAM), self.font_sm.render(p1_hdr, True, C_BLUE_TEAM).get_rect(center=(c1x, 112)))
        self.screen.blit(self.font_lg.render(p1_name, True, C_WHITE), self.font_lg.render(p1_name, True, C_WHITE).get_rect(center=(c1x, 148)))
        self.screen.blit(self.font_xs.render(p1_cfg["role"], True, C_GOLD), self.font_xs.render(p1_cfg["role"], True, C_GOLD).get_rect(center=(c1x, 178)))
        draw_character_model(self.screen, p1_name, c1x, cy + 12, sway_angle, scale=2.7, walk_phase=ticks * 0.004, z_height=bob)

        self.btn_2p_p1_prev = pygame.Rect(c1x - 205, cy - 22, 54, 54)
        self.btn_2p_p1_next = pygame.Rect(c1x + 151, cy - 22, 54, 54)
        self.draw_button(self.btn_2p_p1_prev, "<", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)
        self.draw_button(self.btn_2p_p1_next, ">", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)

        p1_ctrl = self.font_xs.render("Select: [A/D]  |  Move: [WASD]  |  Attack: [O/0]  |  Super: [SPACE]", True, (185, 220, 255))
        self.screen.blit(p1_ctrl, p1_ctrl.get_rect(center=(c1x, 444)))
        self.screen.blit(self.font_xl.render("VS", True, C_GOLD), self.font_xl.render("VS", True, C_GOLD).get_rect(center=(WIDTH // 2, 275)))

        p2_name = BRAWLER_ROSTER[self.p2_idx]
        p2_cfg = BRAWLER_STATS[p2_name]
        c2x = 855
        p2_box = pygame.Rect(615, 84, 480, 390)
        pygame.draw.rect(self.screen, (52, 18, 36), p2_box, border_radius=16)
        pygame.draw.rect(self.screen, C_RED_TEAM, p2_box, 3, border_radius=16)

        self.screen.blit(self.font_sm.render("PLAYER 2 (RED)", True, C_RED_TEAM), self.font_sm.render("PLAYER 2 (RED)", True, C_RED_TEAM).get_rect(center=(c2x, 112)))
        self.screen.blit(self.font_lg.render(p2_name, True, C_WHITE), self.font_lg.render(p2_name, True, C_WHITE).get_rect(center=(c2x, 148)))
        self.screen.blit(self.font_xs.render(p2_cfg["role"], True, C_GOLD), self.font_xs.render(p2_cfg["role"], True, C_GOLD).get_rect(center=(c2x, 178)))
        draw_character_model(self.screen, p2_name, c2x, cy + 12, sway_angle, scale=2.7, walk_phase=ticks * 0.004, z_height=bob)

        self.btn_2p_p2_prev = pygame.Rect(c2x - 205, cy - 22, 54, 54)
        self.btn_2p_p2_next = pygame.Rect(c2x + 151, cy - 22, 54, 54)
        self.draw_button(self.btn_2p_p2_prev, "<", (185, 48, 48), C_WHITE, C_WHITE, self.font_md)
        self.draw_button(self.btn_2p_p2_next, ">", (185, 48, 48), C_WHITE, C_WHITE, self.font_md)

        p2_ctrl = self.font_xs.render("Select: [←/→]  |  Move: [ARROWS]  |  Attack: [ENTER]  |  Super: [SHIFT]", True, (255, 200, 200))
        self.screen.blit(p2_ctrl, p2_ctrl.get_rect(center=(c2x, 444)))

        selector_frame = pygame.Rect(45, 495, 735, 230)
        pygame.draw.rect(self.screen, C_PANEL, selector_frame, border_radius=16)
        pygame.draw.rect(self.screen, (70, 120, 220), selector_frame, 2, border_radius=16)
        self.screen.blit(self.font_sm.render("SELECT MODE & MAP  (Click < / > or Press TAB)", True, C_GOLD), (68, 512))

        m2 = TWO_P_MODES[self.two_p_mode_idx]
        self.btn_2p_map_prev = pygame.Rect(68, 552, 56, 148)
        self.rect_2p_map_card = pygame.Rect(136, 552, 552, 148)
        self.btn_2p_map_next = pygame.Rect(700, 552, 56, 148)

        self.draw_button(self.btn_2p_map_prev, "<", (35, 58, 125), C_WHITE, C_WHITE, self.font_lg)
        pygame.draw.rect(self.screen, m2["color"], self.rect_2p_map_card, border_radius=14)
        pygame.draw.rect(self.screen, m2["border"], self.rect_2p_map_card, 3, border_radius=14)
        self.screen.blit(self.font_xs.render(m2["tag"], True, (240, 245, 255)), (self.rect_2p_map_card.x + 20, self.rect_2p_map_card.y + 16))
        self.screen.blit(self.font_md.render(m2["name"], True, C_WHITE), (self.rect_2p_map_card.x + 20, self.rect_2p_map_card.y + 42))
        self.screen.blit(self.font_xs.render(m2["desc"], True, (235, 240, 255)), (self.rect_2p_map_card.x + 20, self.rect_2p_map_card.y + 82))
        self.screen.blit(self.font_xs.render("VIEW: Elevated Full-Stadium Camera so both players see clearly", True, C_GOLD), (self.rect_2p_map_card.x + 20, self.rect_2p_map_card.y + 112))
        self.draw_button(self.btn_2p_map_next, ">", (35, 58, 125), C_WHITE, C_WHITE, self.font_lg)

        self.btn_2p_start = pygame.Rect(805, 515, 290, 190)
        self.draw_button(self.btn_2p_start, "START 1v1", C_GOLD, C_WHITE, C_BLACK, self.font_lg)

    def draw_online_host(self):
        self.draw_lobby_bg()
        pygame.draw.rect(self.screen, C_PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(self.screen, (60, 110, 210), (0, 66), (WIDTH, 66), 3)

        self.btn_on_back = pygame.Rect(20, 12, 145, 44)
        self.draw_button(self.btn_on_back, "< LOBBY", (42, 74, 150), C_WHITE, C_WHITE, self.font_sm)

        title = self.font_lg.render("HOST ONLINE ROOM (2 LAPTOPS)", True, (115, 245, 235))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))

        ip_box = pygame.Rect(45, 80, WIDTH - 90, 66)
        pygame.draw.rect(self.screen, C_PANEL, ip_box, border_radius=14)
        pygame.draw.rect(self.screen, C_ONLINE_TEAL, ip_box, 3, border_radius=14)
        self.screen.blit(self.font_md.render(f"YOUR HOST IP ADDRESS:   {self.local_ip}    (Port {NET_PORT})", True, C_GOLD), (ip_box.x + 24, ip_box.y + 16))
        st_lbl = self.font_sm.render(self.net.status_msg, True, (85, 240, 145) if self.net.connected else (255, 215, 130))
        self.screen.blit(st_lbl, (ip_box.right - st_lbl.get_width() - 24, ip_box.y + 20))

        ticks = pygame.time.get_ticks()
        bob = math.sin(ticks * 0.005) * 4
        sway_angle = math.pi / 2 + math.sin(ticks * 0.0025) * 0.25

        p1_name = BRAWLER_ROSTER[self.p1_idx]
        c1x, cy = 285, 325
        h_box = pygame.Rect(45, 162, 480, 320)
        pygame.draw.rect(self.screen, (14, 32, 78), h_box, border_radius=16)
        pygame.draw.rect(self.screen, C_BLUE_TEAM, h_box, 3, border_radius=16)
        host_title = f"{self.active_player['name'].upper()} (HOST)" if self.active_player else "YOU (HOST)"
        self.screen.blit(self.font_sm.render(host_title, True, C_BLUE_TEAM), self.font_sm.render(host_title, True, C_BLUE_TEAM).get_rect(center=(c1x, 188)))
        self.screen.blit(self.font_lg.render(p1_name, True, C_WHITE), self.font_lg.render(p1_name, True, C_WHITE).get_rect(center=(c1x, 224)))
        draw_character_model(self.screen, p1_name, c1x, cy + 25, sway_angle, scale=2.5, walk_phase=ticks * 0.004, z_height=bob)

        self.btn_on_p1_prev = pygame.Rect(c1x - 195, cy - 10, 54, 54)
        self.btn_on_p1_next = pygame.Rect(c1x + 141, cy - 10, 54, 54)
        self.draw_button(self.btn_on_p1_prev, "<", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)
        self.draw_button(self.btn_on_p1_next, ">", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)

        c2x = 855
        f_box = pygame.Rect(615, 162, 480, 320)
        pygame.draw.rect(self.screen, (36, 28, 66), f_box, border_radius=16)
        pygame.draw.rect(self.screen, C_ONLINE_TEAL if self.net.connected else (95, 110, 145), f_box, 3, border_radius=16)
        if self.net.connected:
            fr_title = f"{self.remote_player_name.upper()} CONNECTED!"
            self.screen.blit(self.font_sm.render(fr_title, True, (85, 240, 145)), self.font_sm.render(fr_title, True, (85, 240, 145)).get_rect(center=(c2x, 188)))
            self.screen.blit(self.font_lg.render(self.remote_brawler_name, True, C_WHITE), self.font_lg.render(self.remote_brawler_name, True, C_WHITE).get_rect(center=(c2x, 224)))
            draw_character_model(self.screen, self.remote_brawler_name, c2x, cy + 25, sway_angle, scale=2.5, walk_phase=ticks * 0.004, z_height=bob)
            sync_note = self.font_xs.render("Synced to Leaderboard!", True, C_GOLD)
            self.screen.blit(sync_note, sync_note.get_rect(center=(c2x, 456)))
        else:
            self.screen.blit(self.font_md.render("WAITING FOR FRIEND...", True, C_WHITE), self.font_md.render("WAITING FOR FRIEND...", True, C_WHITE).get_rect(center=(c2x, 300)))
            self.screen.blit(self.font_xs.render("Tell your friend to click JOIN ONLINE and type your IP above.", True, (195, 215, 255)), self.font_xs.render("Tell your friend to click JOIN ONLINE and type your IP above.", True, (195, 215, 255)).get_rect(center=(c2x, 340)))

        selector_frame = pygame.Rect(45, 500, 735, 225)
        pygame.draw.rect(self.screen, C_PANEL, selector_frame, border_radius=16)
        pygame.draw.rect(self.screen, (70, 120, 220), selector_frame, 2, border_radius=16)
        self.screen.blit(self.font_sm.render("SELECT ONLINE MODE & MAP (1v1 OR 3v3) — Click < / > or TAB", True, C_GOLD), (68, 516))

        om = ONLINE_MODES[self.online_mode_idx]
        self.btn_on_map_prev = pygame.Rect(68, 554, 56, 148)
        self.rect_on_map_card = pygame.Rect(136, 554, 552, 148)
        self.btn_on_map_next = pygame.Rect(700, 554, 56, 148)

        self.draw_button(self.btn_on_map_prev, "<", (35, 58, 125), C_WHITE, C_WHITE, self.font_lg)
        pygame.draw.rect(self.screen, om["color"], self.rect_on_map_card, border_radius=14)
        pygame.draw.rect(self.screen, om["border"], self.rect_on_map_card, 3, border_radius=14)
        self.screen.blit(self.font_xs.render(om["tag"], True, (240, 245, 255)), (self.rect_on_map_card.x + 20, self.rect_on_map_card.y + 16))
        self.screen.blit(self.font_md.render(om["name"], True, C_WHITE), (self.rect_on_map_card.x + 20, self.rect_on_map_card.y + 42))
        self.screen.blit(self.font_xs.render(om["desc"], True, (235, 240, 255)), (self.rect_on_map_card.x + 20, self.rect_on_map_card.y + 82))
        self.screen.blit(self.font_xs.render("BOTH LAPTOPS USE FULL CONTROLS: WASD + Mouse/O + Space", True, C_GOLD), (self.rect_on_map_card.x + 20, self.rect_on_map_card.y + 112))
        self.draw_button(self.btn_on_map_next, ">", (35, 58, 125), C_WHITE, C_WHITE, self.font_lg)

        self.btn_on_start = pygame.Rect(805, 515, 290, 190)
        if self.net.connected:
            self.draw_button(self.btn_on_start, "START MATCH", C_GOLD, C_WHITE, C_BLACK, self.font_md)
        else:
            self.draw_button(self.btn_on_start, "WAITING...", (60, 72, 105), (120, 135, 175), (180, 190, 210), self.font_md)

    def draw_online_join(self):
        self.draw_lobby_bg()
        pygame.draw.rect(self.screen, C_PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(self.screen, (60, 110, 210), (0, 66), (WIDTH, 66), 3)

        self.btn_join_back = pygame.Rect(20, 12, 145, 44)
        self.draw_button(self.btn_join_back, "< LOBBY", (42, 74, 150), C_WHITE, C_WHITE, self.font_sm)

        title = self.font_lg.render("JOIN FRIEND'S ONLINE ROOM", True, (115, 215, 255))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))

        ticks = pygame.time.get_ticks()
        bob = math.sin(ticks * 0.005) * 4
        sway_angle = math.pi / 2 + math.sin(ticks * 0.0025) * 0.25

        my_name = BRAWLER_ROSTER[self.p1_idx]
        c1x, cy = 285, 315
        b_box = pygame.Rect(45, 95, 480, 410)
        pygame.draw.rect(self.screen, (14, 32, 78), b_box, border_radius=16)
        pygame.draw.rect(self.screen, C_BLUE_TEAM, b_box, 3, border_radius=16)
        self.screen.blit(self.font_sm.render("YOUR BRAWLER (← / →)", True, C_GOLD), self.font_sm.render("YOUR BRAWLER (← / →)", True, C_GOLD).get_rect(center=(c1x, 125)))
        self.screen.blit(self.font_lg.render(my_name, True, C_WHITE), self.font_lg.render(my_name, True, C_WHITE).get_rect(center=(c1x, 165)))
        draw_character_model(self.screen, my_name, c1x, cy + 25, sway_angle, scale=2.7, walk_phase=ticks * 0.004, z_height=bob)

        self.btn_join_b_prev = pygame.Rect(c1x - 195, cy - 10, 54, 54)
        self.btn_join_b_next = pygame.Rect(c1x + 141, cy - 10, 54, 54)
        self.draw_button(self.btn_join_b_prev, "<", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)
        self.draw_button(self.btn_join_b_next, ">", (42, 92, 196), C_WHITE, C_WHITE, self.font_md)

        r_box = pygame.Rect(555, 95, 540, 410)
        pygame.draw.rect(self.screen, C_PANEL, r_box, border_radius=16)
        pygame.draw.rect(self.screen, C_ONLINE_TEAL, r_box, 3, border_radius=16)

        self.screen.blit(self.font_md.render("TYPE HOST LAPTOP IP ADDRESS:", True, C_WHITE), (r_box.x + 28, r_box.y + 28))

        ip_field = pygame.Rect(r_box.x + 28, r_box.y + 74, r_box.width - 56, 62)
        pygame.draw.rect(self.screen, (10, 18, 42), ip_field, border_radius=12)
        pygame.draw.rect(self.screen, C_GOLD, ip_field, 3, border_radius=12)
        cursor = "_" if (ticks // 450) % 2 == 0 and not self.net.connected else ""
        self.screen.blit(self.font_lg.render(self.ip_input + cursor, True, C_WHITE), (ip_field.x + 18, ip_field.y + 8))

        self.btn_join_connect = pygame.Rect(r_box.x + 28, r_box.y + 154, r_box.width - 56, 66)
        if self.net.connected:
            self.draw_button(self.btn_join_connect, "CONNECTED! WAITING FOR HOST START...", (34, 156, 86), C_WHITE, C_WHITE, self.font_sm)
        else:
            self.draw_button(self.btn_join_connect, "CONNECT TO HOST [ENTER]", C_GOLD, C_WHITE, C_BLACK, self.font_md)

        self.screen.blit(self.font_sm.render(self.net.status_msg, True, (85, 240, 145) if self.net.connected else (255, 210, 120)), (r_box.x + 28, r_box.y + 240))

        if self.net.connected:
            om = ONLINE_MODES[self.online_mode_idx]
            self.screen.blit(self.font_sm.render(f"HOST SELECTED: {om['name']}", True, C_GOLD), (r_box.x + 28, r_box.y + 282))
            self.screen.blit(self.font_xs.render(om["desc"], True, (215, 230, 255)), (r_box.x + 28, r_box.y + 314))
            self.screen.blit(self.font_xs.render(f"Host: {self.remote_player_name} ({self.remote_brawler_name})", True, (150, 240, 180)), (r_box.x + 28, r_box.y + 344))

    def draw_matchmaking(self):
        self.screen.fill(C_PANEL)
        lbl = self.font_lg.render("SEARCHING FOR PLAYERS...", True, C_WHITE)
        self.screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
        count_txt = "PLAYERS FOUND: 10 / 10" if self.current_mode == "SHOWDOWN" else "PLAYERS FOUND: 6 / 6"
        self.screen.blit(self.font_md.render(count_txt, True, C_GOLD), self.font_md.render(count_txt, True, C_GOLD).get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    def draw_aim_guide_for(self, surf, brawler, auto_target, is_mouse_mode):
        if not brawler or brawler.dead or brawler.leap_state:
            return
        cfg = BRAWLER_STATS[brawler.name]
        px, py, ang, rng = brawler.x, brawler.y, brawler.aim_angle, brawler.attack_range

        if auto_target is not None:
            if isinstance(auto_target, PowerBox):
                pygame.draw.rect(surf, C_GOLD, auto_target.rect.inflate(10, 10), 2, border_radius=6)
            elif not auto_target.dead:
                tx, ty = int(auto_target.x), int(auto_target.y)
                pygame.draw.circle(surf, C_GOLD, (tx, ty), 28, 2)
                pygame.draw.line(surf, C_GOLD, (tx - 34, ty), (tx - 22, ty), 2)
                pygame.draw.line(surf, C_GOLD, (tx + 22, ty), (tx + 34, ty), 2)

        if cfg["aim_type"] == "CONE":
            spread = cfg["spread"]
            p1 = (px + math.cos(ang - spread) * rng, py + math.sin(ang - spread) * rng)
            p2 = (px + math.cos(ang + spread) * rng, py + math.sin(ang + spread) * rng)
            pygame.draw.line(surf, C_WHITE, (px, py), p1, 1)
            pygame.draw.line(surf, C_WHITE, (px, py), p2, 1)
            pygame.draw.line(surf, C_WHITE, p1, p2, 1)
        elif cfg["aim_type"] == "LINE":
            end_x, end_y = px + math.cos(ang) * rng, py + math.sin(ang) * rng
            pygame.draw.line(surf, C_WHITE, (px, py), (end_x, end_y), 2)
            pygame.draw.circle(surf, C_WHITE, (int(end_x), int(end_y)), 5, 1)
        elif cfg["aim_type"] == "LOB":
            if is_mouse_mode:
                mx, my = self.mouse_pos()
                tx, ty = brawler._get_lob_target(((mx / self.view_zoom) + self.cam_x, (my / self.view_zoom) + self.cam_y), rng)
            elif auto_target is not None:
                tx, ty = self.get_target_coords(auto_target)
            else:
                tx, ty = brawler._get_lob_target(None, rng)
            pygame.draw.circle(surf, C_WHITE, (int(tx), int(ty)), 56, 2)

    def draw_match(self):
        mode = self.current_mode
        is_1v1_arena = self.is_2p or (self.net_role in ("HOST", "CLIENT") and self.online_format == "1V1")
        world_surf = pygame.Surface((self.world_w, self.world_h))
        world_surf.fill(C_SAND)

        for gx in range(0, self.world_w, 40):
            pygame.draw.line(world_surf, C_SAND_GRID, (gx, 0), (gx, self.world_h))
        for gy in range(0, self.world_h, 40):
            pygame.draw.line(world_surf, C_SAND_GRID, (0, gy), (self.world_w, gy))
        pygame.draw.rect(world_surf, (130, 102, 68), (0, 0, self.world_w, self.world_h), 12)

        if is_1v1_arena:
            pygame.draw.rect(world_surf, (190, 210, 235), (40, self.world_h // 2 - 140, 160, 280), border_radius=14)
            pygame.draw.rect(world_surf, (235, 190, 190), (self.world_w - 200, self.world_h // 2 - 140, 160, 280), border_radius=14)
            pygame.draw.line(world_surf, (198, 166, 118), (self.world_w // 2, 20), (self.world_w // 2, self.world_h - 20), 4)
        elif mode in ("GEM_GRAB", "BOUNTY"):
            pygame.draw.rect(world_surf, (190, 210, 235), (self.world_w // 2 - 245, self.world_h - 110, 490, 95), border_radius=12)
            pygame.draw.rect(world_surf, (235, 190, 190), (self.world_w // 2 - 245, 15, 490, 95), border_radius=12)

        if mode == "GEM_GRAB":
            pygame.draw.circle(world_surf, (55, 45, 70), (self.world_w // 2, self.world_h // 2), 34)
            pygame.draw.circle(world_surf, C_GEM, (self.world_w // 2, self.world_h // 2), 24, 4)
        elif mode == "BOUNTY":
            pygame.draw.circle(world_surf, (45, 72, 95), (self.world_w // 2, self.world_h // 2), 34)
            pygame.draw.circle(world_surf, C_BOUNTY_STAR, (self.world_w // 2, self.world_h // 2), 24, 3)

        for pud in self.puddles:
            pygame.draw.circle(world_surf, (75, 210, 95), (int(pud.x), int(pud.y)), pud.radius)
            pygame.draw.circle(world_surf, (40, 145, 55), (int(pud.x), int(pud.y)), pud.radius, 3)
        for bush in self.bushes:
            pygame.draw.rect(world_surf, C_BUSH, bush, border_radius=10)
            pygame.draw.rect(world_surf, (38, 115, 48), bush, 3, border_radius=10)
        for w in self.walls:
            pygame.draw.rect(world_surf, C_WALL_CRATE if w.destructible else C_WALL_SOLID, w.rect, border_radius=6)
            pygame.draw.rect(world_surf, C_BLACK, w.rect, 2, border_radius=6)
        for bx in self.boxes:
            pygame.draw.rect(world_surf, C_WHITE if bx.hit_flash > 0 else C_BOX_POWER, bx.rect, border_radius=6)
            pygame.draw.rect(world_surf, C_BLACK, bx.rect, 3, border_radius=6)
            pygame.draw.rect(world_surf, C_CUBE_GREEN, bx.rect.inflate(-18, -18), border_radius=3)
            if bx.hp < bx.max_hp:
                pct = max(0.0, bx.hp / bx.max_hp)
                pygame.draw.rect(world_surf, C_BLACK, (bx.rect.x, bx.rect.y - 10, bx.rect.width, 5))
                pygame.draw.rect(world_surf, C_GOLD, (bx.rect.x + 1, bx.rect.y - 9, int((bx.rect.width - 2) * pct), 3))

        if mode == "BOUNTY" and self.bounty_star_active:
            bob_s = math.sin(pygame.time.get_ticks() * 0.008) * 4
            draw_star_shape(world_surf, self.world_w // 2, self.world_h // 2 + bob_s, 18, 8, C_BOUNTY_STAR, C_WHITE)

        for g in self.gems:
            gy = g.y + math.sin(g.bob) * 3
            pts = [(g.x, gy - 10), (g.x + 8, gy), (g.x, gy + 10), (g.x - 8, gy)]
            pygame.draw.polygon(world_surf, C_GEM, pts)
            pygame.draw.polygon(world_surf, C_WHITE, pts, 2)
        for cb in self.cubes:
            cy = cb.y + math.sin(cb.bob) * 3
            rect = pygame.Rect(int(cb.x - 10), int(cy - 10), 20, 20)
            pygame.draw.rect(world_surf, C_CUBE_GREEN, rect, border_radius=4)
            pygame.draw.rect(world_surf, C_WHITE, rect, 2, border_radius=4)

        me = self.my_brawler
        self.draw_aim_guide_for(world_surf, me, self.auto_aim_target, self.aim_mode == "MOUSE" and not self.is_2p)
        if self.is_2p:
            self.draw_aim_guide_for(world_surf, self.player2, self.auto_aim_target_p2, False)

        for sw in self.shockwaves:
            pygame.draw.circle(world_surf, sw.color, (int(sw.x), int(sw.y)), int(sw.r), 3)

        viewer_team = me.team if me else "BLUE"
        if is_1v1_arena:
            visible_brawlers = [
                b for b in self.brawlers
                if not b.dead and (
                    b == me or not b.in_bush(self.bushes) or b.reveal_timer > 0 or b.leap_state is not None
                    or b.gems > 0 or math.hypot(self.player.x - self.player2.x, self.player.y - self.player2.y) < 120
                )
            ]
        else:
            visible_brawlers = [b for b in self.brawlers if b.is_visible_to(viewer_team, self.bushes, self.brawlers)]

        visible_brawlers.sort(key=lambda b: (b.leap_state is not None, b.y))

        for b in visible_brawlers:
            ring = C_BLUE_TEAM if b.team in ("BLUE", "P1") else C_RED_TEAM
            draw_character_model(
                world_surf, b.name, b.x, b.y, b.aim_angle, scale=1.0, walk_phase=b.walk_phase,
                left_recoil=b.left_recoil, right_recoil=b.right_recoil, hit_flash=(b.hit_flash > 0),
                z_height=b.z_height, ring_color=ring, invuln=(b.invuln_timer > 0),
            )
            by_hud = b.y - b.z_height
            bw = 48
            hp_pct = max(0.0, b.hp / b.max_hp)
            pygame.draw.rect(world_surf, C_BLACK, (b.x - bw // 2, by_hud - 36, bw, 7))
            pygame.draw.rect(world_surf, (46, 215, 115) if b.team in ("BLUE", "P1") else C_RED_TEAM, (b.x - bw // 2 + 1, by_hud - 35, int((bw - 2) * hp_pct), 5))

            if b == me or (self.is_2p and b.is_human):
                for i in range(3):
                    fill = max(0.0, min(1.0, b.ammo - i))
                    sx = b.x - bw // 2 + i * 16
                    pygame.draw.rect(world_surf, (40, 40, 40), (sx, by_hud - 27, 14, 4))
                    pygame.draw.rect(world_surf, (255, 165, 25), (sx, by_hud - 27, int(14 * fill), 4))

            if mode == "GEM_GRAB" and b.gems > 0:
                g_lbl = self.font_xs.render(f"♦ {b.gems}", True, C_GEM)
                world_surf.blit(g_lbl, g_lbl.get_rect(center=(b.x, by_hud - 49)))
            elif mode == "SHOWDOWN" and b.cubes > 0:
                c_lbl = self.font_xs.render(f"⚡ {b.cubes}", True, C_CUBE_GREEN)
                world_surf.blit(c_lbl, c_lbl.get_rect(center=(b.x, by_hud - 49)))
            elif mode == "BOUNTY":
                s_lbl = self.font_xs.render(f"★ {b.stars}", True, C_GOLD)
                world_surf.blit(s_lbl, s_lbl.get_rect(center=(b.x, by_hud - 49)))
            else:
                p_lbl = self.font_xs.render(b.label, True, C_WHITE)
                world_surf.blit(p_lbl, p_lbl.get_rect(center=(b.x, by_hud - 48)))

        for proj in self.bullets:
            if proj.is_melee:
                pygame.draw.circle(world_surf, (255, 140, 50), (int(proj.x), int(proj.y)), proj.radius)
                pygame.draw.circle(world_surf, C_GOLD, (int(proj.x), int(proj.y)), proj.radius - 4)
            else:
                pygame.draw.circle(world_surf, C_GOLD if proj.is_super else (255, 240, 120), (int(proj.x), int(proj.y)), proj.radius)
                pygame.draw.circle(world_surf, C_BLACK, (int(proj.x), int(proj.y)), proj.radius, 1)

        for lob in self.lobs:
            arc_h = math.sin(lob.progress * math.pi) * 70
            pygame.draw.circle(world_surf, (90, 80, 65), (int(lob.x), int(lob.y)), 6)
            pygame.draw.circle(world_surf, (85, 238, 108), (int(lob.x), int(lob.y - arc_h)), 8)
            pygame.draw.circle(world_surf, C_BLACK, (int(lob.x), int(lob.y - arc_h)), 8, 2)

        for p in self.particles:
            pygame.draw.circle(world_surf, p.color, (int(p.x), int(p.y)), p.radius)
        for t in self.texts:
            lbl = self.font_xs.render(t.text, True, t.color)
            world_surf.blit(lbl, lbl.get_rect(center=(t.x, t.y)))

        if is_1v1_arena:
            if mode == "SHOWDOWN":
                poison_w = pygame.Surface((self.world_w, self.world_h), pygame.SRCALPHA)
                poison_w.fill((34, 175, 58, 95))
                pygame.draw.circle(poison_w, (0, 0, 0, 0), (self.world_w // 2, self.world_h // 2), int(self.safe_radius))
                pygame.draw.circle(poison_w, (95, 255, 115, 235), (self.world_w // 2, self.world_h // 2), int(self.safe_radius), 6)
                world_surf.blit(poison_w, (0, 0))
            self.screen.blit(pygame.transform.smoothscale(world_surf, (WIDTH, HEIGHT)), (0, 0))
        elif mode == "SHOWDOWN":
            self.screen.blit(world_surf, (0, 0), (int(self.cam_x), int(self.cam_y), WIDTH, HEIGHT))
            center_screen = (int(self.world_w / 2 - self.cam_x), int(self.world_h / 2 - self.cam_y))
            poison_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            poison_overlay.fill((34, 175, 58, 95))
            pygame.draw.circle(poison_overlay, (0, 0, 0, 0), center_screen, int(self.safe_radius))
            pygame.draw.circle(poison_overlay, (95, 255, 115, 235), center_screen, int(self.safe_radius), 6)
            self.screen.blit(poison_overlay, (0, 0))
        else:
            self.screen.blit(world_surf, (0, 0))

        if self.shake_timer > 0:
            self.screen.scroll(random.randint(-self.shake_intensity, self.shake_intensity), random.randint(-self.shake_intensity, self.shake_intensity))

        if mode == "GEM_GRAB":
            self.draw_gem_grab_hud(is_1v1_arena)
        elif mode == "BOUNTY":
            self.draw_bounty_hud(is_1v1_arena)
        elif mode == "SHOWDOWN":
            self.draw_showdown_hud(is_1v1_arena)
        elif mode == "DUEL_1V1":
            self.draw_duel_hud()

        if self.is_2p:
            self.draw_2p_bottom_bars()
        else:
            self.draw_p1_super_bar()

        feed_x_offset = 175 if (mode == "SHOWDOWN" and not is_1v1_arena) else 30
        for idx, (msg, _) in enumerate(self.kill_feed[-3:]):
            kf = self.font_xs.render(msg, True, C_WHITE)
            bg = pygame.Rect(WIDTH - kf.get_width() - feed_x_offset, 14 + idx * 26, kf.get_width() + 16, 22)
            pygame.draw.rect(self.screen, (20, 24, 34), bg, border_radius=6)
            self.screen.blit(kf, (bg.x + 8, bg.y + 2))

    def draw_gem_grab_hud(self, is_1v1_arena):
        t1, t2 = ("P1", "P2") if is_1v1_arena else ("BLUE", "RED")
        blue_gems = sum(b.gems for b in self.brawlers if b.team == t1)
        red_gems = sum(b.gems for b in self.brawlers if b.team == t2)

        hud_rect = pygame.Rect(WIDTH // 2 - 190, 10, 380, 44)
        pygame.draw.rect(self.screen, C_PANEL, hud_rect, border_radius=12)
        pygame.draw.rect(self.screen, C_WHITE, hud_rect, 2, border_radius=12)

        b_score = self.font_md.render(f"{t1}: {blue_gems}", True, C_BLUE_TEAM)
        r_score = self.font_md.render(f"{t2}: {red_gems}", True, C_RED_TEAM)
        self.screen.blit(b_score, (hud_rect.left + 22, hud_rect.top + 6))
        self.screen.blit(r_score, (hud_rect.right - r_score.get_width() - 22, hud_rect.top + 6))

        if self.countdown_active:
            secs = math.ceil(self.countdown_frames / FPS)
            c_rect = pygame.Rect(WIDTH // 2 - 190, 62, 380, 36)
            pygame.draw.rect(self.screen, C_BLUE_TEAM if self.countdown_team == t1 else C_RED_TEAM, c_rect, border_radius=8)
            c_txt = self.font_sm.render(f"{self.countdown_team} COUNTDOWN: {secs}s!", True, C_WHITE)
            self.screen.blit(c_txt, c_txt.get_rect(center=c_rect.center))

        me = self.my_brawler
        if not self.is_2p and me and me.dead:
            resp_lbl = self.font_lg.render(f"RESPAWNING IN {max(1, math.ceil(me.respawn_timer / FPS))}...", True, C_RED_TEAM)
            self.screen.blit(resp_lbl, resp_lbl.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    def draw_bounty_hud(self, is_1v1_arena):
        t1, t2 = ("P1", "P2") if is_1v1_arena else ("BLUE", "RED")
        s1 = sum(b.bounty_points for b in self.brawlers if b.team == t1)
        s2 = sum(b.bounty_points for b in self.brawlers if b.team == t2)

        hud_rect = pygame.Rect(WIDTH // 2 - 230, 10, 460, 46)
        pygame.draw.rect(self.screen, C_PANEL, hud_rect, border_radius=12)
        pygame.draw.rect(self.screen, C_BOUNTY_STAR, hud_rect, 2, border_radius=12)

        b_score = self.font_sm.render(f"{t1} KILLS: {s1} / 10", True, C_BLUE_TEAM)
        r_score = self.font_sm.render(f"{t2} KILLS: {s2} / 10", True, C_RED_TEAM)
        self.screen.blit(b_score, (hud_rect.left + 18, hud_rect.top + 11))
        self.screen.blit(self.font_xs.render("BOUNTY", True, C_GOLD), self.font_xs.render("BOUNTY", True, C_GOLD).get_rect(center=hud_rect.center))
        self.screen.blit(r_score, (hud_rect.right - r_score.get_width() - 18, hud_rect.top + 11))

        me = self.my_brawler
        if not self.is_2p and me and me.dead:
            resp_lbl = self.font_lg.render(f"RESPAWNING IN {max(1, math.ceil(me.respawn_timer / FPS))}...", True, C_RED_TEAM)
            self.screen.blit(resp_lbl, resp_lbl.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    def draw_showdown_hud(self, is_1v1_arena):
        if is_1v1_arena:
            hud_rect = pygame.Rect(WIDTH // 2 - 270, 10, 540, 46)
            pygame.draw.rect(self.screen, C_PANEL, hud_rect, border_radius=12)
            pygame.draw.rect(self.screen, C_CUBE_GREEN, hud_rect, 2, border_radius=12)
            p1_lbl = self.font_sm.render(f"P1 CUBES: {self.player.cubes} ({max(0, int(self.player.hp))} HP)", True, C_BLUE_TEAM)
            p2_lbl = self.font_sm.render(f"P2 CUBES: {self.player2.cubes} ({max(0, int(self.player2.hp))} HP)", True, C_RED_TEAM)
            self.screen.blit(p1_lbl, (hud_rect.left + 16, hud_rect.top + 11))
            self.screen.blit(p2_lbl, (hud_rect.right - p2_lbl.get_width() - 16, hud_rect.top + 11))
            return

        alive_count = sum(1 for b in self.brawlers if not b.dead)
        hud_rect = pygame.Rect(WIDTH // 2 - 195, 10, 390, 44)
        pygame.draw.rect(self.screen, C_PANEL, hud_rect, border_radius=12)
        pygame.draw.rect(self.screen, C_CUBE_GREEN, hud_rect, 2, border_radius=12)
        rem_txt = self.font_sm.render(f"BRAWLERS LEFT: {alive_count} / 10", True, C_WHITE)
        cube_txt = self.font_sm.render(f"POWER CUBES: {self.player.cubes}", True, C_CUBE_GREEN)
        self.screen.blit(rem_txt, (hud_rect.left + 18, hud_rect.top + 10))
        self.screen.blit(cube_txt, (hud_rect.right - cube_txt.get_width() - 18, hud_rect.top + 10))

        mm_size = 136
        mm_rect = pygame.Rect(WIDTH - mm_size - 14, 14, mm_size, mm_size)
        pygame.draw.rect(self.screen, (24, 32, 46), mm_rect, border_radius=10)
        pygame.draw.rect(self.screen, C_WHITE, mm_rect, 2, border_radius=10)
        scale_m = mm_size / self.world_w
        pygame.draw.circle(self.screen, C_CUBE_GREEN, mm_rect.center, min(mm_size // 2 - 2, int(self.safe_radius * scale_m)), 2)
        for b in self.brawlers:
            if not b.dead:
                pygame.draw.circle(self.screen, C_GOLD if b.is_human else C_RED_TEAM, (mm_rect.x + int(b.x * scale_m), mm_rect.y + int(b.y * scale_m)), 4 if b.is_human else 3)

    def draw_duel_hud(self):
        hud_rect = pygame.Rect(WIDTH // 2 - 280, 10, 560, 46)
        pygame.draw.rect(self.screen, C_PANEL, hud_rect, border_radius=12)
        pygame.draw.rect(self.screen, C_GOLD, hud_rect, 2, border_radius=12)
        p1_lbl = self.font_sm.render(f"{self.player.label}: {max(0, int(self.player.hp))} HP", True, C_BLUE_TEAM)
        p2_lbl = self.font_sm.render(f"{self.player2.label}: {max(0, int(self.player2.hp))} HP", True, C_RED_TEAM)
        self.screen.blit(p1_lbl, (hud_rect.left + 16, hud_rect.top + 11))
        self.screen.blit(self.font_xs.render("1v1 DUEL", True, C_GOLD), self.font_xs.render("1v1 DUEL", True, C_GOLD).get_rect(center=hud_rect.center))
        self.screen.blit(p2_lbl, (hud_rect.right - p2_lbl.get_width() - 16, hud_rect.top + 11))

    def draw_2p_bottom_bars(self):
        lbl1 = "P1 SUPER [SPACE]" if self.player.super_charge >= 100 else f"P1 SUPER: {self.player.super_charge}% | [O/0] Shoot"
        self.draw_p1_super_bar(custom_label=lbl1)

        sup2_rect = pygame.Rect(WIDTH - 340, HEIGHT - 50, 320, 36)
        pygame.draw.rect(self.screen, C_PANEL, sup2_rect, border_radius=10)
        fill2 = int((sup2_rect.width - 6) * (self.player2.super_charge / 100))
        pygame.draw.rect(self.screen, C_GOLD if self.player2.super_charge >= 100 else C_RED_TEAM, (sup2_rect.x + 3, sup2_rect.y + 3, fill2, 30), border_radius=8)
        lbl2_txt = "P2 SUPER [SHIFT]" if self.player2.super_charge >= 100 else f"P2 SUPER: {self.player2.super_charge}% | [ENTER] Shoot"
        st2 = self.font_xs.render(lbl2_txt, True, C_BLACK if self.player2.super_charge >= 100 else C_WHITE)
        self.screen.blit(st2, st2.get_rect(center=sup2_rect.center))

    def draw_p1_super_bar(self, custom_label=None):
        me = self.my_brawler
        if not me:
            return
        sup_rect = pygame.Rect(20, HEIGHT - 50, 320, 36)
        pygame.draw.rect(self.screen, C_PANEL, sup_rect, border_radius=10)
        fill_w = int((sup_rect.width - 6) * (me.super_charge / 100))
        pygame.draw.rect(self.screen, C_GOLD if me.super_charge >= 100 else (230, 130, 30), (sup_rect.x + 3, sup_rect.y + 3, fill_w, 30), border_radius=8)
        s_label = custom_label or ("SUPER READY! [SPACE / P / RMB]" if me.super_charge >= 100 else f"SUPER: {me.super_charge}% | [O/0] Auto-Shoot")
        st = self.font_xs.render(s_label, True, C_BLACK if me.super_charge >= 100 else C_WHITE)
        self.screen.blit(st, st.get_rect(center=sup_rect.center))

    def draw_game_over(self):
        self.screen.fill(C_PANEL)
        title = self.font_xl.render(self.winner_headline, True, self.winner_color)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 145)))

        sign = "+" if self.trophy_delta >= 0 else ""
        p_id = self.active_player["id"] if self.active_player else "ID-001"
        p_rank = self.lb.get_rank_of(p_id)
        t_lbl = self.font_lg.render(f"TROPHIES: {sign}{self.trophy_delta}   •   LEADERBOARD RANK #{p_rank}", True, C_WHITE)
        self.screen.blit(t_lbl, t_lbl.get_rect(center=(WIDTH // 2, 235)))

        me = self.my_brawler
        if (self.is_2p or self.net_role is not None) and self.player and self.player2:
            stats_txt = self.font_md.render(
                f"{self.player.label} KILLS: {self.player.kills} ({self.player.damage_dealt} DMG)   |   {self.player2.label} KILLS: {self.player2.kills} ({self.player2.damage_dealt} DMG)",
                True, (190, 215, 255),
            )
        elif me:
            stats_txt = self.font_md.render(f"ELIMINATIONS: {me.kills}   |   DAMAGE DEALT: {me.damage_dealt}", True, (190, 215, 255))
        else:
            stats_txt = self.font_md.render("MATCH COMPLETE", True, (190, 215, 255))
        self.screen.blit(stats_txt, stats_txt.get_rect(center=(WIDTH // 2, 315)))

        self.btn_continue = pygame.Rect(WIDTH // 2 - 275, 425, 255, 72)
        self.btn_go_lb = pygame.Rect(WIDTH // 2 + 20, 425, 255, 72)
        self.draw_button(self.btn_continue, "CONTINUE", C_GOLD, C_WHITE, C_BLACK, self.font_md)
        self.draw_button(self.btn_go_lb, "LEADERBOARDS", (185, 115, 22), C_GOLD, C_WHITE, self.font_sm)

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            running = self.handle_events()
            self.update()

            if self.state == "NAME_ENTRY":
                self.draw_name_entry()
            elif self.state == "LOBBY":
                self.draw_lobby()
            elif self.state == "LEADERBOARD":
                self.draw_leaderboard()
            elif self.state == "SETUP_2P":
                self.draw_setup_2p()
            elif self.state == "ONLINE_HOST":
                self.draw_online_host()
            elif self.state == "ONLINE_JOIN":
                self.draw_online_join()
            elif self.state == "MATCHMAKING":
                self.draw_matchmaking()
            elif self.state == "PLAYING":
                self.draw_match()
            elif self.state == "GAME_OVER":
                self.draw_game_over()

            self.present()

        pygame.quit()


if __name__ == "__main__":
    BrawlGame().run()