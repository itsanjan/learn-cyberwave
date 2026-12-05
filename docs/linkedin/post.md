# LinkedIn post: draft

> Draft written from what was actually built and measured today. Edit it into your own voice before posting.
> About 1,300 characters (LinkedIn shows the first ~210 before "…see more", so the hook is the first 2 lines).

---

I spent today teaching a robot arm and a robot dog to follow my code, and the most valuable thing I wrote was a test that proved my first test was lying. 🤖

At the Build with Cyberwave Physical AI workshop in Pune, I built six small programs on Cyberwave digital twins, where the same Python drives the simulator and the real robot:

🦾 A joint sweep that commands every joint of an SO-101 arm and verifies it through an independent client. My first version reported a perfect 18/18 while checking nothing: it was reading back its own commands.
🗣️ "Get ready on the left… grab it… lift it." Plain English becomes an intent, and the intent picks one of 14 poses a human already checked. The AI chooses; it never invents joint angles.
🐕 A Unitree Go2 that walks and turns.
🏭 A "gemba walk": the Go2 patrols a datacenter route, checks temperature, noise and visual readings against real limits (ASHRAE 18–27 °C), and writes an inspection report. It caught the hot spot I planted in the hot aisle.
✅ CI that runs a real smoke test against the cloud on every merge, and is physically unable to start a billed sim or move a real robot.

Three lessons I'm keeping:
1. Never trust a readback from the thing you commanded.
2. Units are a safety issue. I sent ±20 *radians* before I sent ±20 degrees.
3. When the docs and reality disagree, read the source. That's how I found (and worked around) an SDK bug.

Next: the same code on a real arm, and real sensors for the inspection walk.

Thanks to Aditya Bisht, Khushi Sharma and the Cyberwave Pune chapter for hosting, and Technogise for the venue.

Stack: Python 3.12 · Cyberwave SDK (digital twins over REST + MQTT) · SO-101 arm + Unitree Go2 · GitHub Actions · Claude Code
Repo: https://github.com/itsanjan/learn-cyberwave

#PhysicalAI #Robotics #DigitalTwin #Python #Cyberwave

---

### Notes before posting
- Tag people only with their OK. The names above are from the event page.
- Add the repo link only if it's public.
- Attach the video from `media/`, or the 2 GIFs from `docs/gifs/`.
