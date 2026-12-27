import time
import os


class SimulationClock:

    def __init__(
        self,
        start_step=1,
        max_step=743,
        seconds_per_step=3600
    ):
        self.start_step = start_step
        self.max_step = max_step
        self.seconds_per_step = seconds_per_step

        self.start_time = time.monotonic()

    def get_current_step(self):

        elapsed_time = time.monotonic() - self.start_time

        elapsed_steps = int(
            elapsed_time // self.seconds_per_step
        )

        current_step = self.start_step + elapsed_steps

        return min(current_step, self.max_step)


simulation_clock = SimulationClock(
    seconds_per_step=float(
        os.getenv("SIMULATED_HOUR_SECONDS", "3600")
    )
)