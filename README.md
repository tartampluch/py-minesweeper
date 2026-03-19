# Py-Minesweeper 💣

A classic Minesweeper clone built entirely in Python using the [Flet](https://flet.dev/) UI framework. 

This repository is an **educational project** created to test **AI vibe coding**. It was coded with the help of **Gemini Pro** to explore how well an AI can architect software, implement classic algorithms, and manage asynchronous state within a modern graphical interface.

## ✨ Features

* **3 Classic Difficulties:** Beginner (9x9), Intermediate (16x16), and Expert (16x30).
* **100% Safe First Click:** The game guarantees that the first clicked cell (and its immediate neighbors) is always empty, triggering an immediate and satisfying opening of the grid.
* **Asynchronous Timer:** A real-time timer that runs in the background without blocking the user interface.
* **Flag Management:** Right-click to place a flag, featuring a real-time remaining mines counter.

## 🏗️ Architecture & Educational Concepts

This project goes beyond a simple "working script" and implements several important design patterns and algorithmic concepts:

### 1. Separation of Concerns
The game logic is strictly separated from the construction of the user interface.
* **Data State:** A `@dataclass` named `Cell` stores the pure state of each cell (mine, revealed, flagged, adjacent count). This avoids using complex dictionaries or hard-to-maintain tuples.
* **Controller (`MinesweeperGame`):** Manages the business logic (generation, clicks, win conditions) and safely synchronizes the UI (`update_ui()`).

### 2. Iterative Flood Fill Algorithm (DFS)
When a player clicks on an empty cell (0 adjacent mines), the game must reveal all connected empty cells.
* **The Recursion Problem:** A classic recursive approach quickly hits Python's recursion depth limit (`RecursionError`) on large grids (like the Expert level).
* **The Solution:** The game uses an **iterative stack-based approach**. This is a Depth-First Search (DFS) that is robust, memory-optimized, and will never crash regardless of the grid size.

### 3. Asynchronous Tasks (Asyncio & Flet)
The game's timer utilizes Flet's asynchronous capabilities (`page.run_task`) combined with `asyncio.sleep(1)`. A `game_session_id` system prevents task conflicts or overlapping timers if the player frantically clicks the "New Game" button.

### 4. UI Optimization & Python Pitfalls
* **Surgical Updates:** Instead of clearing and rebuilding the `GridView` controls on every click (which is highly performance-intensive), the code maintains a 2D matrix reference of the `ft.Image` objects. Only the `.src` attribute is updated during a state change.
* **The *Late-Binding Closures* Pitfall:** During grid construction, click events use `lambda` functions. To prevent all gesture detectors from pointing to the last coordinates of the `for` loop, the code uses the default argument technique (`lambda _, r=row, c=col: ...`), freezing the coordinates at the exact moment of iteration.

## 🚀 Installation & Usage

It is recommended to use a virtual environment so your system's Python packages remain untouched.

1. Clone this repository and navigate to the directory:
   ```bash
   git clone https://github.com/tartampluch/py-minesweeper.git
   cd py-minesweeper
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   * **On Windows:**
     ```cmd
     venv\Scripts\activate
     ```
   * **On macOS and Linux:**
     ```bash
     source venv/bin/activate
     ```

4. Install the required dependencies:
   ```bash
   pip install flet
   ```

5. Run the game (make sure your `assets/` folder with the SVG files is in the root directory):
   ```bash
   python main.py
   ```

## 📄 License

**The Unlicense**

This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any
means.

In jurisdictions that recognize copyright laws, the author or authors
of this software dedicate any and all copyright interest in the
software to the public domain. We make this dedication for the benefit
of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of
relinquishment in perpetuity of all present and future rights to this
software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to [http://unlicense.org/](http://unlicense.org/)
