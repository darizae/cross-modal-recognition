from pathlib import Path

from mxbiflow import set_base_path
from mxbiflow.bootstrap import init_gameloop
from mxbiflow.scene import SceneManager
from mxbiflow.ui.wizard import config_wizard

from cross_modal_recognition import CrossModalRecognition
from cross_modal_recognition.config_panel import configure_cross_modal


def main() -> None:
    set_base_path(Path.cwd())

    scene_manager = SceneManager()
    scene_manager.register([CrossModalRecognition])

    config_wizard(scene_manager)
    if not configure_cross_modal():
        return

    game = init_gameloop(scene_manager)
    game.play()


if __name__ == "__main__":
    main()
