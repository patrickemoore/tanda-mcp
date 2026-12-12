# Disclaimer

**Unofficial.** Tanda MCP is an independent, personal project. It is not affiliated with,
endorsed by, or supported by Tanda (Workforce.com), Anthropic, OpenAI, Google or any of their
partners.

**No warranty.** The software is provided "as is", without warranty of any kind, as set out in the
Apache-2.0 licence. Use it at your own risk. The authors are not liable for any damage, data loss,
account suspension or other consequence of using it.

**Your responsibility.** You are responsible for using it in line with the terms of use, policies
and laws that apply to you, including those of Tanda and of the AI client you connect it to. Check
them before you use it.

**Not advice.** Nothing in this repository is legal, security or professional advice.

**Personal data.** Tanda MCP processes personal data about your staff, such as names, rosters,
hours worked, leave and qualifications, and passes it to the AI client you connect. If you run it,
you may be the data controller under laws such as the GDPR, the Australian Privacy Act or the Swiss
FADP, and you are responsible for having a lawful basis, keeping it secure and answering requests
from the people concerned. The server filters out the most sensitive HR fields (see
[security.md](security.md)), but whatever it returns reaches your AI provider.

**Your account, their rules.** Tanda MCP acts on your Tanda account with your token or OAuth
sign-in, and only through Tanda's published API v2. Tanda may change or block access at any time,
and automated use may breach its terms or lead to your account being limited. Do not use it to
access data you are not allowed to access, and keep request rates reasonable.

**You are the operator.** If you deploy remote mode, you run it in your own Google Cloud account.
You control, and are responsible for, its data, security and costs.

**Costs.** Remote mode is designed to stay within Google Cloud's free tier and includes a spending
limit (see [cost.md](cost.md)), but cloud bills can lag and limits can fail. Check your billing
settings, and watch your bill.

**Trademarks.** Tanda, Claude, ChatGPT, Google Cloud and other names and logos are trademarks of
their respective owners and are used here only to describe compatibility.
