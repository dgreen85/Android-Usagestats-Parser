# Contributing to Android Usagestats Parser

Thank you for your interest in contributing! This project welcomes contributions from everyone.

## Ways to Contribute

### 1. Add App Name Mappings

The most common contribution is adding friendly names for more apps. If you have apps that show up as package names (e.g., `com.example.myapp`), please add them!

**How to add:**

1. Fork the repository
2. Edit `parse_usagestats.py`
3. Find the `get_app_friendly_name()` function
4. Add your apps to the `name_map` dictionary:

```python
name_map = {
    # Your additions here
    'com.yourapp.package': 'Your App Name',
    
    # Existing mappings...
    'com.android.chrome': 'Chrome',
    # ...
}
```

5. Submit a pull request

**Guidelines for app names:**
- Use the official app name (check the Play Store)
- Use title case (e.g., "Google Photos" not "google photos")
- For system apps, include "Samsung" or manufacturer name
- Avoid abbreviations unless they're the official name

### 2. Report Bugs

Found a bug? Please open an issue with:
- Your Android version
- Your device manufacturer (Samsung, Google, etc.)
- What you expected to happen
- What actually happened
- Any error messages

### 3. Suggest Features

Have an idea? Open an issue with:
- Clear description of the feature
- Why it would be useful
- Example of how it would work

### 4. Improve Documentation

- Fix typos or unclear instructions
- Add troubleshooting tips
- Improve code comments
- Update the blog post

### 5. Code Improvements

- Better parsing accuracy
- Performance optimizations
- New output formats (JSON, HTML reports)
- Visualization features
- Support for different Android versions

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/android-usagestats-parser.git
cd android-usagestats-parser

# Create a branch
git checkout -b feature-name

# Make your changes
# Test with: python parse_usagestats.py

# Commit and push
git add .
git commit -m "Description of changes"
git push origin feature-name
```

Then open a pull request on GitHub.

## Code Style

- Follow PEP 8 for Python code
- Use descriptive variable names
- Add docstrings for new functions
- Keep functions focused and readable
- Add comments for complex logic

## Testing

Before submitting:
- Test with real dumpsys output
- Check that CSV exports correctly
- Verify year filtering works
- Test with edge cases (empty files, malformed data)

## Pull Request Process

1. Update README.md if needed
2. Ensure code follows existing style
3. Test your changes
4. Write a clear PR description:
   - What changed
   - Why it changed
   - How to test it

## Questions?

- Open an issue for questions
- Check existing issues first
- Be respectful and constructive

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be acknowledged in the README. Thank you for helping make this tool better!
