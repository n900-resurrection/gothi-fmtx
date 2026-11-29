import importlib.machinery
import importlib.util
import io
import os
import sys
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "module", "fmscan", "fm-scan")
loader = importlib.machinery.SourceFileLoader("fmscan", PATH)
spec = importlib.util.spec_from_loader("fmscan", loader)
fm = importlib.util.module_from_spec(spec)
loader.exec_module(fm)


def fits(line):
    """A line must fit the screen of gothi (118 px in its proportional font); without gothi at hand, 28 characters."""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "n900-gothi"))
    try:
        from gothi.canvas import Canvas
        return Canvas(1, 1).text_width(line) <= 118
    except ImportError:
        return len(line) <= 28


def band(**peaks):
    """A band 88.1 ... 107.9 MHz at the floor of -112 with peaks: band({"9100": -60}) puts -60 on 91.0 MHz (key = kHz as text)."""
    levels = {f: -112 for f in range(87500, 108001, 100)}
    for k, v in peaks.items():
        levels[int(k[1:])] = v
    return levels


class Ranking(unittest.TestCase):
    def test_a_strong_neighbour_spoils_the_channel(self):
        lv = band(k95000=-50)
        best = fm.rank(lv, count=200)
        order = [f for f, _o, _w in best]
        self.assertNotIn(95000, order[:5])
        self.assertTrue(abs(best[0][0] - 95000) >= 300)

    def test_the_best_channels_are_spread_out(self):
        best = fm.rank(band(), count=5)
        fs = [f for f, _o, _w in best]
        self.assertEqual(len(fs), 5)
        for i, a in enumerate(fs):
            for b in fs[i + 1:]:
                self.assertGreaterEqual(abs(a - b), fm.SPACING)

    def test_only_what_the_transmitter_can_do(self):
        for f, _o, _w in fm.rank(band(), count=50):
            self.assertTrue(88100 <= f <= 107900)

    def test_channel_between_stations_beats_next_to_one(self):
        lv = band(k91000=-40, k91100=-70, k99000=-45)
        best = fm.rank(lv, count=3)
        self.assertNotIn(best[0][0], (90900, 91000, 91100, 91200, 91300))

    def test_stations_are_peaks(self):
        lv = band(k91000=-40, k91100=-70, k99000=-45)
        peaks = fm.stations(lv)
        self.assertEqual([f for f, _v in peaks], [91000, 99000])
        self.assertEqual(fm.stations({}), [])

    def test_no_antenna_looks_flat(self):
        self.assertTrue(fm.no_antenna(band()))
        self.assertFalse(fm.no_antenna(band(k91000=-40)))


def with_state(test):
    import shutil
    import tempfile
    d = tempfile.mkdtemp(prefix="fmscan-state-")
    test.addCleanup(shutil.rmtree, d, True)
    old = os.environ.get("FMSCAN_STATE")
    os.environ["FMSCAN_STATE"] = os.path.join(d, "channels.json")
    test.addCleanup(lambda: os.environ.pop("FMSCAN_STATE", None) if old is None else os.environ.__setitem__("FMSCAN_STATE", old))


class FakeRadio:
    def __init__(self, levels=None):
        self.levels = levels or band(k91000=-40, k99000=-45)
        self.f = None
        self.opened = self.closed = False
        self.tuned = []

    def open(self):
        self.opened = True

    def band(self):
        return (87500, 108000)

    def tune(self, khz):
        self.f = khz
        self.tuned.append(khz)

    def rssi(self):
        return self.levels[self.f]

    def close(self):
        self.closed = True


