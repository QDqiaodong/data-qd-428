from fractions import Fraction
from io import BytesIO
from unittest import TestCase
from demo import chart
from y4m import frames


class ShortReader(BytesIO):
    def read(self, size):
        return super().read(min(size, 3))


class PixelIntake(TestCase):
    def test_short_stream(self):
        first, second = frames(ShortReader(chart()))
        self.assertEqual(first.sample(0, 1), (14, 81, 111))
        self.assertEqual(first.sample(1, 0), (11, 81, 111))
        self.assertEqual(second.sample(3, 1), (37, 92, 122))
        self.assertEqual(second.time, Fraction(1001, 30000))
        self.assertRaises(IndexError, second.sample, 4, 1)

    def test_full_chroma_and_embedded_marker(self):
        data = b'YUV4MPEG2 W3 H2 F25:1 Ip C444\nFRAME\nFRAME\nabcdef123456'
        frame, = frames(BytesIO(data))
        self.assertEqual(frame.sample(2, 1), (10, 102, 54))

    def test_only_complete_frames_escape(self):
        for count in range(1, 18):
            source = frames(BytesIO(chart()[:-count]))
            self.assertEqual(next(source).sample(3, 1), (17, 92, 122))
            self.assertRaises(ValueError, next, source)

    def test_rejected_headers(self):
        for replacement in (b'W3', b'W4 W4', b'W999999999', b'W0', b'W4 ' + b'x' * 1024):
            with self.assertRaises(ValueError):
                list(frames(BytesIO(chart().replace(b'W4', replacement))))
        for source in (b'bad\n', chart().replace(b'Ip', b'It'), chart().replace(b'1001', b'0')):
            with self.assertRaises(ValueError):
                list(frames(BytesIO(source)))
