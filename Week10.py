import pygame
import numpy as np
import random
import math
import time

# =========================================================
# INITIALIZATION
# =========================================================
pygame.init()

info = pygame.display.Info()
WIDTH = min(1250, int(info.current_w * 0.95))
HEIGHT = min(900, int(info.current_h * 0.90))

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Advanced 3D Stickman Adventure (Solid Walls)")
clock = pygame.time.Clock()
FPS = 60

# Colors
SKY_COLOR = (135, 206, 235)
GRASS_BASE = (35, 105, 48)
STONE_TOP = (150, 155, 160)
STONE_SOUTH = (90, 95, 100)
STONE_NORTH = (55, 60, 65)
STONE_EAST = (110, 115, 120)
STONE_WEST = (70, 75, 80)
WATER = (10, 90, 155)
GOLD = (255, 195, 30)
START_GREEN = (40, 220, 75)
RED = (220, 35, 40)
BIRD_BODY = (15, 15, 22)
BIRD_WING = (35, 35, 48)
WHITE, BLACK = (255, 255, 255), (10, 10, 16)
FIREWORK_COLORS = [(40, 140, 255), (255, 80, 150), (170, 70, 255)]
BAT_BROWN = (139, 69, 19)

# =========================================================
# GAME SETTINGS & 3D CAMERA
# =========================================================
BALL_RADIUS = 18
BALL_SPEED = 320
TURN_SPEED = 2.8
JUMP_VEL = 15.0
GRAVITY = 0.8

position = np.array([0.0, 0.0], dtype=float)
player_z_height = 0.0
player_y_vel = 0.0
player_yaw = 0.0
walk_phase = 0.0  
swing_timer = 0.0  

cam_x, cam_y, cam_z = 0.0, 0.0, 0.0
cam_yaw = 0.0
cam_pitch = math.radians(50) 
cam_dist = 400.0  
FOV = 600

WATER_HOLE_COUNT = 9
WATER_HOLE_RADIUS = 18
water_holes = []

ENEMY_RADIUS = 12
ENEMY_SPEED = 85
enemies = []
medals = []

