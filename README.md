# Appointment Scheduler

A small appointment booking web app that runs locally in your browser.

## Prerequisites

- Python 3.14

## 1. Create a virtual environment

Open a terminal in the project folder and run:

```bash
python3.14 -m venv .venv
```

## 2. Activate the virtual environment

```bash
source .venv/bin/activate
```

## 3. Install the dependencies

```bash
pip install -e .
```

## 4. Start the server

```bash
uvicorn app.main:app --reload
```

## 5. Open the app in your browser

Go to: http://localhost:8000

## 6. Stop the server

Press `Ctrl + C` in the terminal where the server is running.

> Tip: when you are done, you can leave the virtual environment with `deactivate`.