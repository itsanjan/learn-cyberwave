# learn-cyberwave

Hands-on scripts for [Cyberwave](https://cyberwave.com), a platform for controlling robots and sensors as digital twins. The same code runs against a simulated twin and a real robot.

## Setup

Requires Python 3.10+ (the Cyberwave SDK does not support Python 3.9).

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install cyberwave python-dotenv
```

Create your environment file:

```bash
cp .env.example .env
```

Then fill in `.env`:

- `CYBERWAVE_API_KEY`: create one under **Profile → API Tokens** on cyberwave.com.
- `CYBERWAVE_ENVIRONMENT_ID`: the UUID of an environment from cyberwave.com. Required with SDK 0.7.6.
- `CYBERWAVE_WORKSPACE_ID`: only needed if your token covers more than one workspace.

Never commit `.env`. It is listed in `.gitignore`.

## Scripts

| File | What it does |
|---|---|
| `01_hello_twin.py` | Creates an SO101 arm twin in the playground sim and moves one joint |

## Notes

- Joint angles default to radians on arm twins. Always pass `degrees=True` or `degrees=False`.
- SO101 joints are named `_1` through `_6`, where `_1` is shoulder pan and `_6` is the gripper.
- The first command sent to a twin can be dropped while the controller attaches. Wait a few seconds after connecting.

## Resources

- Docs: https://docs.cyberwave.com
- Python SDK: https://github.com/cyberwave-os/cyberwave-python
