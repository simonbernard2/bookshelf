import board
import neopixel
import time
import numpy as np
from typing import Tuple, List
from numpy.typing import NDArray

RGB = Tuple[int, int, int]
Pixels = NDArray[np.int64]


class Strip:
    def __init__(self, g_pid, number_of_leds: int, auto_write: bool = False) -> None:
        self.pixels = neopixel.NeoPixel(g_pid, number_of_leds, auto_write=auto_write)

    @staticmethod
    def default() -> "Strip":
        return Strip(board.D18, 150)

    def turn_off(self) -> None:
        self.pixels.fill((0, 0, 0))
        self.pixels.show()

    # ---------- New state-to-state fading (NumPy only for transition math) ----------

    def transition(
        self, led_indexes: List[int], color: RGB, speed_ms: int = 1000
    ) -> None:
        """Fade selected LEDs from current state to 'color'."""
        start = np.array(self.pixels, dtype=np.float32)
        end = start.copy()
        end[led_indexes] = color
        self._animate_states_np(start, end, speed_ms)

    def transition_single_led(
        self, led_index: int, color: RGB, speed_ms: int = 1000
    ) -> None:
        self.transition([led_index], color, speed_ms)

    def transition_to(self, end_state: Pixels, speed_ms: int = 1000) -> None:
        """Fade the entire strip from current state to 'end_state'."""
        start = np.array(self.pixels, dtype=np.float32)
        end = np.array(end_state, dtype=np.float32)
        if end.shape != start.shape:
            raise ValueError("end_state shape must match current pixel array shape")
        self._animate_states_np(start, end, speed_ms)

    # ---------- Existing effects (left as-is, already use NumPy) ----------

    def bullet(
        self,
        indexes_range: range,
        color: RGB,
        *,
        speed_ms: int = 1000,
        width: int = 2,
        auto_clear: bool = True,
    ) -> None:
        original_state = np.array([self.pixels])
        roll_direction = -width if indexes_range.start > indexes_range.stop else width

        next_state = np.array([self.pixels])
        if roll_direction > 0:
            next_state[
                :, indexes_range.start : indexes_range.start + roll_direction, :
            ] = color
        else:
            next_state[
                :, roll_direction + indexes_range.start : indexes_range.start, :
            ] = color

        states = np.concatenate([np.array([self.pixels]), next_state], axis=0)
        for _ in indexes_range:
            next_state = np.roll(next_state, roll_direction, axis=1)
            states = np.concatenate((states, next_state), axis=0)

        breakpoint()
        self._apply_states(list(states), speed_ms)
        if auto_clear:
            self._apply_states(list(original_state), speed_ms)

    def swipe(self, indexes_range: range, color: RGB, speed_ms: int = 1) -> None:
        next_state = np.array(self.pixels)
        next_state[0] = color
        states = [np.array(self.pixels), next_state]
        for _ in indexes_range:
            next_state = np.minimum(np.roll(next_state, 3) + next_state, 255)
            states.append(next_state)
        self._apply_states(states, speed_ms)

    # ---------- Internal helpers ----------

    def _apply_state(self, state: Pixels) -> None:
        # Fast slice assignment. Convert to list[tuple[int,int,int]] once.
        self.pixels[:] = [tuple(map(int, row)) for row in state]

    def _apply_states(self, states: List[Pixels], speed_ms: int) -> None:
        n = max(1, len(states))
        delay = speed_ms / 1000.0 / n
        for state in states:
            self._apply_state(state)
            self.pixels.show()
            time.sleep(delay)

    def _animate_states_np(
        self,
        start: NDArray[np.floating],
        end: NDArray[np.floating],
        speed_ms: int,
        fps: int = 250,
    ) -> None:
        """
        Generate frames with NumPy only:
        frames = round(linspace(start, end, steps+1)).
        """
        steps = max(1, int(round(fps * speed_ms / 1000.0)))
        # Shape: (steps+1, n_leds, 3)
        frames = np.linspace(start, end, num=steps + 1, endpoint=True, dtype=np.float32)
        # Skip the initial frame because it's the current state
        delay = speed_ms / 1000.0 / steps
        for f in frames[1:]:
            frame_i = np.rint(f).clip(0, 255).astype(np.uint8)
            self._apply_state(frame_i)
            self.pixels.show()
            time.sleep(delay)
