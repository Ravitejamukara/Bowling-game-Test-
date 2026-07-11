# Bowling Score Application

A production-style Python application and reusable library that scores one complete ten-pin bowling game.

The solution follows the coding-exercise requirements: clean scoring logic, clear validation, automated `pytest` tests, simple execution, and complete documentation.

## 1. Chosen input format

This project uses **Option B: a flat list of rolls**.

```python
[
    "8", "/", "5", "4", "9", "0", "X", "X",
    "5", "/", "5", "3", "6", "3", "9", "/",
    "9", "/", "X"
]
```

That input represents:

```text
Frame 1:  8 /
Frame 2:  5 4
Frame 3:  9 0
Frame 4:  X
Frame 5:  X
Frame 6:  5 /
Frame 7:  5 3
Frame 8:  6 3
Frame 9:  9 /
Frame 10: 9 / X
```

Accepted values:

| Input | Meaning |
|---|---|
| `X` or `x` | Strike |
| `/` | Spare |
| `0`–`9` | Pins knocked down |
| integer `0`–`9` | Also accepted |

## 2. Bowling rules implemented

### Strike

A strike knocks down all 10 pins on the first roll.

```text
Score = 10 + next two rolls
```

Example:

```text
X followed by 5 and 4 = 10 + 5 + 4 = 19
```

### Spare

A spare completes all 10 pins using two rolls.

```text
Score = 10 + next one roll
```

Example:

```text
8 / followed by 5 = 10 + 5 = 15
```

The `/` represents the exact remaining pins. Therefore, `8 /` is internally treated as `8, 2`.

### Open frame

An open frame totals fewer than 10 pins in two rolls.

```text
5 4 = 9
```

There is no bonus.

### Tenth frame

Frame 10 has special bonus-roll rules:

| Result | Allowed rolls |
|---|---|
| Open frame | exactly 2 |
| Spare | 2 rolls plus 1 bonus |
| Strike | strike plus 2 bonuses |

Examples:

```text
6 3      valid open frame
6 / X    valid spare with one bonus
X 7 2    valid strike with two bonuses
X X X    valid strike with two bonus strikes
```

## 3. Program approach

The application follows this flow:

```text
Input
  ↓
Normalize values
  ↓
Validate and parse frames 1–9
  ↓
Validate and parse frame 10
  ↓
Resolve strikes/spares into pin values
  ↓
Calculate frame scores
  ↓
Build cumulative totals
  ↓
Return 10 scores
```

### Input normalization

Examples:

```text
x      -> X
5      -> "5"
" X "  -> X
```

### Frame parsing

Frames 1–9 use normal bowling rules:

- `X` immediately completes the frame.
- A numeric first roll requires a second roll.
- The second roll may be a number or `/`.
- Invalid combinations raise `ValueError`.

Frame 10 is parsed separately because it may contain bonus rolls.

### Internal representation

Frames are stored as immutable `Frame` objects containing:

- resolved pin values
- strike status
- spare status

Examples:

```text
8 / -> (8, 2)
5 / -> (5, 5)
X   -> (10,)
```

### Scoring

```text
Strike = 10 + next 2 roll values
Spare  = 10 + next 1 roll value
Open   = current frame total
Frame 10 = sum of all valid rolls in frame 10
```

The application returns cumulative totals, not isolated frame scores.

## 4. Partial-game decision

Partial scoring is optional in the exercise.

This implementation **does not support partially complete games**.

Therefore:

- incomplete frames do not return `None`
- a complete game is required
- a valid result always contains exactly 10 integers
- incomplete games raise a clear `ValueError`

This is a deliberate design decision that keeps the public API strict and predictable.

## 5. Validation rules

Every required validation rule is implemented.

### Spare cannot be the first roll

Invalid:

```text
/ 5
```

### Frame total cannot exceed 10 without spare notation

Invalid:

```text
8 5
```

because `8 + 5 = 13`.

Correct notation:

```text
8 /
```

### Tenth-frame bonus rolls only when earned

Valid:

```text
6 3
6 / X
X 7 2
```

Invalid:

```text
6 3 X
```

The open frame did not earn a bonus.

### No rolls after a completed game

Any roll supplied after frame 10 is complete raises:

```text
ValueError: Extra rolls after game completion
```

### Invalid symbols

Only these are accepted:

```text
X x / 0 1 2 3 4 5 6 7 8 9
```

Examples such as `A`, `*`, `-`, or `10` are rejected.

### Additional validation

The code also checks:

- strike cannot be the second roll of frames 1–9
- incomplete frames
- missing tenth-frame bonus rolls
- invalid spare placement in bonus rolls
- impossible tenth-frame pin combinations
- empty input
- unsupported input types
- Boolean values

## 6. Additional assumptions

1. One complete game is scored per function call.
2. Input uses the flat-roll format.
3. Lowercase `x` is accepted and normalized.
4. Surrounding whitespace is ignored.
5. Integers `0`–`9` are accepted.
6. Boolean values are rejected.
7. `/` represents the exact remaining pins.
8. Results are cumulative.
9. A valid game returns exactly 10 integers.
10. Invalid or incomplete games raise `ValueError`.

## 7. Project structure

