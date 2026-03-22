---
name: Configuration Help
about: Need help with setup or configuration
title: '[CONFIG] '
labels: help wanted, question
assignees: ''

---

## Configuration Issue
Describe your configuration problem or question.

## Current Setup
- **OpenClaw Installation**: [e.g. Docker, npm, binary]
- **Skill Installation Method**: [e.g. clawhub install, manual copy]
- **Python Environment**: [e.g. virtualenv, system, conda]
- **WeChat Account Status**: [e.g. 已认证订阅号, 未认证服务号]

## Configuration Files
### .env file (remove sensitive information)
```
WECHAT_APPID=your_appid
WECHAT_SECRET=your_secret
# Other settings...
```

### Error Messages
```
Paste any error messages here
```

## Steps Taken
What have you tried so far?
1. [e.g. Installed skill via clawhub]
2. [e.g. Created .env file]
3. [e.g. Added IP to whitelist]
4. [e.g. Tested with python publisher.py status]

## Expected Result
What should happen when configured correctly?

## Actual Result
What is actually happening?

## Screenshots
If applicable, add screenshots of:
- WeChat Official Account backend
- OpenClaw interface
- Terminal output

## Network/Connectivity
- Can you access https://api.weixin.qq.com from your server?
- Is there a firewall or proxy in place?
- Are you using VPN or special network configuration?

## Testing Commands
What commands have you tried and what were the results?
```bash
# Test Python installation
python --version
pip --version

# Test skill installation
openclaw skills list | grep wechat-auto-publish

# Test configuration
cd ~/.openclaw/skills/wechat-auto-publish/src
python publisher.py status

# Test with example
python publisher.py publish articles/示例文章.md --dry-run
```

## Log Files
If available, attach or paste relevant log files:
- OpenClaw logs
- Skill execution logs
- Python error logs

## Additional Information
- Have you successfully used other WeChat API tools?
- Are there any special requirements for your WeChat account?
- Is this a personal or enterprise account?

## Checklist
- [ ] I have read the documentation
- [ ] I have checked existing issues
- [ ] I have included all configuration details
- [ ] I have removed sensitive information
- [ ] I have tested basic connectivity
- [ ] I can provide additional information if needed

## Urgency
How urgently do you need help?
- [ ] Critical - production system down
- [ ] High - blocking important work
- [ ] Medium - would like to resolve soon
- [ ] Low - just exploring

## Willingness to Debug
Are you willing to try debugging steps?
- [ ] Yes, I can run diagnostic commands
- [ ] Yes, I can provide more information
- [ ] Limited - can only provide basic info
- [ ] No - need step-by-step solution