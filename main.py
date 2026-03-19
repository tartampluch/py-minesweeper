"""
Minesweeper Game using Flet.
Demonstrates grid-based logic, iterative Flood Fill algorithm, asynchronous
task management for timers, and separation of game state from UI.
"""

import asyncio
import random
from dataclasses import dataclass
from typing import List, Tuple

import flet as ft


TITLE = "Minesweeper"
READY_STATUS = "Ready"
NEW_GAME_BUTTON_TEXT = "New Game"
WINNER_MESSAGE = "WINNER!"
GAME_OVER_MESSAGE = "GAME OVER!"
GRID_INFO_TEMPLATE = "Grid: {cols}x{rows}"
FLAGS_TEMPLATE = "Flags: {count}"

IMAGE_HIDDEN = "hidden.svg"
IMAGE_FLAG = "flag.svg"
IMAGE_MINE = "mine.svg"


DIFFICULTIES = {
    "Beginner": (9, 9, 10),
    "Intermediate": (16, 16, 40),
    "Expert": (16, 30, 99),
}


@dataclass
class Cell:
    """
    Represents a single cell on the Minesweeper board.
    Using a dataclass keeps the state clean and avoids using complex
    data structures to track multiple boolean properties.
    """
    is_mine: bool = False
    is_revealed: bool = False
    is_flagged: bool = False
    adjacent_mines: int = 0


