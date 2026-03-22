# Contributing to WeChat Auto Publish

Thank you for your interest in contributing to WeChat Auto Publish! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and considerate of others when contributing to this project.

## How Can I Contribute?

### Reporting Bugs
- Check if the bug has already been reported in [Issues](https://github.com/yourusername/wechat-auto-publish/issues)
- Use the bug report template
- Include detailed steps to reproduce
- Include error messages and logs
- Describe expected vs actual behavior

### Suggesting Enhancements
- Check if the enhancement has already been suggested
- Use the feature request template
- Explain the use case and benefits
- Consider implementation complexity

### Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests if available
5. Commit your changes: `git commit -m 'Add amazing feature'`
6. Push to the branch: `git push origin feature/amazing-feature`
7. Open a Pull Request

## Development Setup

### Prerequisites
- Node.js >= 14.0.0
- Python >= 3.7
- Git
- WeChat Official Account (for testing)

### Local Development
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/wechat-auto-publish.git
   cd wechat-auto-publish
   ```

2. Install Python dependencies:
   ```bash
   cd src
   pip install -r requirements.txt
   ```

3. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env with your WeChat credentials
   ```

4. Test the skill:
   ```bash
   python publisher.py status
   ```

### Skill Development
- Skill logic: `scripts/` directory
- Python core: `src/` directory
- Documentation: `README.md`, `SKILL.md`
- Examples: `examples/` directory

## Coding Standards

### Python Code
- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings for functions and classes
- Write unit tests for new features
- Use meaningful variable names

### JavaScript/Node.js Code
- Use ES6+ features
- Follow consistent naming conventions
- Add JSDoc comments
- Handle errors appropriately

### Documentation
- Update README.md for user-facing changes
- Update SKILL.md for skill-specific changes
- Add comments for complex logic
- Keep examples up to date

### Commit Messages
- Use conventional commit format
- Start with type: feat, fix, docs, style, refactor, test, chore
- Keep first line under 50 characters
- Provide detailed description if needed

Example:
```
feat: add scheduled publishing feature
fix: resolve IP whitelist error handling
docs: update installation instructions
```

## Testing

### Python Tests
```bash
cd src
python -m pytest tests/
```

### Skill Tests
```bash
# Test natural language commands
帮我发布示例文章.md到微信公众号

# Test error handling
发布不存在的文章.md到微信公众号
```

### Integration Tests
1. Set up test WeChat Official Account
2. Configure IP whitelist
3. Run full publishing workflow
4. Verify draft creation

## Project Structure

```
wechat-auto-publish/
├── SKILL.md              # OpenClaw skill specification
├── package.json          # Node.js package configuration
├── README.md            # Project documentation
├── LICENSE              # MIT License
├── .clawhub.json        # ClawHub publishing configuration
├── CHANGELOG.md         # Release history
├── CONTRIBUTING.md      # This file
├── scripts/             # Skill JavaScript logic
├── references/          # Technical documentation
├── assets/              # Templates and resources
├── examples/            # Example files
└── src/                 # Python core module
    ├── publisher.py     # Main publishing script
    ├── wechat_api.py    # WeChat API wrapper
    ├── config.py        # Configuration management
    ├── requirements.txt # Python dependencies
    └── tests/           # Python tests
```

## Areas for Contribution

### High Priority
- Bug fixes and stability improvements
- Documentation improvements
- Test coverage expansion
- Performance optimizations

### Feature Development
- Scheduled publishing
- Multiple account support
- Enhanced error recovery
- More notification providers
- Analytics integration

### Documentation
- Tutorials and guides
- Video demonstrations
- Translation to other languages
- API documentation

## Release Process

1. Update version in `package.json`
2. Update `CHANGELOG.md`
3. Run all tests
4. Create release branch
5. Merge to main
6. Create Git tag
7. Build release package
8. Publish to ClawHub

## Getting Help

- Check the [documentation](README.md)
- Search existing [issues](https://github.com/yourusername/wechat-auto-publish/issues)
- Ask in [OpenClaw Discord](https://discord.gg/openclaw)
- Contact maintainers

## Recognition

Contributors will be recognized in:
- GitHub contributors list
- Release notes
- Project documentation

Thank you for contributing to make WeChat Auto Publish better! 🚀