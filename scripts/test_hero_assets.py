"""Run with: python3 -m unittest discover -s scripts -p 'test_hero_assets.py'."""
import contextlib
import hashlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("hero_assets", Path(__file__).with_name("build-hero-assets.py"))
hero = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hero)


class StopBeforeEncoding(Exception):
    pass


class HeroPipelineTests(unittest.TestCase):
    def test_cli_duration_and_failed_export_preserves_published_files(self):
        meta = dict(w=2160, h=3840, fps=25, fps_str="25/1", dur=45, sr=None, ch=0)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "intro.mp4").write_bytes(b"input")
            target = root / "public/hero/hero.mp4"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"previous published file")
            for flags, expected in [([], 20), (["--seconds", "7.5"], 7.5), (["--full-length"], 45)]:
                with self.subTest(flags=flags), contextlib.redirect_stdout(io.StringIO()), \
                     patch.object(hero, "ROOT", root), \
                     patch.object(hero, "resolve_binary", return_value="unused"), \
                     patch.object(hero, "probe", return_value=meta), \
                     patch.object(hero, "prepare_4k", return_value=(root / "intro.mp4", meta)) as prepare, \
                     patch.object(hero, "detect_crop", return_value=((2160, 3840, 0, 0), .9)), \
                     patch.object(hero, "build_video", side_effect=StopBeforeEncoding) as encode, \
                     patch.object(sys, "argv", ["build-hero-assets.py", *flags]):
                    with self.assertRaises(StopBeforeEncoding):
                        hero.main()
                    self.assertEqual(prepare.call_args.args[2], expected)
                    self.assertEqual(encode.call_args.args[2], expected)
                    self.assertEqual(encode.call_args.args[3], 0)
                self.assertEqual(target.read_bytes(), b"previous published file")
                self.assertFalse(list(target.parent.glob(".build-*")))

    def test_real_upscale_cache_and_already_4k_passthrough(self):
        ffmpeg = hero.resolve_binary("ffmpeg")
        ffprobe = hero.resolve_binary("ffprobe")
        if not ffmpeg or not ffprobe:
            self.skipTest("FFmpeg/ffprobe required for media integration test")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "source.mp4"
            subprocess.run([ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=c=white:s=180x320:r=25",
                            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "0.4",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(src)], check=True)
            original = hashlib.sha256(src.read_bytes()).digest()
            with patch.object(hero, "ROOT", root), patch.object(hero, "FFMPEG", ffmpeg), \
                 patch.object(hero, "FFPROBE", ffprobe), contextlib.redirect_stdout(io.StringIO()):
                meta = hero.probe(src)
                master, info = hero.prepare_4k(src, meta, .4)
                self.assertEqual((info["w"], info["h"]), (2160, 3840))
                self.assertEqual(info["fps_str"], "25/1")
                self.assertEqual(info["audio_codec"], "aac")
                self.assertAlmostEqual(info["dur"], .4, delta=.05)
                timestamp = master.stat().st_mtime_ns
                with patch.object(hero, "run", side_effect=AssertionError("Unexpected repeat upscale")):
                    cached, _ = hero.prepare_4k(src, meta, .4)
                    reused, _ = hero.prepare_4k(master, info, .4)
                self.assertEqual(cached, master)
                self.assertEqual(reused, master)
                self.assertEqual(master.stat().st_mtime_ns, timestamp)
                with patch.object(hero, "run", side_effect=RuntimeError("simulated preparation failure")):
                    with self.assertRaisesRegex(RuntimeError, "simulated preparation failure"):
                        hero.prepare_4k(src, meta, .2)
                self.assertEqual(master.stat().st_mtime_ns, timestamp)
                subprocess.run([ffmpeg, "-v", "error", "-i", str(master), "-f", "null", "-"], check=True)
            self.assertEqual(hashlib.sha256(src.read_bytes()).digest(), original)


if __name__ == "__main__":
    unittest.main()
