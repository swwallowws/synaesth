# synaesth

Pick an mp3 and watch it: a waveform circle with particles that rush outward on the bass.

## Run it

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python flaskr/server.py
```

The server prints the address to open, on your local network at port 9999. Pick a song, press
Send, then press play.

## Test it

```sh
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
```
