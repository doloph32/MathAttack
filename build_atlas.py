"""Regenerate the web atlas from the game after changing realm artwork."""
import os
import sys
from pathlib import Path


def main():
    game = Path(__file__).resolve().parent / "game"
    sys.path.insert(0, str(game))
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    import pygame as pg
    import chapter_ui as ui

    pg.display.init()
    pg.display.set_mode((1, 1))
    width, height = ui.panorama(1).get_size()
    sheet = pg.Surface((width, height * len(ui.NAMES)))
    for index in range(len(ui.NAMES)):
        sheet.blit(ui.panorama(index + 1), (0, index * height))
    pg.image.save(sheet, str(game / "atlas.png"))
    pg.quit()


if __name__ == "__main__":
    main()
