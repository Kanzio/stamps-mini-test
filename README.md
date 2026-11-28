# Fullstack Developer Technical Assessment

Object-oriented Python 3 solutions using only the Python standard library (zero external dependencies — no `pip install` required).

## Project Structure

```text
.
├── task1_foobar.py        # Task 1: Reverse non-prime FooBar sequence (1..100)
├── task2_weather.py       # Task 2: Entrypoint for Jakarta 5-day weather forecast
├── weather/
│   ├── __init__.py        # Public exports for the weather package
│   ├── client.py          # OpenWeatherClient (.env/env loading & OpenWeatherMap v2.5 HTTP client)
│   └── service.py         # DailyForecast model, daily selection, and output formatter
├── .env.example           # Template for the OpenWeatherMap API key
├── .gitignore             # Excludes .env and Python cache files from Git
├── README.md
└── tests/
    ├── __init__.py
    ├── test_foobar.py     # Unit tests for Task 1
    └── test_weather.py    # Offline unit tests for Task 2
```

## Prerequisites

- **Python 3.9+** (verify with `python3 --version`)
- A free **OpenWeatherMap API key** from [openweathermap.org](https://openweathermap.org/) (required only for Task 2)

---

## Task 1: Reverse Non-Prime FooBar Sequence

`FooBarProgram` builds a list from `1` to `100`, iterates in reverse order, excludes prime numbers (`2`, `3`, `5`, `7`, ... while keeping `1`), replaces multiples of `3` with `Foo`, `5` with `Bar`, and both with `FooBar`, and prints the result horizontally.

### How to Run

```bash
python3 task1_foobar.py
```

### Expected Output

```text
Bar, Foo, 98, Foo, Bar, 94, Foo, 92, 91, FooBar, 88, Foo, 86, Bar, Foo, 82, Foo, Bar, Foo, 77, 76, FooBar, 74, Foo, Bar, Foo, 68, Foo, Bar, 64, Foo, 62, FooBar, 58, Foo, 56, Bar, Foo, 52, Foo, Bar, 49, Foo, 46, FooBar, 44, Foo, Bar, Foo, 38, Foo, Bar, 34, Foo, 32, FooBar, 28, Foo, 26, Bar, Foo, 22, Foo, Bar, Foo, 16, FooBar, 14, Foo, Bar, Foo, 8, Foo, 4, 1
```

## Result Task 1
<img width="534" height="76" alt="Screenshot 2026-11-28 at 12 22 40" src="https://github.com/user-attachments/assets/1e8cd3a6-1410-4271-9fe4-114284eeb840" />

---

## Task 2: Jakarta 5-Day Weather Forecast

Uses OpenWeatherMap's free **5 Day / 3 Hour Forecast** endpoint (`/data/2.5/forecast`), converts UTC timestamps into Jakarta local time using `city.timezone`, selects one representative temperature per calendar day (the reading closest to `12:00` local time), and formats the output without storing any API key in source code.

### 1. Configure Your API Key

Choose either option below (never commit your real key):

**Option A — Using a `.env` file:**

```bash
cp .env.example .env
```

Open `.env` and replace `your_api_key_here` with your real OpenWeatherMap API key:

```env
OPENWEATHER_API_KEY=your_real_api_key_here
```

**Option B — Passing an environment variable directly:**

```bash
export OPENWEATHER_API_KEY="your_real_api_key_here"
```

### 2. How to Run

```bash
python3 task2_weather.py
```

Or run inline without creating `.env`:

```bash
OPENWEATHER_API_KEY="your_real_api_key_here" python3 task2_weather.py
```

### Example Output Format

```text
Weather Forecast:
Fri, 23 Apr 2021: 16.72°C
Sat, 24 Apr 2021: 18.57°C
Sun, 25 Apr 2021: 22.35°C
Mon, 26 Apr 2021: 20.42°C
Tue, 27 Apr 2021: 23.46°C
Wed, 28 Apr 2021: 22.07°C
```

> Note: The free `/data/2.5/forecast` endpoint returns 40 intervals (120 hours = 5 days). Depending on the local time when queried, those 120 hours span 5 or 6 calendar dates.

## Result Task 2
<img width="185" height="101" alt="Screenshot 2026-11-28 at 12 23 02" src="https://github.com/user-attachments/assets/81232dfb-d0bd-4587-9fa0-f38b81016ced" />

---

## Running Unit Tests

All unit tests run offline using stubbed HTTP calls (no API key or internet connection required).

Run the entire test suite:

```bash
python3 -m unittest discover -s tests -v
```

Or run each test module individually:

```bash
python3 -m unittest tests.test_foobar -v
python3 -m unittest tests.test_weather -v
```