```text
bowling_score_app/
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
├── src/
│   └── bowling_score/
│       ├── __init__.py
│       ├── cli.py
│       └── scorer.py
└── tests/
    └── test_scorer.py
```

| File | Purpose |
|---|---|
| `scorer.py` | Normalization, validation, parsing, scoring |
| `cli.py` | Command-line interface |
| `__init__.py` | Public `score_game` export |
| `test_scorer.py` | Automated tests |
| `pyproject.toml` | Package and tooling configuration |

## 8. Setup using Windows CMD

### Step 1: Enter the project folder

```cmd
cd C:\Users\harsh\Desktop\bowling_score_app
```

### Step 2: Check Python

```cmd
py --version
```

Use Python 3.10 or newer.

### Step 3: Create a virtual environment

```cmd
py -m venv .venv
```

### Step 4: Activate it in CMD

```cmd
.venv\Scripts\activate.bat
```

Successful activation:

```text
(.venv) C:\Users\harsh\Desktop\bowling_score_app>
```

`Activate.ps1` is for PowerShell, not CMD.

### Step 5: Install dependencies

```cmd
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### Step 6: Run tests

```cmd
pytest
```

Expected result:

```text
24 passed
```

## 9. Running the application

### Provided example

```cmd
bowling-score 8 / 5 4 9 0 X X 5 / 5 3 6 3 9 / 9 / X
```

Expected output:

```python
[15, 24, 33, 58, 78, 93, 101, 110, 129, 149]
```

### Perfect game

```cmd
bowling-score X X X X X X X X X X X X
```

Expected output:

```python
[30, 60, 90, 120, 150, 180, 210, 240, 270, 300]
```

### All spares

```cmd
bowling-score 5 / 5 / 5 / 5 / 5 / 5 / 5 / 5 / 5 / 5 / 5
```

Final score:

```text
150
```

### All open frames

```cmd
bowling-score 4 5 4 5 4 5 4 5 4 5 4 5 4 5 4 5 4 5 4 5
```

Final score:

```text
90
```

## 10. Using the Python API

```python
from bowling_score import score_game

scores = score_game([
    "8", "/", "5", "4", "9", "0", "X", "X",
    "5", "/", "5", "3", "6", "3", "9", "/",
    "9", "/", "X",
])

print(scores)
```

## 11. Test commands

Run all tests:

```cmd
pytest
```

Detailed output:

```cmd
pytest -v
```

Coverage:

```cmd
pytest --cov=bowling_score --cov-report=term-missing
```

One test:

```cmd
pytest tests/test_scorer.py::test_perfect_game -v
```

## 12. Requirement traceability

| Exercise requirement | Status | Test coverage |
|---|---:|---|
| Exact provided example | Implemented | `test_provided_example_game` |
| Perfect game returns 300 | Implemented | `test_perfect_game` |
| All spares return 150 | Implemented | `test_all_spares` |
| All open frames correct | Implemented | `test_all_open_frames` |
| Tenth-frame strike + two bonuses | Implemented | Parameterized test |
| Tenth-frame spare + one bonus | Implemented | Parameterized test |
| Tenth-frame open ends game | Implemented | Parameterized test |
| Spare in first roll rejected | Implemented | Parameterized validation test |
| Invalid character rejected | Implemented | Parameterized validation test |
| Too many rolls in tenth rejected | Implemented | Parameterized validation test |
| Frame total over 10 rejected | Implemented | Parameterized validation test |
| Extra roll after completion rejected | Implemented | Parameterized validation test |
| Parameterized tests | Implemented | Multiple scenarios |
| Partial scoring | Not supported | Clearly documented |

Additional tests cover lowercase strikes, integer rolls, empty input, incomplete frames, missing bonus rolls, invalid spare placement, and impossible bonus combinations.

## 13. Worked scoring example

| Frame | Rolls | Calculation | Frame score | Cumulative |
|---:|---|---|---:|---:|
| 1 | `8 /` | `10 + next 5` | 15 | 15 |
| 2 | `5 4` | `5 + 4` | 9 | 24 |
| 3 | `9 0` | `9 + 0` | 9 | 33 |
| 4 | `X` | `10 + 10 + 5` | 25 | 58 |
| 5 | `X` | `10 + 5 + 5` | 20 | 78 |
| 6 | `5 /` | `10 + next 5` | 15 | 93 |
| 7 | `5 3` | `5 + 3` | 8 | 101 |
| 8 | `6 3` | `6 + 3` | 9 | 110 |
| 9 | `9 /` | `10 + next 9` | 19 | 129 |
| 10 | `9 / X` | `9 + 1 + 10` | 20 | 149 |

Final result:

```python
[15, 24, 33, 58, 78, 93, 101, 110, 129, 149]
```

## 14. Quality checks

```cmd
ruff check .
mypy src
pytest --cov=bowling_score --cov-report=term-missing
```

## 15. GitHub submission

Create an empty repository named `bowling-score`, then run:

```cmd
git init
git add .
git commit -m "Build production-ready bowling score application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bowling-score.git
git push -u origin main
```

Before submission, verify from a fresh terminal:

```cmd
pip install -e ".[dev]"
pytest
```
