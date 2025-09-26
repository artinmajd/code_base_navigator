# Contributing to Moorcheh Codebase Navigator

Thank you for your interest in contributing to the Moorcheh Codebase Navigator! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Development Setup

1. Create a `.env` file based on `env.example`
2. Add your Moorcheh API key to the `.env` file
3. Test the installation:
   ```bash
   python demo.py /path/to/test/repo --query "test query"
   ```

## Making Changes

1. Create a new branch for your feature/fix
2. Make your changes
3. Test your changes thoroughly
4. Update documentation if needed
5. Submit a pull request

## Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Add docstrings for new functions/classes
- Keep functions focused and small

## Testing

Before submitting a PR, please ensure:
- [ ] All existing tests pass
- [ ] New functionality is tested
- [ ] No linting errors
- [ ] Documentation is updated

## Pull Request Process

1. Update the README.md with details of changes
2. Update the version number in setup.py
3. Add your changes to CHANGELOG.md
4. Submit the pull request

## Questions?

Feel free to open an issue for any questions or discussions!
