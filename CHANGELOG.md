# Changelog

All notable changes to the WeChat Auto Publish skill will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-01

### Added
- Initial release of WeChat Auto Publish skill
- Core functionality: publish Markdown articles to WeChat Official Account
- Natural language command interface
- Automatic cover image matching
- Batch publishing support
- Complete error handling and logging
- Environment variable configuration
- Comprehensive documentation
- Example files and templates

### Features
- Single article publishing: `帮我发布文章.md到微信公众号`
- Specified cover image: `发布文章.md，封面用images/封面.jpg`
- Batch publishing: `发布本周的所有文章`
- System status check: `检查微信公众号状态`
- Article validation and formatting
- Front Matter support (title, author, date, tags, summary)
- Material library integration
- Draft management

### Technical
- Python 3.7+ compatibility
- OpenClaw >=1.0.0 compatibility
- MIT License
- Complete privacy protection (no hardcoded credentials)
- Production-ready error handling
- Performance optimizations

## [Unreleased]

### Planned Features
- Scheduled publishing
- Multiple account support
- Enhanced cover image matching
- Analytics integration
- Team collaboration features
- More notification providers
- Advanced templating system

### Known Issues
- Requires certified WeChat Official Account
- IP whitelist configuration needed
- Image upload size limitations
- API rate limiting considerations

---

## Versioning Scheme

- **Major version (1.x.x)**: Breaking changes, major new features
- **Minor version (x.1.x)**: New features, backward compatible
- **Patch version (x.x.1)**: Bug fixes, minor improvements

## Release Process

1. Update version in `package.json`
2. Update this CHANGELOG.md
3. Create Git tag: `git tag v1.0.0`
4. Push tag: `git push origin v1.0.0`
5. Create GitHub release
6. Update ClawHub listing

## Contributing to Changelog

When adding new entries:
- Use present tense ("Add feature" not "Added feature")
- Reference issues/PRs when applicable
- Group changes under Added/Changed/Deprecated/Removed/Fixed/Security
- Follow the existing format

## Links

- [GitHub Repository](https://github.com/yourusername/wechat-auto-publish)
- [ClawHub Listing](https://clawhub.com/skills/wechat-auto-publish)
- [OpenClaw Documentation](https://docs.openclaw.ai)
- [WeChat Official Account Documentation](https://developers.weixin.qq.com/doc/offiaccount/Message_Management/Batch_Sends_and_Originality_Checks.html)