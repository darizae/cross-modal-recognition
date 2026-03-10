from pathlib import Path
from time import time

import pygame
from mxbiflow import get_mxbiflow
from mxbiflow.infra import DataLogger
from PIL import Image
from pygame import Event, Surface

from .bundle_dir import CrossModalBundleDir
from .config import load_cross_modal_config
from .constants import PCM_SAMPLE_RATE, SCENE_NAME
from .media import load_wav_as_pcm
from .models import TrialResult, build_result_record
from .trial_io import TrialCursor


class CrossModalRecognition:
    _running: bool
    level_table: dict[str, list[int]] = {"default": [0]}

    def __init__(self) -> None:
        self._running = False
        self._mxbiflow = get_mxbiflow()
        self._session = self._mxbiflow.session
        self._animal = self._session.require_current_animal
        self._config = load_cross_modal_config()
        self._bundle_dir = CrossModalBundleDir.from_dir_path(
            Path(self._config.bundle_dir).expanduser().resolve()
        )
        self._trials = self._bundle_dir.load_trials(self._animal.name)
        self._cursor = TrialCursor(self._bundle_dir.root_dir, self._animal.name)
        self._trial_index = self._cursor.next_index(len(self._trials))
        self._trial = self._trials[self._trial_index]

        self._screen_size = self._mxbiflow.mxbi.screen_size
        image_size = int(
            min(self._screen_size.width, self._screen_size.height)
            * self._config.image_scale
        )
        self._left_surface = self._prepare_surface(
            self._bundle_dir.resolve_media_path(self._trial.left_image_path),
            image_size=image_size,
        )
        self._right_surface = self._prepare_surface(
            self._bundle_dir.resolve_media_path(self._trial.right_image_path),
            image_size=image_size,
        )
        self._audio_pcm, self._audio_sample_rate = load_wav_as_pcm(
            self._bundle_dir.resolve_media_path(self._trial.audio_path),
            target_rate=PCM_SAMPLE_RATE,
            rate_policy=self._config.wav_rate_policy,
            gain=self._config.gain,
        )

        self._left_rect = self._left_surface.get_rect(
            center=(self._screen_size.width * 0.25, self._screen_size.height * 0.5)
        )
        self._right_rect = self._right_surface.get_rect(
            center=(self._screen_size.width * 0.75, self._screen_size.height * 0.5)
        )

        self._timer = self._mxbiflow.timer
        self._rewarder = self._mxbiflow.mxbi.rewarder
        self._aplayer = self._mxbiflow.mxbi.aplayer
        self._data_logger = DataLogger(
            path=self._mxbiflow.data_dir,
            session_id=self._session.session_id,
            monkey=self._animal.name,
            filename=SCENE_NAME,
        )

        self._fixation_task = None
        self._timeout_task = None
        self._phase = "fixation"
        self._trial_start_time: float | None = None
        self._result: TrialResult | None = None

    @property
    def running(self) -> bool:
        return self._running

    def start(self) -> None:
        self._animal.add_trial()
        self._running = True
        self._phase = "fixation"
        self._aplayer.play_pcm(
            self._audio_pcm,
            sample_rate=self._audio_sample_rate,
            channels=1,
            sample_width_bytes=2,
        )
        self._fixation_task = self._timer.after(
            self._config.fixation_ms,
            self._enter_choice_phase,
        )

    def quit(self) -> None:
        if not self._running:
            return
        self._finish(TrialResult(None, None, None, None, cancelled=True))

    def handle_event(self, event: Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self._rewarder.give_reward(self._config.manual_reward_duration_ms)
            return

        if self._phase != "choice" or not self._running:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_choice(*event.pos)
            return

        if event.type == pygame.FINGERDOWN:
            self._handle_choice(
                int(event.x * self._screen_size.width),
                int(event.y * self._screen_size.height),
            )

    def update(self, dt_s: float) -> None:
        del dt_s

    def draw(self, screen: Surface) -> None:
        screen.fill((0, 0, 0))
        if self._phase == "fixation":
            font = pygame.font.SysFont(None, 160)
            text = font.render("+", True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=screen.get_rect().center))
            return

        for rect in (self._left_rect, self._right_rect):
            pygame.draw.rect(screen, (96, 96, 96), rect.inflate(20, 20))
        screen.blit(self._left_surface, self._left_rect)
        screen.blit(self._right_surface, self._right_rect)

    def _enter_choice_phase(self) -> None:
        if not self._running:
            return
        self._phase = "choice"
        self._trial_start_time = time()
        self._timeout_task = self._timer.after(
            self._config.trial_timeout_ms,
            self._on_timeout,
        )

    def _handle_choice(self, x: int, y: int) -> None:
        side = None
        if self._left_rect.collidepoint(x, y):
            side = "left"
        elif self._right_rect.collidepoint(x, y):
            side = "right"

        if side is None:
            return

        result = TrialResult(
            chosen_side=side,
            choice_time=time(),
            choice_x=x,
            choice_y=y,
        )
        if side == self._trial.correct_side:
            self._rewarder.give_reward(self._config.reward_duration_ms)
        self._finish(result)

    def _on_timeout(self) -> None:
        if not self._running:
            return
        self._finish(TrialResult(None, None, None, None, timeout=True))

    def _finish(self, result: TrialResult) -> None:
        if not self._running:
            return

        self._running = False
        self._phase = "complete"
        self._result = result
        if self._fixation_task is not None:
            self._timer.cancel(self._fixation_task)
        if self._timeout_task is not None:
            self._timer.cancel(self._timeout_task)

        self._aplayer.cancel_all()
        self._cursor.advance(self._trial_index)

        record = build_result_record(
            timestamp=time(),
            session_id=self._session.session_id,
            trial=self._trial,
            result=result,
            trial_start_time=self._trial_start_time,
        )
        payload = record.model_dump()
        self._data_logger.save(payload)
        self._data_logger.save_csv_row(payload)

    @staticmethod
    def _prepare_surface(image_path: Path, *, image_size: int) -> Surface:
        with Image.open(image_path) as image:
            prepared = image.convert("RGB").rotate(90, expand=True)
            prepared = prepared.resize((image_size, image_size), Image.LANCZOS)
            return pygame.image.fromstring(
                prepared.tobytes(),
                prepared.size,
                prepared.mode,
            ).convert()
