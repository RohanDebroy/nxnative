"""External provisional profiles must load from macOS folders containing ':'."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GAME = Path(__file__).resolve().parents[2] / 'games/game.py'
TITLE = '0100670014482000'


class ProfilePaths(unittest.TestCase):
    def test_load_profile_from_search_path_list(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary) / 'first'
            second = Path(temporary) / 'second'
            first.mkdir()
            profile = second / TITLE
            profile.mkdir(parents=True)
            (profile / 'game.tsv').write_text(f'title_id\t{TITLE}\nname\tEzio\n')
            result = subprocess.run(
                [sys.executable, str(GAME), TITLE, 'name'],
                env={**os.environ, 'DM_GAMES_DIR': os.pathsep.join(map(str, [first, second]))},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr[:250])
            self.assertEqual(result.stdout.strip(), 'Ezio')

    def test_load_profile_from_colon_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'Ipad:ios-switch' / 'profile'
            profile = root / TITLE
            profile.mkdir(parents=True)
            (profile / 'game.tsv').write_text(f'title_id\t{TITLE}\nname\tEzio\n')
            other = Path(temporary) / 'other'
            other.mkdir()
            for search in (str(root), os.pathsep.join([str(root), str(root)]),
                           os.pathsep.join([str(other), str(root)])):
                with self.subTest(search=search):
                    result = subprocess.run(
                        [sys.executable, str(GAME), TITLE, 'name'],
                        env={**os.environ, 'DM_GAMES_DIR': search},
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr[:250])
                    self.assertEqual(result.stdout.strip(), 'Ezio')


if __name__ == '__main__':
    unittest.main()
