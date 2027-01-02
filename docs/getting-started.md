# Getting Started with Ludwig

Ludwig is a Python framework for building Web APIs, IoT systems, and AI applications with simple, readable code.

## Installation

### From GitHub

The Python distribution is named `ludwig-framework`; the import and CLI remain `ludwig`. The package named `ludwig` on PyPI is a different project. Until the first PyPI release, install from GitHub (requires Git):

```bash
python -m pip install "ludwig-framework @ git+https://github.com/ludwig-framework/ludwig.git@main"
```

For local development:

```bash
git clone https://github.com/ludwig-framework/ludwig.git
cd ludwig
pip install -e .
```

### Windows PowerShell

Start in an empty folder with Python 3.10 or newer and Git on your PATH.
Check both versions, then create a virtual environment. Calling the executables
in `.venv\Scripts` directly lets you skip activation.

```powershell
python --version
git --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "ludwig-framework @ git+https://github.com/ludwig-framework/ludwig.git@main"
.\.venv\Scripts\ludwig.exe new my-api --template api
Set-Location my-api
..\.venv\Scripts\python.exe -X utf8 -c "from app import app; app.run(host='127.0.0.1')"
```

The last command starts the generated app on this computer only. Leave it
running and open a second PowerShell window to request the list of items.

```powershell
$r = Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/api/items
$r.StatusCode
$r.Content
```

A new project returns HTTP 200 and an empty JSON array.

```text
200
[]
```

Press **Ctrl+C** in the first window to stop the server.

### Optional Dependencies

```bash
# From a source checkout
pip install -e ".[ai]"      # voice assistant, chat
pip install -e ".[vision]"  # computer vision
pip install -e ".[pi]"      # Raspberry Pi
pip install -e ".[all]"
```

## Your First Project

### Using Templates

The fastest way to start:

```bash
# Create a REST API
ludwig new my-api --template api

# Create a robot car
ludwig new my-robot --template robot

# Create a smart home
ludwig new my-home --template smart-home
```

### Manual Setup

Create `app.py`:

```python
from ludwig import App

app = App()

@app.get("/")
def home(req):
    return "Hello, Ludwig!"

@app.get("/api/hello/:name")
def hello(req):
    return {"message": f"Hello, {req.params['name']}!"}

app.run()
```

Run it:

```bash
python app.py
```

Visit `http://localhost:8000` in your browser.

## Project Templates

| Template | Use Case |
|----------|----------|
| `basic` | Simple web app |
| `api` | REST API with database |
| `web` | HTML web app |
| `robot` | Robot car with obstacle avoidance |
| `alarm` | Home security system |
| `smart-home` | Home automation |
| `garden` | Garden watering automation |
| `assistant` | Voice assistant with GPT-4 |
| `vision` | Object detection with YOLO |

## Next Steps

- [Web Development](web.md) - Build APIs and web apps
- [IoT Guide](iot.md) - Robots, alarms, smart homes
- [AI Integration](ai.md) - Voice assistants and vision
- [API Reference](api.md) - Full API documentation

## Requirements

- Python 3.10+
- No external dependencies for core features
- Platform-specific libraries for hardware (auto-detected)
