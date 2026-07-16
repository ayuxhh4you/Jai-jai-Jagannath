# 🛕 Jai Jai Jagannath

<div align="center">

![Jai Jagannath](assets/new_reference.png)

### A cinematic, fullscreen Jagannath sketch-reveal experience built with Python

Watch the artwork emerge from a pencil sketch, transform into vibrant colour, and finish with a glowing **Final Darshan** surrounded by drifting clouds and devotional particles.

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pillow](https://img.shields.io/badge/Pillow-10%2B-FFD43B?style=for-the-badge&logo=python&logoColor=black)](https://pypi.org/project/pillow/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-5B5BFF?style=for-the-badge)](#requirements)
[![License](https://img.shields.io/badge/License-Personal%20Project-FF8C42?style=for-the-badge)](#license)

**जय जगन्नाथ • Jai Jagannath**

</div>

---

## ✨ About the Project

**Jai Jai Jagannath** is an immersive desktop animation created by **DcodeVerse** using Tkinter and Pillow. It turns a single devotional image into a responsive three-stage visual presentation that automatically adapts to the screen resolution.

The entire experience is generated locally—no browser, internet connection, API key, or external service is required.

## 🌟 Experience Highlights

- ✏️ **Pencil Sketch Reveal** — the original artwork gradually appears as a detailed sketch.
- 🎨 **Colour Transformation** — colour spreads through the sketch using a tile-based reveal.
- 🙏 **Final Darshan** — the completed image is presented with a soft pulsing glow.
- ☁️ **Animated Clouds** — layered clouds move independently for a gentle parallax effect.
- ✨ **Devotional Particles** — floating lights add life and atmosphere to the final scene.
- 🌌 **Cinematic Background** — blue gradients, radial illumination, mandala rings, and stars.
- 📊 **Live Progress Display** — stage names and overall completion are always visible.
- 🖥️ **Resolution-Aware Layout** — artwork, typography, and effects scale to the display.
- ⏱️ **Adjustable Animation Speed** — slow down or speed up the complete presentation live.
- 🔁 **Instant Replay** — restart the experience without closing the application.

## 🎬 Animation Stages

| Stage | Experience | What Happens |
|:---:|---|---|
| **1** | Pencil Sketch | A diagonal tile reveal builds the monochrome sketch progressively. |
| **2** | Colour Reveal | The original colours emerge outward across the completed sketch. |
| **3** | Final Darshan | The finished artwork glows while clouds and particles continue moving. |

## 🎮 Controls

| Key | Action |
|:---:|---|
| `Space` | Pause or resume the animation |
| `R` | Replay from the beginning |
| `+` | Add more time and slow the animation |
| `-` | Reduce time and speed up the animation |
| `F` | Toggle fullscreen mode |
| `Esc` | Exit the application |

## 🚀 Quick Start

### Option 1 — One-click launch on Windows

1. Download or clone this repository.
2. Install the dependency once with `pip install -r requirements.txt`.
3. Double-click **`START_PROJECT.bat`**.

### Option 2 — Run from a terminal

```bash
git clone https://github.com/ayuxhh4you/Jai-jai-Jagannath.git
cd Jai-jai-Jagannath
python -m pip install -r requirements.txt
python main.py
```

> On some systems, use `python3` instead of `python`.

## ✅ Requirements

- **Python 3.9 or newer**
- **Tkinter** (included with the standard Python installer on Windows and macOS)
- **Pillow 10.0.0 or newer**
- A graphical desktop environment

On Debian or Ubuntu, install Tkinter separately if it is unavailable:

```bash
sudo apt install python3-tk
```

## 📁 Project Structure

```text
Jai-jai-Jagannath/
├── assets/
│   └── new_reference.png   # Source devotional artwork
├── main.py                 # Animation engine and desktop interface
├── requirements.txt        # Python dependency list
├── START_PROJECT.bat       # One-click Windows launcher
└── README.md               # Project documentation
```

## 🧠 How It Works

The app prepares the reference image with Pillow, derives a high-contrast edge layer for the pencil effect, and divides both versions into ordered tiles. Tkinter displays newly composed frames in a fullscreen canvas while Pillow renders the gradients, sketch layers, glow, particles, clouds, text, and progress interface.

The animation is deterministic: seeded tile ordering and particle placement make every replay feel consistent while the moving effects remain fluid.

## 🛠️ Troubleshooting

### `ModuleNotFoundError: No module named 'PIL'`

Install the required package:

```bash
python -m pip install -r requirements.txt
```

### `No module named 'tkinter'`

Tkinter is normally installed with Python on Windows. Re-run the Python installer and enable **tcl/tk and IDLE**, or install `python3-tk` through your Linux package manager.

### The app opens on the wrong display or fullscreen is inconvenient

Press `F` to leave fullscreen mode. Press it again to return.

### The animation feels too fast or too slow

Use `+` to slow the process down and `-` to speed it up. The current speed appears briefly on screen.

## 🤝 Contributing

Ideas, improvements, and respectful contributions are welcome. Fork the repository, create a feature branch, commit your changes, and open a pull request describing what you improved.

## 💛 Acknowledgements

Created with devotion and code by **DcodeVerse**. Dedicated to **Lord Jagannath** and everyone celebrating the spirit of Rath Yatra.

## 📜 License

This is a personal creative project. The included devotional artwork remains subject to its original ownership and usage rights. If you reuse or distribute the project, please ensure that you have permission to use the image asset.

---

<div align="center">

### 🙏 जय जगन्नाथ 🙏

If this project brought you joy, consider giving the repository a ⭐.

</div>
