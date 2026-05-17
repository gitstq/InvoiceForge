# Contributing to InvoiceForge

Thank you for your interest in contributing to InvoiceForge! 🎉

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/InvoiceForge.git`
3. Create a virtual environment: `python -m venv venv && source venv/bin/activate`
4. Install in development mode: `pip install -e .`
5. Run tests: `python -m unittest discover tests`

## Development Guidelines

### Code Style
- Follow PEP 8
- Use type hints where appropriate
- Add docstrings to all public functions and classes
- Keep functions focused and small

### Commit Messages
Follow the [Angular Commit Convention](https://conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test addition or modification
- `chore:` Build or tooling changes

### Pull Request Process
1. Update documentation if needed
2. Add tests for new features
3. Ensure all tests pass: `python -m unittest discover tests`
4. Keep PRs focused on a single concern

## Reporting Issues

When reporting issues, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages or stack traces

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
