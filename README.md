# Planar video intake

`y4m.frames(stream)` reads a blocking YUV4MPEG2 byte stream. It accepts progressive 8-bit `C420jpeg` with even dimensions or `C444`, explicit width, height and frame rate, optional `A1:1` or `A0:0`, and bare `FRAME` lines. The maximum is 8388608 pixels per frame and 1024 bytes per header. Extension tags are unsupported.

`Frame.time` counts exact seconds from frame zero. `sample(column, row)` returns raw Y, Cb and Cr values, sharing chroma within each 2×2 JPEG-style block for 4:2:0. There is no color conversion or interpolation. Only complete frames are yielded. Invalid headers or truncated planes raise `ValueError` while prior frames remain usable.

Python 3.11 standard library. A synthetic two-frame chart at 30000/1001 fps yields `(17, 92, 122)` and `(37, 92, 122)` at the bottom right, at times 0 and 1001/30000. Removing the last byte rejects the second frame.

```sh
python3 -B -m unittest -v
python3 -B demo.py
```
