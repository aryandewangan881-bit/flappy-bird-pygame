# Flappy Bird — Python & Pygame

A modular, object-oriented **Flappy Bird** arcade game built with **Python** and **Pygame**, featuring frame-rate-independent delta-time physics, pixel typography, sound effects, persistent high-score tracking, and a complete state machine (`Ready` → `Playing` → `Game Over` → Instant Restart).

---

## ✨ Features

- **Modular OOP Architecture:** Cleanly separated into `game.py` (loop, states, scoring, audio), `bird.py` (player sprite, gravity, wing animation, tilt rotation), and `pipe.py` (scrolling pipe pairs, gap randomization, pass detection).
- **Smooth Delta-Time Physics:** Frame-rate-independent movement with `dt` clamping so physics stay consistent across displays.
- **Complete Game Loop:** Ready screen with bobbing bird animation, active gameplay with real-time score counter, Game Over summary panel, and one-key restart.
- **Persistent High Score:** Automatically saves your best score locally in `high_score.txt`.
- **Sound Effects & Pixel UI:** Plays flap, score, and collision SFX (`assets/sfx/`) with graceful fallback if no audio device is detected, paired with a retro pixel font (`assets/font.ttf`).
- **Multiple Controls:** Supports keyboard (`Space`, `Up Arrow`, `Enter`, `R`) and mouse click.

---

## 🛠️ Tech Stack

| Category | Technology |
| --- | --- |
| Language | Python 3.8+ (tested on Python 3.12) |
| Game Framework | Pygame 2.x (tested on Pygame 2.6.0) |
| Architecture | Object-Oriented Programming (OOP), Finite State Machine |
| Physics & Timing | Delta-time (`time.perf_counter`) kinematics, forgiving hitbox collision |
| Audio & Assets | `pygame.mixer` WAV SFX, PNG sprites, TrueType pixel font |

---

## 🎮 Controls

| Action | Input |
| --- | --- |
| Start / Flap | `Space`, `Up Arrow`, `Enter`, or Left Mouse Click |
| Restart after Game Over | `R`, `Enter`, `Space`, or Left Mouse Click |
| Quit | `Esc` or close window |

---

## 📂 Project Structure

```text
flappy-bird-pygame/
├── assets/
│   ├── sfx/
│   │   ├── dead.wav
│   │   ├── flap.wav
│   │   ├── score.mp3
│   │   └── score.wav
│   ├── bg.png
│   ├── birddown.png
│   ├── birdup.png
│   ├── font.ttf
│   ├── ground.png
│   ├── pipedown.png
│   └── pipeup.png
├── bird.py              # Bird sprite, delta-time gravity, wing animation, tilt
├── pipe.py              # Pipe pair generation, movement, collision & score flag
├── game.py              # Main game loop, states, UI overlays, audio, high score
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+** installed on your system
- **pip** package manager

### Installation & Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/aryandewangan881-bit/flappy-bird-pygame.git
   cd flappy-bird-pygame
   ```

2. **(Recommended) Create a virtual environment**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the game**
   ```bash
   python game.py
   ```

---

## 🔧 Configuration

Key gameplay parameters can be tuned at the top of `game.py` and `bird.py`:

- `MOVE_SPEED` — horizontal scroll speed for ground and pipes (default `240.0` px/s)
- `PIPE_SPAWN_INTERVAL` — seconds between pipe pairs (default `1.55` s)
- `gravity` / `flap_velocity` in `bird.py` — controls flight feel and arc
- `gap` in `pipe.py` — vertical opening between top and bottom pipes (default `190` px)

---

## 🧩 What Was Improved

Starting from a base Pygame sprite/asset starter (`flappy-bird-pygame-master`), the project was upgraded to a complete playable game:

- Wired up the previously unused **score counter**, **pixel font (`font.ttf`)**, and **sound effects (`flap.wav`, `score.wav`, `dead.wav`)**
- Added **Ready**, **Playing**, and **Game Over** states with instant restart (`R` / `Enter` / Click)
- Fixed frame-rate-dependent jump velocity using true delta-time integration and `dt` clamping
- Added **tilt rotation**, **forgiving hitbox inflation**, and **persistent high-score saving**
- Added `requirements.txt` (UTF-8), `.gitignore`, and compatibility-safe surface scaling for Pygame 2.x

---

## 🔮 Future Improvements

- Add progressive difficulty scaling (faster pipes / tighter gaps as score increases)
- Add pause/resume (`P`) and mute/unmute (`M`) toggles
- Add medal tiers on the Game Over panel (Bronze / Silver / Gold / Platinum)
- Package standalone executable with PyInstaller

---

## 📝 Attribution

Base game sprite/audio assets and initial modular skeleton originated from a community `flappy-bird-pygame-master` archive; game loop completion, physics fixes, scoring, audio integration, UI overlays, and documentation updated for this repository.
