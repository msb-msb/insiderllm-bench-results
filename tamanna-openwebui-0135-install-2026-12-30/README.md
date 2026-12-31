# Open WebUI 0.13.5: the voice guide's install commands, run as printed (Tamanna, 2026-12-30)

The voice chat guide says how we installed Open WebUI 0.13.5, but there was no record of it. The measurements on that page used 0.13.0 (`tamanna-voice-pipeline-2026-11-24`). So the page's three commands were run in a new folder.

- **Result:** they work. 263 packages installed on Python 3.12.15 with uv 0.13.0. The server answered its health check after 20 seconds, reported version 0.13.5 and served its front page (HTTP 200).
- **Not tested here:** voice mode, or any model. This checks the install and start only.
- **Files:** `check.sh` (what ran), `output.txt` (what it printed).
