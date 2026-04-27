import time
from pathlib import Path

import psutil
import rumps

from frames import prepare_frame_cache


FRAME_SIZE = (22, 22)

# Параметры "пульса"
BPM_MIN = 50.0
BPM_MAX = 180.0

# Сглаживание CPU (EMA): 0.1 = очень плавно, 0.3 = быстрее реагирует
SMOOTH_ALPHA = 0.20

# Как часто "тикать" логикой анимации (вызовы animate). Чем больше, тем точнее тайминг.
ANIM_TICK_HZ = 30.0

# Как часто обновлять текст в меню (CPU/BPM)
MENU_UPDATE_SEC = 0.5


def clamp(x: float, a: float, b: float) -> float:
    return max(a, min(b, x))


def cpu_to_bpm(cpu_percent: float) -> float:
    cpu = clamp(cpu_percent, 0.0, 100.0)
    return BPM_MIN + (cpu / 100.0) * (BPM_MAX - BPM_MIN)


class HeartbeatApp(rumps.App):
    def __init__(self):
        super().__init__("")  # текста в панели нет — только иконка

        # --- Абсолютные пути относительно файла app.py ---
        project_root = Path(__file__).resolve().parent.parent
        frames_dir = project_root / "frames"
        cache_dir = project_root / ".cache_heart"

        # --- Готовим кадры сердца (берём только heart_*.png) ---
        self.frame_paths = prepare_frame_cache(
            frames_dir=str(frames_dir),
            cache_dir=str(cache_dir),
            size=FRAME_SIZE,
            filename_prefix="heart_",
        )
        self.frame_idx = 0
        self.icon = self.frame_paths[self.frame_idx]

        # --- Меню ---
        self.status_item = rumps.MenuItem("CPU: --% | BPM: --")
        self.menu = [
            self.status_item,
            None,
            rumps.MenuItem("Quit", callback=self.quit_app),
        ]

        # --- Состояние измерений ---
        psutil.cpu_percent(interval=None)  # прогрев
        self.smoothed_cpu = 0.0
        self.alpha = SMOOTH_ALPHA

        # --- Тайминг анимации ---
        self.last_frame_time = time.time()

        # Таймер: обновление текста меню
        self.menu_timer = rumps.Timer(self.update_menu, MENU_UPDATE_SEC)
        self.menu_timer.start()

        # Таймер: частые тики анимации (реальную смену кадров решаем сами)
        self.anim_timer = rumps.Timer(self.animate, 1.0 / ANIM_TICK_HZ)
        self.anim_timer.start()

    def update_menu(self, _):
        bpm = cpu_to_bpm(self.smoothed_cpu)
        self.status_item.title = f"CPU: {self.smoothed_cpu:.0f}% | BPM: {bpm:.0f}"

    def animate(self, _):
        # 1) измеряем CPU "без ожидания"
        cpu_now = float(psutil.cpu_percent(interval=None))

        # 2) сглаживаем (EMA)
        self.smoothed_cpu = (1.0 - self.alpha) * self.smoothed_cpu + self.alpha * cpu_now

        # 3) считаем период одного удара и одного кадра
        bpm = cpu_to_bpm(self.smoothed_cpu)
        seconds_per_beat = 60.0 / bpm
        frame_period = seconds_per_beat / len(self.frame_paths)

        # 4) меняем кадр, если пора
        now = time.time()
        if now - self.last_frame_time >= frame_period:
            self.frame_idx = (self.frame_idx + 1) % len(self.frame_paths)
            self.icon = self.frame_paths[self.frame_idx]
            self.last_frame_time = now

    def quit_app(self, _):
        rumps.quit_application()


if __name__ == "__main__":
    HeartbeatApp().run()