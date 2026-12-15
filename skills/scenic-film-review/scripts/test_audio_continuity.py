"""Regression tests against real FFmpeg streams and presentation timestamps."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from audio_continuity import require_audio_continuity, silence_intervals


class AudioContinuityTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.media = Path(self.directory.name) / "film.mkv"

    def make_film(self, audio_duration=2, audio_offset=0, filters="volume=0.35", video_offset=0):
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-y",
            "-itsoffset", str(video_offset), "-f", "lavfi", "-i",
            "testsrc2=size=64x36:rate=20:duration=2",
            "-itsoffset", str(audio_offset), "-f", "lavfi",
            "-i", f"sine=frequency=440:sample_rate=48000:duration={audio_duration}",
            "-af", filters, "-c:v", "ffv1", "-c:a", "pcm_s16le", str(self.media),
        ], check=True)

    def test_detects_offset_audio_and_short_track(self):
        self.make_film(audio_duration=1, audio_offset=.4)
        first, last = silence_intervals(self.media, 2)
        self.assertAlmostEqual(first[0], 0)
        self.assertAlmostEqual(first[1], .4, delta=.03)
        self.assertAlmostEqual(last[0], 1.4, delta=.03)
        self.assertAlmostEqual(last[1], 2, delta=.03)

    def test_video_origin_when_audio_starts_first(self):
        self.make_film(video_offset=.4)
        gap, = silence_intervals(self.media, 2)
        self.assertAlmostEqual(gap[0], 1.6, delta=.03)
        self.assertAlmostEqual(gap[1], 2, delta=.03)

    def test_reports_muted_interlude(self):
        self.make_film(filters="volume=0.35,volume=0:enable='between(t,0.5,1.0)'")
        with self.assertRaisesRegex(ValueError, r"Audio gap .*0\.\d{3}–1\.\d{3} s"):
            require_audio_continuity(self.media, 2)

    def test_exact_quarter_second_boundary(self):
        for silent_samples, expected_hits in ((11900, 0), (12000, 1)):
            with self.subTest(silent_samples=silent_samples):
                signal = (rf"aevalsrc=if(lt(n\,{silent_samples})\,0\,"
                          "0.4*cos(2*PI*440*t)):s=48000:d=2")
                subprocess.run([
                    "ffmpeg", "-v", "error", "-nostdin", "-y",
                    "-f", "lavfi", "-i", "testsrc2=size=64x36:rate=20:duration=2",
                    "-f", "lavfi", "-i", signal,
                    "-c:v", "ffv1", "-c:a", "pcm_s16le", str(self.media),
                ], check=True)
                self.assertEqual(len(silence_intervals(self.media, 2)), expected_hits)

    def test_accepts_short_fade_and_quiet_signal(self):
        self.make_film(filters="volume=0.2,afade=t=in:d=0.12,afade=t=out:st=1.88:d=0.12")
        require_audio_continuity(self.media, 2)


if __name__ == "__main__":
    unittest.main()
