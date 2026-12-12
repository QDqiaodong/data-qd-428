from io import BytesIO
from y4m import frames


def chart():
    header = b'YUV4MPEG2 W4 H2 F30000:1001 Ip A1:1 C420jpeg\n'
    return header + b''.join(b'FRAME\n' + bytes(range(base, base + 8)) + bytes([81, 92, 111, 122])
                             for base in (10, 30))


if __name__ == '__main__':
    for frame in frames(BytesIO(chart())):
        print(frame.time, frame.sample(3, 1))
    try:
        list(frames(BytesIO(chart()[:-1])))
    except ValueError as error:
        print('rejected', error)
