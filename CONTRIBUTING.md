# Contributing to SDL_Pi_HDC1000

Thanks for your interest in contributing! Here's how to get started.

## Development Setup

1. **Clone the repo:**

   ```bash
   git clone https://github.com/walkthenose75/SDL_Pi_HDC1000.git
   cd SDL_Pi_HDC1000
   ```

2. **Create a virtual environment:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dev dependencies:**

   ```bash
   pip install pytest flake8
   ```

## Running Tests

Tests use mocked I2C so they run on any platform (no Pi required):

```bash
python -m pytest tests/ -v
```

## Linting

```bash
flake8 SDL_Pi_HDC1000.py --max-line-length=100
```

## Submitting Changes

1. Fork the repo and create a feature branch
2. Make your changes
3. Ensure tests pass and linting is clean
4. Submit a pull request with a clear description

## Reporting Issues

If you find a bug or have a feature request, please [open an issue](https://github.com/walkthenose75/SDL_Pi_HDC1000/issues).

## Code Style

- 4-space indentation
- Max line length: 100 characters
- Docstrings on all public methods
- Type hints are welcome but not required
