# film

`render.py` draws the 22-second film frame by frame: a dot-matrix Earth built from a real land mask (`global_land_mask`), gold lap rings that grow with the counters, a pull-back to true Earth–Moon scale, and the verdict card. `sound.py` synthesises the soundtrack (pad, footsteps that speed up, a whoosh on the pull-back, a rising tone, the result chord).

```bash
python sound.py
python render.py out.mp4            # whole film
python render.py a.mp4 0 330        # or render halves in parallel
```
Mux with ffmpeg: `ffmpeg -i out.mp4 -i sound.wav -c:v copy -c:a aac -shortest final.mp4`.