class Run(unittest.TestCase):
    def setUp(self):
        with_state(self)

    def run_main(self, *argv, radio=None):
        radio = radio or FakeRadio()
        out = io.StringIO()
        with redirect_stdout(out):
            code = fm.main(["--settle", "0"] + list(argv), radio=radio)
        return code, out.getvalue(), radio

    def test_text_result(self):
        code, out, radio = self.run_main("--from", "88100", "--to", "107900")
        self.assertEqual(code, 0)
        self.assertIn("Free channels (MHz)", out)
        self.assertIn("Stations heard: 2", out)
        self.assertIn("Best:", out)
        self.assertTrue(radio.opened and radio.closed)
        self.assertEqual(radio.tuned[0], 88100)

    def test_blocks_end_with_an_empty_line_and_are_short(self):
        code, out, _r = self.run_main("--blocks")
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("\n\n"))
        for ln in out.splitlines():
            self.assertTrue(fits(ln), ln)

    def test_no_antenna_is_said(self):
        code, out, _r = self.run_main(radio=FakeRadio(band()))
        self.assertIn("plug in the headset", out)

    def test_part_of_the_band(self):
        code, out, radio = self.run_main("--from", "90000", "--to", "90300")
        self.assertEqual(radio.tuned, [90000, 90100, 90200, 90300])

    def test_a_block_has_no_empty_line_inside(self):
        """gothi closes a block at an empty line: a block that held one would show only its last part."""
        code, out, _r = self.run_main("--blocks", "--from", "88100", "--to", "88900")
        blocks = out.strip("\n").split("\n\n")
        self.assertTrue(len(blocks) >= 3)
        for b in blocks[:-1]:
            if "Scanning" in b:
                self.assertIn("[", b)
                self.assertIn("left", b)
        self.assertIn("Free channels", blocks[-1])
        self.assertIn("Stations heard", blocks[-1])

    def test_bar_characters_are_equally_wide_in_the_font_of_gothi(self):
        """'#' is 6 px and '.' only 2 px in the font of gothi, so the bar of the page uses '=' and '-' (4 px each)."""
        sys.path.insert(0, os.path.join(HERE, "..", "..", "n900-gothi"))
        try:
            from gothi.canvas import Canvas
        except ImportError:
            self.skipTest("gothi is not next to this repository")
        c = Canvas(1, 1)
        self.assertEqual(c.text_width("=" * 10), c.text_width("-" * 10))
        self.assertNotEqual(c.text_width("#" * 10), c.text_width("." * 10))
        a, b = fm.bar(0.25, 24, "=", "-"), fm.bar(0.75, 24, "=", "-")
        self.assertEqual(c.text_width(a), c.text_width(b))

    def test_the_bar_and_the_time_left(self):
        self.assertEqual(fm.bar(0), "[" + "." * 16 + "]")
        self.assertEqual(fm.bar(0.5), "[" + "#" * 8 + "." * 8 + "]")
        self.assertEqual(fm.bar(1), "[" + "#" * 16 + "]")
        self.assertEqual(fm.left(12.4), "12 s")
        self.assertEqual(fm.left(120), "2 min")

    def test_progress_blocks_grow_to_a_full_bar(self):
        code, out, _r = self.run_main("--blocks", "--from", "88100", "--to", "88900")
        self.assertIn("[" + "=" * 24 + "]", out)
        self.assertIn("100 %", out)
        self.assertIn(" left", out)
        for ln in out.splitlines():
            self.assertTrue(fits(ln), ln)

    def test_an_error_says_to_plug_in_the_headset(self):
        class Bad(FakeRadio):
            def open(self):
                raise fm.RadioError("the receiver chip does not power up (Input/output error)")
        code, out, _r = self.run_main("--blocks", radio=Bad())
        self.assertIn("Plug in the headset", out)
        for ln in out.splitlines():
            self.assertTrue(fits(ln), ln)
        code, out, _r = self.run_main(radio=Bad())
        self.assertIn("plug in the headset", out)

    def test_cleanup_when_the_radio_fails(self):
        class Bad(FakeRadio):
            def tune(self, khz):
                raise fm.RadioError("the receiver stopped answering at 88.1 MHz")
        code, out, radio = self.run_main(radio=Bad())
        self.assertEqual(code, 1)
        self.assertIn("stopped answering", out)
        self.assertTrue(radio.closed)


