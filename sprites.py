"""Sprites used by the action window.

Right now only a temporary placeholder player exists so we can verify the UI
frames render and the joystick / keyboard plumbing is alive end-to-end. When
the real player class lands it will replace DebugPlayer behind the same
GameManager.player attribute used by the renderer.
"""

import pygame

from settings import (
    ColorSettings,
    DebugPlayerSettings,
    GridSettings,
    InputSettings,
    UISettings,
)


class DebugPlayer:
    """Red-square placeholder player constrained to the action window.

    Reads the keyboard (WASD / arrow keys) and the left analog stick on every
    connected controller, normalizes the resulting movement vector so diagonals
    are not faster than orthogonal motion, and clamps the resulting rect to the
    action window's interior.
    """

    def __init__(self, game) -> None:
        """Spawn the player centered in the action window.

        Args:
            game: Active GameManager. Used to reach connected_joysticks.
        """
        self.game = game
        self.size = GridSettings.TILE_SIZE

        # Float position so sub-pixel velocities accumulate smoothly even
        # though we render at integer coordinates.
        center_x = UISettings.ACTION_WINDOW_X + (UISettings.ACTION_WINDOW_WIDTH // 2)
        center_y = UISettings.ACTION_WINDOW_Y + (UISettings.ACTION_WINDOW_HEIGHT // 2)
        self.x = float(center_x - (self.size // 2))
        self.y = float(center_y - (self.size // 2))

        # Action-window-interior bounds, precomputed once.
        self._min_x = float(UISettings.ACTION_WINDOW_X)
        self._min_y = float(UISettings.ACTION_WINDOW_Y)
        self._max_x = float(UISettings.ACTION_WINDOW_X + UISettings.ACTION_WINDOW_WIDTH - self.size)
        self._max_y = float(UISettings.ACTION_WINDOW_Y + UISettings.ACTION_WINDOW_HEIGHT - self.size)

    # -------------------------
    # INPUT
    # -------------------------

    def _read_keyboard(self) -> tuple[float, float]:
        """Return a (dx, dy) unit-ish direction vector from held keys."""
        keys = pygame.key.get_pressed()
        dx = 0.0
        dy = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1.0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1.0
        return dx, dy

    def _read_left_stick(self) -> tuple[float, float]:
        """Sum the left-stick deflection across all connected joysticks.

        Values inside the deadzone are zeroed so a resting stick contributes
        nothing.
        """
        dx = 0.0
        dy = 0.0
        deadzone = DebugPlayerSettings.STICK_DEADZONE
        for joystick in self.game.connected_joysticks:
            ax = joystick.get_axis(InputSettings.JOY_AXIS_LEFT_X)
            ay = joystick.get_axis(InputSettings.JOY_AXIS_LEFT_Y)
            if abs(ax) > deadzone:
                dx += ax
            if abs(ay) > deadzone:
                dy += ay
        return dx, dy

    # -------------------------
    # UPDATE / DRAW
    # -------------------------

    def update(self) -> None:
        """Advance the player one frame using current input state."""
        kb_dx, kb_dy = self._read_keyboard()
        js_dx, js_dy = self._read_left_stick()
        dx = kb_dx + js_dx
        dy = kb_dy + js_dy

        # Clamp magnitude to <= 1 so combined inputs cannot exceed full speed
        # and so diagonal motion is not sqrt(2) times faster than cardinal.
        magnitude_squared = (dx * dx) + (dy * dy)
        if magnitude_squared > 1.0:
            magnitude = magnitude_squared ** 0.5
            dx /= magnitude
            dy /= magnitude

        speed = DebugPlayerSettings.SPEED
        self.x += dx * speed
        self.y += dy * speed

        # Clamp against action window edges.
        if self.x < self._min_x:
            self.x = self._min_x
        elif self.x > self._max_x:
            self.x = self._max_x
        if self.y < self._min_y:
            self.y = self._min_y
        elif self.y > self._max_y:
            self.y = self._max_y

    def draw(self, surface) -> None:
        """Render the placeholder red square at the current position."""
        rect = pygame.Rect(int(self.x), int(self.y), self.size, self.size)
        pygame.draw.rect(surface, DebugPlayerSettings.COLOR, rect)