class MinesweeperGame:
    """Manages the Minesweeper game state and UI logic."""

    def __init__(self, page: ft.Page) -> None:
        """Initializes the game controller and Flet UI components."""
        self.page = page

        self.current_difficulty = next(iter(DIFFICULTIES))
        self.num_rows, self.num_cols, self.num_mines = DIFFICULTIES[
            self.current_difficulty
        ]
        self.board: List[List[Cell]] = []

        # Retaining direct references to Flet controls prevents clearing
        # and rebuilding the entire GridView on every click.
        self.ui_images: List[List[ft.Image]] = []

        self.is_game_over = False
        self.is_first_click = True
        self.is_playing = False
        self.game_session_id = 0
        self.time_elapsed = 0
        self.flags_placed = 0

        self.status_text = ft.Text(
            READY_STATUS,
            size=18,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
        )

        self.flags_text = ft.Text(
            FLAGS_TEMPLATE.format(count=0),
            size=14,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.GREY_700,
        )

        self.info_text = ft.Text(
            size=14,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.GREY_700,
        )

        # GridView is optimized for 2D layouts. child_aspect_ratio forces
        # cells to remain perfectly square regardless of screen size.
        self.grid_view = ft.GridView(
            expand=True,
            runs_count=self.num_cols,
            spacing=0,
            run_spacing=0,
            child_aspect_ratio=1.0,
        )

        self.grid_container = ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
        )

    def _get_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Returns valid adjacent cell coordinates."""
        neighbors = []
        for r_off in [-1, 0, 1]:
            for c_off in [-1, 0, 1]:
                if r_off == 0 and c_off == 0:
                    continue

                n_row, n_col = row + r_off, col + c_off

                if 0 <= n_row < self.num_rows and 0 <= n_col < self.num_cols:
                    neighbors.append((n_row, n_col))
        return neighbors

    def initialize_board_data(self) -> None:
        """Resets the internal board logic for a new game."""
        settings = DIFFICULTIES[self.current_difficulty]
        self.num_rows, self.num_cols, self.num_mines = settings

        self.is_game_over = False
        self.is_first_click = True
        self.is_playing = False
        self.game_session_id += 1
        self.time_elapsed = 0
        self.flags_placed = 0

        # Using list comprehension creates independent Cell objects.
        self.board = [
            [Cell() for _ in range(self.num_cols)]
            for _ in range(self.num_rows)
        ]

        self.flags_text.value = FLAGS_TEMPLATE.format(count=self.num_mines)
        self.status_text.value = READY_STATUS
        self.status_text.color = None
        self.info_text.value = GRID_INFO_TEMPLATE.format(
            cols=self.num_cols, rows=self.num_rows
        )

    def place_mines(self, safe_row: int, safe_col: int) -> None:
        """
        Randomly distributes mines. Ensures the first clicked cell
        and its immediate neighbors are completely safe to guarantee an
        immediate opening via the Flood Fill algorithm.
        """
        safe_zone = set(self._get_neighbors(safe_row, safe_col))
        safe_zone.add((safe_row, safe_col))

        mines_placed = 0
        while mines_placed < self.num_mines:
            r = random.randint(0, self.num_rows - 1)
            c = random.randint(0, self.num_cols - 1)

            if (r, c) in safe_zone:
                continue

            if not self.board[r][c].is_mine:
                self.board[r][c].is_mine = True
                mines_placed += 1

        self.calculate_all_adjacent_mines()

    def calculate_all_adjacent_mines(self) -> None:
        """Pre-calculates the mine counts for every empty cell."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                if not self.board[row][col].is_mine:
                    mines = sum(
                        1 for nr, nc in self._get_neighbors(row, col)
                        if self.board[nr][nc].is_mine
                    )
                    self.board[row][col].adjacent_mines = mines

    def reveal_cell(self, start_row: int, start_col: int) -> None:
        """
        Reveals a cell using an iterative Flood Fill algorithm (DFS).
        Using a stack prevents recursion depth limits on large boards.
        """
        stack = [(start_row, start_col)]

        while stack:
            row, col = stack.pop()
            cell = self.board[row][col]

            if cell.is_revealed or cell.is_flagged:
                continue

            cell.is_revealed = True

            # Spread outward if the cell is completely empty
            if cell.adjacent_mines == 0 and not cell.is_mine:
                for n_row, n_col in self._get_neighbors(row, col):
                    stack.append((n_row, n_col))

    def _get_image_src(self, cell: Cell) -> str:
        """Determines the correct SVG based on cell state."""
        if cell.is_revealed:
            if cell.is_mine:
                return IMAGE_MINE
            return f"{cell.adjacent_mines}.svg"

        return IMAGE_FLAG if cell.is_flagged else IMAGE_HIDDEN

    def update_ui(self) -> None:
        """Synchronizes the visual Flet grid with the logical board."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                cell = self.board[row][col]
                img = self.ui_images[row][col]
                img.src = self._get_image_src(cell)

        remaining_flags = self.num_mines - self.flags_placed
        self.flags_text.value = FLAGS_TEMPLATE.format(count=remaining_flags)
        self.page.update()

    async def _run_timer(self, session_id: int) -> None:
        """Background task updating the timer every second."""
        while self.is_playing and self.game_session_id == session_id:
            await asyncio.sleep(1)
            # Ensure the state hasn't changed during the sleep yield
            if self.is_playing and self.game_session_id == session_id:
                self.time_elapsed += 1
                self.status_text.value = f"Time: {self.time_elapsed:03d}"
                self.page.update()

    def handle_click(self, row: int, col: int) -> None:
        """Handles primary click (left click) logic."""
        if self.is_game_over or self.board[row][col].is_flagged:
            return

        if self.is_first_click:
            self.place_mines(row, col)
            self.is_first_click = False
            self.is_playing = True
            self.page.run_task(self._run_timer, self.game_session_id)

        if self.board[row][col].is_mine:
            self.trigger_game_over(won=False)
        else:
            self.reveal_cell(row, col)
            if self.check_win_condition():
                self.trigger_game_over(won=True)

        self.update_ui()

    def handle_right_click(self, row: int, col: int) -> None:
        """Handles secondary click (right click) to toggle flags."""
        if self.is_game_over or self.board[row][col].is_revealed:
            return

        cell = self.board[row][col]
        cell.is_flagged = not cell.is_flagged
        self.flags_placed += 1 if cell.is_flagged else -1

        self.update_ui()

    def check_win_condition(self) -> bool:
        """Checks if all non-mine cells have been successfully revealed."""
        for row in self.board:
            for cell in row:
                if not cell.is_mine and not cell.is_revealed:
                    return False
        return True

    def trigger_game_over(self, won: bool) -> None:
        """Ends the game, locks inputs, stops timer and displays result."""
        self.is_game_over = True
        self.is_playing = False

        if won:
            self.status_text.value = WINNER_MESSAGE
            self.status_text.color = ft.Colors.GREEN_500
        else:
            self.status_text.value = GAME_OVER_MESSAGE
            self.status_text.color = ft.Colors.RED_500

            for row in self.board:
                for cell in row:
                    if cell.is_mine:
                        cell.is_revealed = True

    def set_difficulty(self, e: ft.ControlEvent) -> None:
        """Updates the game difficulty based on dropdown selection."""
        if e.data:
            self.current_difficulty = e.data

    def create_grid_ui(self) -> None:
        """Constructs the visual Flet grid and maps event listeners."""
        self.grid_view.runs_count = self.num_cols
        self.grid_view.controls.clear()
        self.ui_images.clear()

        for row in range(self.num_rows):
            row_images = []
            for col in range(self.num_cols):
                img = ft.Image(src=IMAGE_HIDDEN, fit=ft.BoxFit.FILL)
                row_images.append(img)

                # Default arguments in the lambda (r=row, c=col) prevent
                # the Python late-binding closure issue in loops.
                gesture = ft.GestureDetector(
                    content=img,
                    on_tap=lambda _, r=row, c=col: self.handle_click(r, c),
                    on_secondary_tap_down=lambda _, r=row, c=col:
                        self.handle_right_click(r, c)
                )

                self.grid_view.controls.append(
                    ft.Container(content=gesture, padding=0, margin=0)
                )
            self.ui_images.append(row_images)

        inner_container = ft.Container(
            content=self.grid_view,
            aspect_ratio=(self.num_cols / self.num_rows),
            alignment=ft.Alignment.CENTER,
        )

        self.grid_container.content = inner_container
        self.page.update()

    def reset_game(self) -> None:
        """Resets logic and regenerates the grid."""
        self.initialize_board_data()
        self.create_grid_ui()


def main(page: ft.Page) -> None:
    """Application entry point and layout definition."""
    page.title = TITLE
    page.padding = 20

    game = MinesweeperGame(page)

    new_game_button = ft.Button(
        content=ft.Text(NEW_GAME_BUTTON_TEXT),
        on_click=game.reset_game,
    )

    difficulty_dropdown = ft.Dropdown(
        width=140,
        value=game.current_difficulty,
        options=[ft.dropdown.Option(d) for d in DIFFICULTIES.keys()],
        on_select=game.set_difficulty,
    )

    header = ft.Row([
        ft.Container(
            content=new_game_button,
            expand=1,
            alignment=ft.Alignment.CENTER_LEFT,
        ),
        ft.Container(
            content=game.status_text,
            expand=1,
            alignment=ft.Alignment.CENTER,
        ),
        ft.Container(
            content=difficulty_dropdown,
            expand=1,
            alignment=ft.Alignment.CENTER_RIGHT,
        )
    ])

    footer = ft.Row([
        game.flags_text,
        game.info_text
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    game.reset_game()

    page.add(
        header,
        ft.Divider(height=20),
        game.grid_container,
        ft.Divider(height=20),
        footer
    )


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