COLS, ROWS = 21, 13
CELL = 75
WALL_THICKNESS = 25
ORIGIN_X, ORIGIN_Z = 0, 0
START_CELL = (0, ROWS // 2)
FINISH_CELL = (COLS - 1, ROWS // 2)

GOLD_VALUE = 100
SILVER_VALUE = 50
REQUIRED_MEDALS = 1

particles = []
score, collected_medals, level = 0, 0, 1
levels_completed = 0
start_time = time.time()

font = pygame.font.SysFont("Arial", 22, bold=True)
small_font = pygame.font.SysFont("Arial", 17, bold=True)

# =========================================================
# HIGH-PERFORMANCE 3D ENGINE
# =========================================================
static_faces = []
wall_bounds = []  

def get_stickman_lines(x, y, z, yaw, phase, swing_t):
    S = 1.6
    swing = math.sin(phase) * 16 * S
    knee_bend = abs(math.sin(phase)) * 7 * S
    elbow_bend = abs(math.cos(phase)) * 7 * S

    nodes = {
        'head': (0, y + 36 * S, 0),
        'neck': (0, y + 28 * S, 0),
        'pelvis': (0, y + 14 * S, 0),
        'shoulder_l': (-6 * S, y + 28 * S, 0),
        'elbow_l': (-8 * S, y + 21 * S, -swing*0.5 - elbow_bend),
        'hand_l': (-9 * S, y + 14 * S, -swing),
        'shoulder_r': (6 * S, y + 28 * S, 0),
        'elbow_r': (8 * S, y + 21 * S, swing*0.5 - elbow_bend),
        'hand_r': (8 * S, y + 14 * S, swing),
        'hip_l': (-4 * S, y + 14 * S, 0),
        'knee_l': (-4 * S, y + 7 * S, swing*0.5 + knee_bend),
        'foot_l': (-4 * S, y + 0, swing),
        'hip_r': (4 * S, y + 14 * S, 0),
        'knee_r': (4 * S, y + 7 * S, -swing*0.5 + knee_bend),
        'foot_r': (4 * S, y + 0, -swing)
    }
    
    world = {}
    for name, (nx, ny, nz) in nodes.items():
        wx = x + nx * math.cos(yaw) - nz * math.sin(yaw)
        wz = z + nx * math.sin(yaw) + nz * math.cos(yaw)
        world[name] = (wx, ny, wz)
        
    if swing_t > 0:
        swing_prog = (0.3 - swing_t) / 0.3
        bat_yaw = yaw + math.pi/2 - (swing_prog * math.pi * 1.5)
        
        world['hand_r'] = (
            world['shoulder_r'][0] + math.cos(bat_yaw) * 12 * S,
            world['shoulder_r'][1] - 8 * S,
            world['shoulder_r'][2] + math.sin(bat_yaw) * 12 * S
        )
        bat_tip = (
            world['hand_r'][0] + math.cos(bat_yaw) * 35 * S, 
            world['hand_r'][1] + 5 * S, 
            world['hand_r'][2] + math.sin(bat_yaw) * 35 * S
        )
    else:
        bat_tip = (
            world['hand_r'][0] - math.cos(yaw) * 15 * S, 
            world['hand_r'][1] + 25 * S, 
            world['hand_r'][2] - math.sin(yaw) * 15 * S
        )

    lines = [
        (world['neck'], world['pelvis']),
        (world['neck'], world['shoulder_l']), (world['shoulder_l'], world['elbow_l']), (world['elbow_l'], world['hand_l']),
        (world['neck'], world['shoulder_r']), (world['shoulder_r'], world['elbow_r']), (world['elbow_r'], world['hand_r']),
        (world['pelvis'], world['hip_l']), (world['hip_l'], world['knee_l']), (world['knee_l'], world['foot_l']),
        (world['pelvis'], world['hip_r']), (world['hip_r'], world['knee_r']), (world['knee_r'], world['foot_r'])
    ]
    joints = [world[k] for k in ['shoulder_l', 'elbow_l', 'hand_l', 'shoulder_r', 'elbow_r', 'hand_r', 'hip_l', 'knee_l', 'foot_l', 'hip_r', 'knee_r', 'foot_r']]
    return lines, joints, world['head'], S, (world['hand_r'], bat_tip)

# =========================================================
# MAZE & WALL MESHING
# =========================================================
DIRECTIONS = {"N": (0, -1, "S"), "E": (1, 0, "W"), "S": (0, 1, "N"), "W": (-1, 0, "E")}
maze = []

def generate_maze():
    global maze
    maze = [[{"walls": {"N": True, "E": True, "S": True, "W": True}, "visited": False} for _ in range(COLS)] for _ in range(ROWS)]
    stack = [START_CELL]
    maze[START_CELL[1]][START_CELL[0]]["visited"] = True
    
    while stack:
        x, z = stack[-1]
        neighbors = []
        for d, (dx, dz, opp) in DIRECTIONS.items():
            nx, nz = x + dx, z + dz
            if 0 <= nx < COLS and 0 <= nz < ROWS and not maze[nz][nx]["visited"]:
                neighbors.append((nx, nz, d, opp))
        if neighbors:
            nx, nz, d, opp = random.choice(neighbors)
            maze[z][x]["walls"][d] = False
            maze[nz][nx]["walls"][opp] = False
            maze[nz][nx]["visited"] = True
            stack.append((nx, nz))
        else:
            stack.pop()
            
    maze[START_CELL[1]][START_CELL[0]]["walls"]["W"] = False
    maze[FINISH_CELL[1]][FINISH_CELL[0]]["walls"]["E"] = False

def build_3d_walls():
    global static_faces, wall_bounds
    static_faces.clear()
    wall_bounds.clear()
    
    half, thick = WALL_THICKNESS // 2, WALL_THICKNESS
    for z in range(ROWS):
        for x in range(COLS):
            px, pz = ORIGIN_X + x * CELL, ORIGIN_Z + z * CELL
            cell = maze[z][x]["walls"]
            for d, is_wall in [("N", cell["N"]), ("W", cell["W"]), ("E", cell["E"] and x == COLS-1), ("S", cell["S"] and z == ROWS-1)]:
                if is_wall:
                    if d == "N": bounds = (px - half, pz - half, px - half + CELL + thick, pz - half + thick)
                    elif d == "W": bounds = (px - half, pz - half, px - half + thick, pz - half + CELL + thick)
                    elif d == "E": bounds = (px + CELL - half, pz - half, px + CELL - half + thick, pz - half + CELL + thick)
                    elif d == "S": bounds = (px - half, pz + CELL - half, px - half + CELL + thick, pz + CELL - half + thick)
                    
                    is_border = (d == "N" and z == 0) or (d == "W" and x == 0) or (d == "E" and x == COLS-1) or (d == "S" and z == ROWS-1)
                    height = 35 if (not is_border and random.random() < 0.15) else 100
                    col_height = 35 if height == 35 else float('inf')
                    wall_bounds.append((bounds[0], bounds[1], bounds[2], bounds[3], col_height))
                    
                    x1, z1 = bounds[0] + 0.1, bounds[1] + 0.1
                    x2, z2 = bounds[2] - 0.1, bounds[3] - 0.1
                    
                    faces = [
                        ([ (x1, height, z1), (x2, height, z1), (x2, height, z2), (x1, height, z2) ], STONE_TOP),
                        ([ (x1, 0, z2), (x2, 0, z2), (x2, height, z2), (x1, height, z2) ], STONE_SOUTH),
                        ([ (x1, 0, z1), (x2, 0, z1), (x2, height, z1), (x1, height, z1) ], STONE_NORTH),
                        ([ (x2, 0, z1), (x2, 0, z2), (x2, height, z2), (x2, height, z1) ], STONE_EAST),
                        ([ (x1, 0, z1), (x1, 0, z2), (x1, height, z2), (x1, height, z1) ], STONE_WEST)
                    ]
                    for pts, color in faces:
                        cx, cy, cz = sum(p[0] for p in pts)/4, sum(p[1] for p in pts)/4, sum(p[2] for p in pts)/4
                        static_faces.append({'pts': pts, 'color': color, 'center': (cx, cy, cz)})

def cell_center(cell):
    return np.array([ORIGIN_X + cell[0] * CELL + CELL / 2, ORIGIN_Z + cell[1] * CELL + CELL / 2], dtype=float)

# =========================================================
# ENTITIES & GAME LOGIC
# =========================================================
def spawn_single_medal():
    water_cells = set(tuple(((h["pos"] - [ORIGIN_X, ORIGIN_Z]) / CELL).astype(int)) for h in water_holes)
    medal_cells = set(tuple(((m["pos"] - [ORIGIN_X, ORIGIN_Z]) / CELL).astype(int)) for m in medals)
    avail = [(x, z) for z in range(ROWS) for x in range(COLS) if (x, z) not in [START_CELL, FINISH_CELL] and (x, z) not in water_cells and (x, z) not in medal_cells]
    
    if avail:
        cell = random.choice(avail)
        is_gold = random.random() < 0.2
        medals.append({"pos": cell_center(cell), "type": "gold" if is_gold else "silver", "value": GOLD_VALUE if is_gold else SILVER_VALUE, "collected": False})

def generate_entities():
    global water_holes, enemies, medals
    water_holes, enemies, medals = [], [], []
    avail = [(x, z) for z in range(ROWS) for x in range(COLS) if (x, z) not in [START_CELL, FINISH_CELL]]
    random.shuffle(avail)
    
    for cell in avail[:WATER_HOLE_COUNT]:
        water_holes.append({"pos": cell_center(cell), "phase": random.uniform(0, 2*math.pi)})
    avail = avail[WATER_HOLE_COUNT:]
    
    for cell in avail[:min(2 + level, 8)]:
        enemies.append({"cell": cell, "target": cell, "pos": cell_center(cell), "speed": ENEMY_SPEED + random.uniform(-10, 20), "stun": 0.0})
        
    for _ in range(3):  
        spawn_single_medal()

def reset_player():
    global position, player_z_height, player_y_vel, player_yaw
    position[:] = cell_center(START_CELL)
    player_z_height = 0.0
    player_y_vel = 0.0
    player_yaw = math.pi / 2

def generate_level():
    global collected_medals, start_time
    particles.clear()
    generate_maze()
    build_3d_walls()
    generate_entities()
    reset_player()
    collected_medals = 0
    start_time = time.time()

# =========================================================
# MAIN LOOP
# =========================================================
generate_level()
running = True

while running:
    dt = min(clock.tick(FPS) / 1000, 0.05)
    fps_factor = dt * 60
    current_time = pygame.time.get_ticks() / 1000

    # 1. Inputs
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        if event.type == pygame.MOUSEWHEEL:
            cam_dist = max(100.0, min(1000.0, cam_dist - event.y * 40))
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                if swing_timer <= 0:
                    swing_timer = 0.3
                    for e in enemies:
                        if e['stun'] <= 0 and np.linalg.norm(position - e['pos']) < BALL_RADIUS + ENEMY_RADIUS + 45:
                            e['stun'] = 5.0
                            for _ in range(15):
                                a = random.uniform(0, 2*math.pi)
                                particles.append({
                                    "x": e["pos"][0], "y": 20, "z": e["pos"][1],
                                    "vx": math.cos(a)*150, "vy": random.uniform(50, 150), "vz": math.sin(a)*150,
                                    "life": 0.5, "max": 0.5, "c": GOLD, "text": None
                                })
            elif event.button == 3: 
                for _ in range(50):
                    a = random.uniform(0, 2 * math.pi)
                    s = random.uniform(80, 250)
                    particles.append({
                        "x": position[0] + math.sin(player_yaw)*50, "y": random.uniform(30, 80), "z": position[1] + math.cos(player_yaw)*50,
                        "vx": math.cos(a)*s, "vy": random.uniform(10, 100), "vz": math.sin(a)*s,
                        "life": 1.0, "max": 1.0, "c": random.choice(FIREWORK_COLORS), "text": None
                    })
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and player_z_height == 0.0: player_y_vel = JUMP_VEL
            if event.key == pygame.K_r: score, level, levels_completed = 0, 1, 0; generate_level()

    keys = pygame.key.get_pressed()
    
    if swing_timer > 0: swing_timer -= dt
    
    if keys[pygame.K_q]: cam_yaw += TURN_SPEED * dt
    if keys[pygame.K_e]: cam_yaw -= TURN_SPEED * dt
    
    move_fwd, move_right = 0, 0
    if keys[pygame.K_w] or keys[pygame.K_UP]: move_fwd += 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]: move_fwd -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: move_right += 1
    if keys[pygame.K_a] or keys[pygame.K_LEFT]: move_right -= 1

    is_moving = False
    if move_fwd != 0 or move_right != 0:
        is_moving = True
        length = math.hypot(move_fwd, move_right)
        move_fwd /= length
        move_right /= length
        
        wx = move_fwd * math.sin(cam_yaw) + move_right * math.cos(cam_yaw)
        wz = move_fwd * math.cos(cam_yaw) - move_right * math.sin(cam_yaw)
        
        player_yaw = math.atan2(wx, wz)
        
        for axis in [0, 1]:
            new_pos = position.copy()
            new_pos[axis] += (wx if axis == 0 else wz) * BALL_SPEED * dt
            
            hit = False
            for (w_x1, w_z1, w_x2, w_z2, w_h) in wall_bounds:
                if player_z_height >= w_h: continue 
                cx = max(w_x1, min(new_pos[0], w_x2))
                cz = max(w_z1, min(new_pos[1], w_z2))
                if (new_pos[0]-cx)**2 + (new_pos[1]-cz)**2 < BALL_RADIUS**2:
                    hit = True
                    break
            
            if not hit: position[axis] = new_pos[axis]

    if is_moving: walk_phase += dt * 18
    else: walk_phase = 0.0

    # 2. Physics & Camera
    player_z_height += player_y_vel * fps_factor
    if player_z_height > 0: player_y_vel -= GRAVITY * fps_factor
    else: player_z_height, player_y_vel = 0.0, 0.0

    horizontal_dist = cam_dist * math.cos(cam_pitch)
    vertical_dist = cam_dist * math.sin(cam_pitch)
    
    target_cx = position[0] - math.sin(cam_yaw) * horizontal_dist
    target_cz = position[1] - math.cos(cam_yaw) * horizontal_dist
    target_cy = player_z_height + vertical_dist
    
    cam_x += (target_cx - cam_x) * 0.15 * fps_factor
    cam_y += (target_cy - cam_y) * 0.15 * fps_factor
    cam_z += (target_cz - cam_z) * 0.15 * fps_factor

    # 3. Entity Updates
    if player_z_height == 0.0:
        for hole in water_holes:
            if np.linalg.norm(position - hole["pos"]) < BALL_RADIUS + WATER_HOLE_RADIUS: reset_player()
            
    for e in enemies:
        if e.get("stun", 0) > 0:
            e["stun"] -= dt
            if random.random() < 0.1:
                particles.append({
                    "x": e["pos"][0] + random.uniform(-5, 5), "y": 25, "z": e["pos"][1] + random.uniform(-5, 5),
                    "vx": random.uniform(-10, 10), "vy": random.uniform(20, 40), "vz": random.uniform(-10, 10),
                    "life": 1.0, "max": 1.0, "c": WHITE, "text": "z"
                })
            continue

        d_vec = cell_center(e["target"]) - e["pos"]
        dist = np.linalg.norm(d_vec)
        if dist <= 2:
            e["pos"], e["cell"] = cell_center(e["target"]), e["target"]
            valid = []
            for d, (dx, dz, opp) in DIRECTIONS.items():
                if not maze[e["cell"][1]][e["cell"][0]]["walls"][d]:
                    nx, nz = e["cell"][0] + dx, e["cell"][1] + dz
                    if 0 <= nx < COLS and 0 <= nz < ROWS: valid.append((nx, nz))
            if valid: e["target"] = random.choice(valid)
        elif dist > 0:
            e["pos"] += (d_vec / dist) * min(e["speed"] * dt, dist)
        if player_z_height < 35.0 and np.linalg.norm(position - e["pos"]) < BALL_RADIUS + ENEMY_RADIUS: reset_player()

    for i in range(len(medals) - 1, -1, -1):
        m = medals[i]
        if not m["collected"] and player_z_height < 35.0 and np.linalg.norm(position - m["pos"]) < BALL_RADIUS + 12:
            m["collected"] = True
            score += m["value"]
            collected_medals += 1
            del medals[i]
            spawn_single_medal()

    if np.linalg.norm(position - cell_center(FINISH_CELL)) < 25 and player_z_height < 25.0:
        if collected_medals >= REQUIRED_MEDALS:
            levels_completed += 1
            generate_level()
        else: reset_player()

    for p in particles[:]:
        p["x"] += p["vx"] * dt; p["z"] += p["vz"] * dt; p["y"] += p["vy"] * dt
        if p["y"] > 0: p["vy"] -= 150 * dt
        else: p["y"], p["vy"] = 0, p["vy"] * -0.4
        p["life"] -= dt
        if p["life"] <= 0: particles.remove(p)

    # 4. RENDER SYSTEM
    cyaw, syaw = math.cos(cam_yaw), math.sin(cam_yaw)
    cpitch, spitch = math.cos(cam_pitch), math.sin(cam_pitch)
    
    def fast_3d(x, y, z):
        dx, dy, dz = x - cam_x, y - cam_y, z - cam_z
        x1 = dx * cyaw - dz * syaw
        z1 = dx * syaw + dz * cyaw
        return x1, dy * cpitch + z1 * spitch, -dy * spitch + z1 * cpitch
        
    def fast_proj(x1, y2, z2):
        if z2 <= 1.0: return None
        return WIDTH/2 + (x1/z2)*FOV, HEIGHT/2 + 100 - (y2/z2)*FOV, FOV/z2

    horizon_y = HEIGHT / 2 + 100 - math.tan(cam_pitch) * FOV
    if 0 < horizon_y < HEIGHT:
        screen.fill(SKY_COLOR)
        pygame.draw.rect(screen, GRASS_BASE, (0, horizon_y, WIDTH, HEIGHT - horizon_y))
    else: screen.fill(GRASS_BASE)

    render_queue = []
    p_depth = (position[0]-cam_x)*syaw + (position[1]-cam_z)*cyaw

    for face in static_faces:
        z_depth = (face['center'][0] - cam_x)*syaw + (face['center'][2] - cam_z)*cyaw
        if 5 < z_depth < 2500: render_queue.append({'type': 'poly', 'pts': face['pts'], 'color': face['color'], 'depth': z_depth, 'center': face['center']})

    for hole in water_holes:
        z_depth = (hole["pos"][0] - cam_x)*syaw + (hole["pos"][1] - cam_z)*cyaw
        if z_depth > 5: render_queue.append({'type': 'water', 'x': hole["pos"][0], 'z': hole["pos"][1], 'phase': hole["phase"], 'depth': z_depth})

    for e in enemies:
        is_stunned = e.get("stun", 0) > 0
        yh = 5 if is_stunned else 15 + math.sin(current_time*5+e["pos"][0])*5
        zd = (e["pos"][0]-cam_x)*syaw + (e["pos"][1]-cam_z)*cyaw
        if zd > 5: render_queue.append({'type': 'enemy', 'x': e["pos"][0], 'y': yh, 'z': e["pos"][1], 'depth': zd, 'stun': is_stunned})

    for m in medals:
        if not m["collected"]:
            yh = 10 + math.sin(current_time*3+m["pos"][0])*5
            zd = (m["pos"][0]-cam_x)*syaw + (m["pos"][1]-cam_z)*cyaw
            if zd > 5: render_queue.append({'type': 'medal', 'x': m["pos"][0], 'y': yh, 'z': m["pos"][1], 'mtype': m['type'], 'depth': zd})

    for p in particles:
        zd = (p["x"]-cam_x)*syaw + (p["z"]-cam_z)*cyaw
        if zd > 5: render_queue.append({'type': 'particle', 'data': p, 'depth': zd})

    sx, sz = cell_center(START_CELL); fx, fz = cell_center(FINISH_CELL)
    render_queue.append({'type': 'flag', 'x': sx, 'z': sz, 'is_start': True, 'depth': (sx-cam_x)*syaw + (sz-cam_z)*cyaw})
    render_queue.append({'type': 'flag', 'x': fx, 'z': fz, 'is_start': False, 'depth': (fx-cam_x)*syaw + (fz-cam_z)*cyaw})

    if p_depth > 5: render_queue.append({'type': 'stickman', 'x': position[0], 'y': player_z_height, 'z': position[1], 'yaw': player_yaw, 'phase': walk_phase, 'depth': p_depth, 'swing': swing_timer})

    render_queue.sort(key=lambda item: item['depth'], reverse=True)

    for item in render_queue:
        if item['type'] == 'poly':
            proj_pts = []
            for pt in item['pts']:
                proj = fast_proj(*fast_3d(*pt))
                if proj: proj_pts.append((proj[0], proj[1]))
            if len(proj_pts) == 4:
                pygame.draw.polygon(screen, item['color'], proj_pts)
                pygame.draw.polygon(screen, BLACK, proj_pts, 1)
                
        elif item['type'] == 'stickman':
            lines, joints, head, scale, bat_line = get_stickman_lines(item['x'], item['y'], item['z'], item['yaw'], item['phase'], item['swing'])
            
            for p1, p2 in lines:
                pr1, pr2 = fast_proj(*fast_3d(*p1)), fast_proj(*fast_3d(*p2))
                if pr1 and pr2: pygame.draw.line(screen, BLACK, (pr1[0], pr1[1]), (pr2[0], pr2[1]), max(1, int(3 * scale * pr1[2])))
            
            b1, b2 = fast_proj(*fast_3d(*bat_line[0])), fast_proj(*fast_3d(*bat_line[1]))
            if b1 and b2: pygame.draw.line(screen, BAT_BROWN, (b1[0], b1[1]), (b2[0], b2[1]), max(2, int(6 * scale * b1[2])))

            for j in joints:
                pr = fast_proj(*fast_3d(*j))
                if pr: pygame.draw.circle(screen, BLACK, (int(pr[0]), int(pr[1])), max(1, int(3 * scale * pr[2])))
            
            pr_h = fast_proj(*fast_3d(*head))
            if pr_h:
                pygame.draw.circle(screen, WHITE, (int(pr_h[0]), int(pr_h[1])), max(2, int(7 * scale * pr_h[2])))
                pygame.draw.circle(screen, BLACK, (int(pr_h[0]), int(pr_h[1])), max(2, int(7 * scale * pr_h[2])), max(1, int(2 * scale * pr_h[2])))

        elif item['type'] in ['enemy', 'medal', 'particle']:
            y = item.get('y', 0)
            if item['type'] == 'particle': x, y, z = item['data']['x'], item['data']['y'], item['data']['z']
            else: x, z = item['x'], item['z']
            
            proj = fast_proj(*fast_3d(x, y, z))
            if proj:
                sx, sy, sc = proj
                if item['type'] == 'enemy':
                    if item.get('stun'):
                        bw, bh = 22*sc, 10*sc
                        pygame.draw.ellipse(screen, BIRD_BODY, (sx - bw/2, sy - bh/2 + 10*sc, bw, bh))
                        pygame.draw.circle(screen, BIRD_BODY, (sx + 8*sc, sy + 5*sc), max(2, int(8*sc)))
                        pygame.draw.circle(screen, WHITE, (sx + 10*sc, sy + 7*sc), max(1, int(2*sc)))
                    else:
                        bw, bh = 22*sc, 16*sc
                        pygame.draw.ellipse(screen, BIRD_BODY, (sx - bw/2, sy - bh/2, bw, bh))
                        wo = int(math.sin(current_time * 9 + x) * 3 * sc)
                        pygame.draw.ellipse(screen, BIRD_WING, (sx - 14*sc, sy - 12*sc - wo, 14*sc, 10*sc))
                        pygame.draw.ellipse(screen, BIRD_WING, (sx, sy - 12*sc + wo, 14*sc, 10*sc))
                        pygame.draw.circle(screen, BIRD_BODY, (sx + 8*sc, sy - 5*sc), max(2, int(8*sc)))
                        pygame.draw.circle(screen, WHITE, (sx + 10*sc, sy - 7*sc), max(1, int(2*sc)))
                
                elif item['type'] == 'medal':
                    col, lgt = (RED, (255, 100, 100)) if item['mtype'] == "silver" else (GOLD, (255, 240, 100))
                    pygame.draw.circle(screen, col, (int(sx), int(sy)), max(2, int(10*sc)))
                    pygame.draw.circle(screen, lgt, (int(sx - 3*sc), int(sy - 3*sc)), max(1, int(3*sc)))
                
                elif item['type'] == 'particle':
                    p = item['data']
                    alpha = max(0, p["life"] / p["max"])
                    if p.get("text"):
                        txt = small_font.render(p["text"], True, WHITE)
                        txt.set_alpha(int(255 * alpha))
                        screen.blit(txt, (int(sx), int(sy)))
                    else:
                        pygame.draw.circle(screen, tuple(int(c * alpha) for c in p["c"]), (int(sx), int(sy)), max(1, int(4 * sc * alpha)))

        elif item['type'] == 'water':
            proj = fast_proj(*fast_3d(item['x'], 0, item['z']))
            if proj:
                sx, sy, sc = proj
                rip = math.sin(current_time * 3 + item['phase']) * 2 * sc
                pygame.draw.ellipse(screen, WATER, (sx - 20*sc, sy - 15*sc, 40*sc, 30*sc))
                pygame.draw.ellipse(screen, (55, 175, 220), (sx - 12*sc - rip/2, sy - 8*sc - rip/2, 24*sc + rip, 16*sc + rip), max(1, int(2*sc)))

        elif item['type'] == 'flag':
            bp, tp = fast_proj(*fast_3d(item['x'], 0, item['z'])), fast_proj(*fast_3d(item['x'], 80, item['z']))
            if bp and tp:
                pygame.draw.line(screen, (90, 65, 35), (bp[0], bp[1]), (tp[0], tp[1]), max(2, int(4 * tp[2])))
                wave = math.sin(current_time * 3) * 6 * tp[2]
                pts = [(tp[0], tp[1] + 5*tp[2]), (tp[0] + 25*tp[2], tp[1] + 15*tp[2] + wave), (tp[0], tp[1] + 25*tp[2])]
                pygame.draw.polygon(screen, START_GREEN if item['is_start'] else RED, pts)

    # 5. FIXED TOP-LEFT UI BOX
    ui_rect = pygame.Rect(10, 10, 240, 140)
    pygame.draw.rect(screen, (20, 65, 32), ui_rect)
    pygame.draw.rect(screen, (80, 150, 75), ui_rect, 3)
    
    screen.blit(font.render(f"SCORE: {score}", True, WHITE), (25, 20))
    screen.blit(font.render(f"APPLES: {collected_medals}/{REQUIRED_MEDALS}", True, (255, 130, 130)), (25, 50))
    screen.blit(font.render(f"LEVELS CLEARED: {levels_completed}", True, WHITE), (25, 80))
    
    elapsed = time.time() - start_time
    screen.blit(font.render(f"TIME: {int(elapsed//60):02}:{int(elapsed%60):02}", True, WHITE), (25, 110))
    
    # Center: Compass Arrow
    nearest_m = None
    min_d = float('inf')
    for m in medals:
        if not m["collected"]:
            d = math.hypot(m["pos"][0] - position[0], m["pos"][1] - position[1])
            if d < min_d:
                min_d = d
                nearest_m = m
                
    if nearest_m:
        dx = nearest_m["pos"][0] - position[0]
        dz = nearest_m["pos"][1] - position[1]
        
        yaw_diff = math.atan2(dx, dz) - cam_yaw
        theta = yaw_diff - math.pi/2  
        
        cx, cy = WIDTH // 2, 50
        pygame.draw.circle(screen, (10, 45, 15), (cx, cy), 25)
        pygame.draw.circle(screen, (80, 150, 75), (cx, cy), 25, 3)
        
        tip = (cx + math.cos(theta)*18, cy + math.sin(theta)*18)
        bl = (cx + math.cos(theta + 2.5)*15, cy + math.sin(theta + 2.5)*15)
        bc = (cx + math.cos(theta + math.pi)*5, cy + math.sin(theta + math.pi)*5)
        br = (cx + math.cos(theta - 2.5)*15, cy + math.sin(theta - 2.5)*15)
        
        pygame.draw.polygon(screen, RED, [tip, bl, bc, br])
        pygame.draw.polygon(screen, WHITE, [tip, bl, bc, br], 1)
        
        compass_bg = pygame.Rect(cx - 75, cy + 30, 150, 25)
        pygame.draw.rect(screen, (20, 65, 32), compass_bg)
        pygame.draw.rect(screen, (80, 150, 75), compass_bg, 2)
        screen.blit(small_font.render("NEAREST APPLE", True, GOLD), (cx - 65, cy + 32))

    # Bottom: Controls Map
    ctrl_text = small_font.render("L-CLICK: BAT (STUN)   R-CLICK: FIREWORKS   Q/E: CAM   WHEEL: ZOOM", True, WHITE)
    ctrl_rect = ctrl_text.get_rect(center=(WIDTH // 2, HEIGHT - 20))
    pygame.draw.rect(screen, (20, 65, 32), ctrl_rect.inflate(20, 10))
    pygame.draw.rect(screen, (80, 150, 75), ctrl_rect.inflate(20, 10), 2)
    screen.blit(ctrl_text, ctrl_rect)

    pygame.display.flip()

pygame.quit()