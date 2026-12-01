# 🏃‍♂️ Advanced 3D Stickman Adventure (Solid Walls)

A custom-built 3D maze exploration and action game written entirely in Python using **Pygame** and **NumPy**. Navigate procedurally generated 3D stone mazes, collect apples (medals), jump over low walls and water hazards, and fend off patrolling enemies using your trusty wooden bat!

---

## 🎮 Gameplay & Objectives

1. **Explore the Maze:** You start at the **Green Flag** on the left side of a $21 \times 13$ procedurally generated maze.
2. **Collect Apples:** Gather at least **10 Apples** scattered throughout the maze.
   - **Red Apples (Silver Tier):** Worth **50 points** (80% spawn chance).
   - **Golden Apples (Gold Tier):** Worth **100 points** (20% spawn chance).
   - *Note:* Up to 3 apples exist on the map at once; collecting one immediately spawns another in a valid, hazard-free cell.
3. **Use the Compass:** A dynamic 3D-aware compass at the top-center of the screen always points toward the nearest apple relative to your current camera angle.
4. **Reach the Exit:** Once you have collected 10 apples, make your way to the **Red Finish Flag** on the far right side of the maze to advance to the next level.
   - ⚠️ **Warning:** Touching the Finish Flag *before* collecting 10 apples will reset your position back to the start!

---

## 🕹️ Controls

| Input | Action |
| :--- | :--- |
| **`W` / `A` / `S` / `D`** or **Arrow Keys** | Move Stickman (relative to camera direction) |
| **`SPACE`** | Jump (used to clear water holes, enemies, and low walls) |
| **`Left-Click`** | Swing Wooden Bat (stuns nearby enemies for 5 seconds) |
| **`Right-Click`** | Launch celebratory 3D Fireworks |
| **`Q` / `E`** | Rotate Camera Yaw (Left / Right) |
| **`Mouse Scroll Wheel`** | Zoom Camera In / Out |
| **`R`** | Reset Score, Level, and regenerate the maze |

---

## ⚠️ Hazards & Entities

- **Solid & Low Walls:** 
  - Standard maze walls are **100 units tall** and impassable.
  - Approximately **15% of interior walls** are generated as **low walls (35 units tall)**, allowing skilled players to jump directly over them to create shortcuts!
- **Water Holes (9 per level):**
  - Animated rippling water puddles placed randomly in maze cells. Touching the ground inside a water hole resets you to the starting flag—jump over them to stay dry!
- **Patrolling Birds (Enemies):**
  - Dark animated birds patrol the corridors of the maze. The number of enemies scales with your current level ($\min(2 + \text{level}, 8)$).
  - **Combat:** Swinging your bat (`Left-Click`) within range stuns a bird for **5.0 seconds**, knocking it to the ground with floating `"z"` sleep particles so you can safely pass.
  - Touching an active bird (below jump height) sends you back to the start.

---

## 🛠️ Technical Architecture

This project implements a **software-rendered 3D projection engine** from scratch without OpenGL or external 3D libraries:

- **Procedural Maze Generation:** Uses a randomized Depth-First Search (recursive backtracker) algorithm to carve guaranteed solvable paths across a grid, then converts wall segments into 3D bounding boxes and shaded 5-sided rectangular prisms (Top, North, South, East, West).
- **Custom 3D Projection & Painter's Algorithm:** 
  - Transforms world coordinates into camera space using yaw and pitch rotation matrices (`fast_3d`), then applies perspective projection (`fast_proj`).
  - Uses a depth-sorted `render_queue` (Painter's Algorithm) to accurately layer walls, shadows/puddles, particles, flags, enemies, and the player.
- **Procedural Skeletal Animation:** The player character (`get_stickman_lines`) is dynamically rigged with 15 articulated joints (head, neck, pelvis, shoulders, elbows, hands, hips, knees, feet) plus a swinging bat, animated via sinusoidal walk cycles and swing interpolation.
- **Physics & Collision Detection:**
  - Frame-rate independent movement (`dt`) with smooth exponential camera damping.
  - Circle-vs-AABB (Axis-Aligned Bounding Box) sliding collision detection with Z-height awareness for jumping over low obstacles.
- **3D Particle System:** Supports gravity, ground-bouncing physics, alpha fading, and floating text particles (used for bat impact sparks, enemy stun `"z"`s, and right-click fireworks).

---

## 🚀 Installation & Running

### Prerequisites
- **Python 3.8+**
- **Pygame** and **NumPy**

### Setup
1. Install the required dependencies:
   ```bash
   pip install pygame numpy
   ```
2. Save the game script as `stickman_adventure.py`.
3. Run the game:
   ```bash
   python stickman_adventure.py
   ```