class Saved(unittest.TestCase):
    def setUp(self):
        with_state(self)

    def scan(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = fm.main(["--settle", "0"] + list(argv), radio=FakeRadio())
        return code, out.getvalue()

    def test_a_full_scan_is_saved_and_a_part_is_not(self):
        self.scan("--from", "90000", "--to", "90300")
        self.assertEqual(fm.load_saved()[0], [])
        code, out = self.scan()
        self.assertIn("Saved for the", out)
        free, when = fm.load_saved()
        self.assertEqual(len(free), 5)
        out = io.StringIO()
        with redirect_stdout(out):
            fm.main(["--saved"])
        self.assertTrue(out.getvalue().startswith("Free: "))
        self.assertEqual(len(out.getvalue().split()) - 1, 5)

    def test_nothing_saved_without_an_antenna(self):
        out = io.StringIO()
        with redirect_stdout(out):
            fm.main(["--settle", "0"], radio=FakeRadio(band()))
        self.assertEqual(fm.load_saved()[0], [])

    def test_use_goes_through_the_free_channels(self):
        self.scan()
        free, when = fm.load_saved()
        set_to = []
        first = fm.use_saved(set_freq=set_to.append, current=999)
        self.assertEqual(set_to, [free[0]])
        self.assertIn("still off", " ".join(first))
        fm.use_saved(set_freq=set_to.append, current=free[0])
        fm.use_saved(set_freq=set_to.append, current=free[-1])
        self.assertEqual(set_to, [free[0], free[1], free[0]])      # the next one, and round to the first

    def test_use_without_a_scan_and_with_an_old_one(self):
        self.assertIn("No saved scan.", fm.use_saved(set_freq=lambda k: None, current=1))
        self.scan()
        free, when = fm.load_saved()
        lines = fm.use_saved(now=when + 3 * 86400, set_freq=lambda k: None, current=1)
        self.assertTrue(any("Old scan" in ln for ln in lines))
        self.assertIn("scanned 3 days ago", lines)


class Sysfs(unittest.TestCase):
    def test_receiver_over_a_fake_sysfs_and_device(self):
        import shutil
        import struct
        import tempfile
        d = tempfile.mkdtemp(prefix="fmscan-")
        self.addCleanup(shutil.rmtree, d, True)
        for n, v in (("fm_rssi", "-100"), ("region_bottom_frequency", "87500"), ("region_top_frequency", "108000")):
            with open(os.path.join(d, n), "w") as f:
                f.write(v)
        calls = []

        class R(fm.Receiver):
            def _ioctl(self, request, buf):
                calls.append((request, bytes(buf)))
        r = R(sysfs=d + "/", device=os.devnull)
        r.open()
        self.assertEqual(r.band(), (87500, 108000))
        self.assertEqual(calls[0][0], fm.VIDIOC_S_CTRL)                          # unmuting powers the chip
        self.assertEqual(struct.unpack("Ii", calls[0][1]), (fm.V4L2_CID_AUDIO_MUTE, 0))
        levels = fm.sweep(r, [88100, 88200], settle=0)
        self.assertEqual(levels, {88100: -100, 88200: -100})
        freq = [struct.unpack("III", c[1][:12]) for c in calls if c[0] == fm.VIDIOC_S_FREQUENCY]
        self.assertEqual(freq, [(0, 1, 88100 * 16), (0, 1, 88200 * 16)])
        r.close()
        self.assertEqual(struct.unpack("Ii", calls[-1][1]), (fm.V4L2_CID_AUDIO_MUTE, 1))     # muting powers it down

    def test_missing_driver_is_explained(self):
        r = fm.Receiver(sysfs="/nonexistent/", device="/nonexistent/radio")
        orig = fm.time.sleep
        fm.time.sleep = lambda s: None
        try:
            with self.assertRaises(fm.RadioError) as e:
                r.open()
        finally:
            fm.time.sleep = orig
        self.assertIn("did not appear", str(e.exception))


if __name__ == "__main__":
    unittest.main()
