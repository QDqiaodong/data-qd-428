from dataclasses import dataclass
from fractions import Fraction
import re


def header(stream, allow_end=False):
    line = bytearray()
    while len(line) < 1024:
        byte = stream.read(1)
        if not byte:
            if allow_end and not line:
                return None
            raise ValueError('incomplete header')
        if byte == b'\n':
            return bytes(line)
        if not 32 <= byte[0] <= 126:
            raise ValueError('invalid header byte')
        line.extend(byte)
    raise ValueError('header too long')


def number(token):
    if not re.fullmatch(rb'[1-9][0-9]{0,8}', token):
        raise ValueError('invalid positive integer')
    return int(token)


def plane(stream, size):
    block = bytearray()
    while len(block) < size:
        chunk = stream.read(min(size - len(block), 65536))
        if not chunk:
            raise ValueError('truncated plane')
        block.extend(chunk)
    return bytes(block)


@dataclass(frozen=True)
class Frame:
    width: int
    height: int
    step: int
    time: Fraction
    luma: bytes
    cb: bytes
    cr: bytes

    def sample(self, column, row):
        if not 0 <= column < self.width or not 0 <= row < self.height:
            raise IndexError('outside image')
        chroma = (row // self.step) * (self.width // self.step) + column // self.step
        return self.luma[row * self.width + column], self.cb[chroma], self.cr[chroma]


def frames(stream):
    magic, *fields = header(stream).split()
    if magic != b'YUV4MPEG2':
        raise ValueError('invalid magic')
    tags = {}
    for field in fields:
        name = field[:1]
        if name in tags or name not in (b'W', b'H', b'F', b'I', b'C', b'A'):
            raise ValueError('unknown or duplicate tag')
        tags[name] = field[1:]
    if tags.get(b'I') != b'p' or tags.get(b'C') not in (b'420jpeg', b'444'):
        raise ValueError('unsupported scan or chroma format')
    if tags.get(b'A', b'1:1') not in (b'0:0', b'1:1'):
        raise ValueError('unsupported aspect ratio')
    width = number(tags.get(b'W', b''))
    height = number(tags.get(b'H', b''))
    numerator, denominator = tags.get(b'F', b'').split(b':')
    duration = Fraction(number(denominator), number(numerator))
    step = 2 if tags[b'C'] == b'420jpeg' else 1
    pixels = width * height
    if pixels > 8388608 or width % step or height % step:
        raise ValueError('invalid frame dimensions')
    index = 0
    while (marker := header(stream, True)) is not None:
        if marker != b'FRAME':
            raise ValueError('expected bare FRAME')
        chroma = pixels // (step * step)
        yield Frame(width, height, step, index * duration, plane(stream, pixels),
                    plane(stream, chroma), plane(stream, chroma))
        index += 1
