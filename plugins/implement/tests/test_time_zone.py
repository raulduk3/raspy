"""The dates of the loop scripts use the zone that RASPY_TIME_ZONE names; the default is UTC."""
import os
from pathlib import Path
import re
import subprocess
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/implement/scripts'


def zone_lines(script):
    """The lines of a script that set ZONE and today, as the script runs them."""
    text = (SCRIPTS / script).read_text()
    return '\n'.join(line for line in text.splitlines() if re.match(r'(ZONE|today)=', line))


class TimeZone(unittest.TestCase):
    def today(self, script, zone=None):
        env = {k: v for k, v in os.environ.items() if k not in ('RASPY_TIME_ZONE', 'DEV_PLATFORM_TIME_ZONE', 'TZ')}
        if zone:
            env['RASPY_TIME_ZONE'] = zone
        code = zone_lines(script) + '\nprintf "%s %s" "$ZONE" "$today"'
        return subprocess.run(['bash', '-c', code], env=env, capture_output=True, text=True, check=True).stdout

    def date(self, zone):
        return subprocess.run(['date', '+%Y-%m-%d'], env=dict(os.environ, TZ=zone), capture_output=True, text=True).stdout.strip()

    def test_each_script_takes_the_zone_from_the_setting(self):
        for script in ('implement.sh', 'implement-sense.sh', 'implement-collect.sh'):
            with self.subTest(script=script):
                self.assertNotIn('TZ=Etc/UTC', (SCRIPTS / script).read_text())
                self.assertEqual(self.today(script), f'Etc/UTC {self.date("Etc/UTC")}')
                self.assertEqual(self.today(script, 'Pacific/Kiritimati'), f'Pacific/Kiritimati {self.date("Pacific/Kiritimati")}')

    def test_the_older_name_of_the_variable_is_not_read(self):
        clean = {k: v for k, v in os.environ.items() if k not in ('RASPY_TIME_ZONE', 'DEV_PLATFORM_TIME_ZONE', 'TZ')}
        for script in ('implement.sh', 'implement-sense.sh', 'implement-collect.sh'):
            with self.subTest(script=script):
                code = zone_lines(script) + '\nprintf "%s" "$ZONE"'
                older = dict(clean, DEV_PLATFORM_TIME_ZONE='Pacific/Kiritimati')
                self.assertEqual(subprocess.run(['bash', '-c', code], env=older, capture_output=True, text=True, check=True).stdout,
                                 'Etc/UTC')
                both = dict(older, RASPY_TIME_ZONE='Asia/Tokyo')
                self.assertEqual(subprocess.run(['bash', '-c', code], env=both, capture_output=True, text=True, check=True).stdout,
                                 'Asia/Tokyo')

    def test_the_lines_of_the_loop_use_the_zone(self):
        text = (SCRIPTS / 'implement.sh').read_text()
        for verb in ('STATUS', 'GO', 'TICK'):
            self.assertIn(f'echo "{verb} $(TZ="$ZONE" date', text)


if __name__ == '__main__':
    unittest.main()
