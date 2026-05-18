# 🎬 Physics Sandbox: Dynamic Bouncing Ball with Telemetry & Particles

A premium, physics-informed vector animation built using **Manim (Community Edition)** of a ball bouncing across a horizontal glowing platform with decreasing peak heights (energy decay) and real-time scientific telemetry dashboards.

![Preview](media/videos/bouncing_ball/1080p60/bouncing_ball.mp4)

---

## 🚀 Key Features

### 📊 Real-Time Scientific Dashboard Cockpit
- **Flight Telemetry Console (Top-Left)**:
  - **Live Timer**: Shows elapsed time in seconds ($t$).
  - **Instantaneous Speedometer**: Displays 2D speed ($v$) in real time (m/s) computed via derivative tangents along the Bezier flight paths.
  - **Odometer Gauge**: Tracks total 2D path length traveled, computed using a high-precision 2,000-step path integral lookup table initialized at startup.
- **Mechanical Energy Console (Top-Center-Left)**:
  - Dual vertical bar visualizations depicting the real-time conservation and conversion of energy between **Potential Energy (PE)** ($mgh$) and **Kinetic Energy (KE)** ($\frac{1}{2}mv^2$) as the ball rises and falls.

### 📐 Holographic Overlays & Visual Metrics
- **Trajectory Arc Preview**: A dashed cyan holographic parabola projected ahead of the ball, dynamically slicing and shrinking as the ball moves forward to show the remaining path of the current flight.
- **Gravity Vector Arrow**: A bright neon-green downward vector arrow attached to the ball showing constant gravitational pull.
- **Apex Height & Drop Indicators**: Bold high-contrast peak markers showing the height at each apex, alongside drop indicators ($\Delta h$) showing the energy decay from the previous bounce.
- **Cumulative Trail Dots**: Faded persistent orange dots left on the platform at each exact contact point to mark historical impact coordinates.
- **Bounce Counter**: A dedicated top-right dashboard keeping track of completed bounces.

### 💥 High-Fidelity Physics & Particles
- **Radial Particle Spark Engine**: Spawns 10 bright multi-colored sparks on every single impact that expand outward, accelerate downward under gravity, fade out linearly, and are dynamically garbage-collected.
- **Cartesian Squash & Stretch**: Highly organic, cartoony shape deformations (horizontal elongation on descents, vertical stretching on ascents, and compressed pancake squashing pinned to the ground on impact).

---

## 🛠️ How to Run the Animation

### Prerequisites
Make sure you have Python and **Manim (Community Edition)** installed:
```bash
pip install manim numpy
```

### Render Commands
Run these commands from the root directory of this repository:

1. **For High-Quality Production Export (1080p60)**:
   ```bash
   python -m manim bouncing_ball.py BouncingBall -o bouncing_ball.mp4 --media_dir ./media -qh
   ```
2. **For Fast Low-Quality Preview (480p15)**:
   ```bash
   python -m manim -ql bouncing_ball.py BouncingBall -o bouncing_ball_preview.mp4 --media_dir ./media
   ```

---

## 📂 Project Structure
- `bouncing_ball.py`: Core Manim script containing all Bezier formulas, updaters, particle classes, and dashboards.
- `media/`: Contains rendered MP4 video outputs and preview files.
