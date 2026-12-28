# Deploy and Host Hermes Agent on Railway

[![Deploy on Railway](https://railway.com/button.svg)](https://railway.com/new/template/hermes-agent-dashboard?referralCode=sLjDXb&utm_medium=integration&utm_source=button&utm_campaign=hermes-agent-dashboard)

[Hermes Agent](https://github.com/NousResearch/hermes-agent) is Nous Research's self-improving AI agent. It remembers you across sessions, writes its own skills, runs scheduled jobs and talks to you on Telegram, Discord, Slack and more. This template runs the official image with the password-protected web dashboard, the in-browser chat and the messaging gateway, with all agent state stored on a volume.

## About Hosting Hermes Agent

One service, one volume at `/opt/data`. The official `nousresearch/hermes-agent` image runs a password-protected **web dashboard** for chat, sessions, models, API keys, skills, scheduled jobs and logs. The **gateway** handles messaging platforms and scheduled jobs. On larger instances it also runs dashboard chats. Memory, skills, sessions, settings and API keys live on the volume and survive redeploys.

## Common Use Cases

- A personal assistant on Telegram that remembers context and runs tasks while you are away
- Scheduled agent jobs: daily briefings, feed or price monitoring, reports delivered to chat
- A browser-accessible agent with terminal, web and headless-browser tools, without running anything locally
- Trying Hermes with any model via OpenRouter, Nous Portal, Anthropic, OpenAI and other providers

## Dependencies for Hermes Agent Hosting

- An LLM provider: an OpenRouter key, another provider's API key, or a Nous Portal login
- Optional: a Telegram bot token from [@BotFather](https://t.me/BotFather) (or Discord/Slack credentials)

### Deployment Dependencies

- [Hermes Agent on GitHub](https://github.com/NousResearch/hermes-agent)
- [Hermes Agent docs](https://hermes-agent.nousresearch.com/docs/)
- [OpenRouter](https://openrouter.ai/keys) for API keys

### Implementation Details

**First login:** open your Railway domain. Sign in as `admin` with `HERMES_DASHBOARD_BASIC_AUTH_PASSWORD` from the service's Variables tab.

**Connect a model:** do one of the following:

- Set `OPENROUTER_API_KEY` at deploy time.
- Add a key on the dashboard's **Keys** page.
- Type `/login` in the **Chat** tab to use Nous Portal.

Then open **Models** and pick a model. The default is Claude Opus 4.6, which is capable but expensive. Choose a cheaper model for everyday use.

**Telegram:** set `TELEGRAM_BOT_TOKEN`. Put your numeric Telegram user ID in `TELEGRAM_ALLOWED_USERS` (comma-separated for several). Anyone not on the list gets a pairing code instead of access, which you can approve on the **Pairing** page. Discord, Slack and other channels are configured on the **Channels** and **Keys** pages.

**Upgrading.** In Settings → Source, change the image to `nousresearch/hermes-agent:v1.1.2` and redeploy. Keep the volume and sign-in variables. Read **Upgrading from 0.23** first if you still run 0.23.

**Memory and chat**

- On a fresh volume with a memory limit of 512 MiB or less and no messaging bot configured, the template sets `dashboard.sessions` to `legacy` in `/opt/data/config.yaml`. This runs chat inside the dashboard and saves the memory of a separate gateway. It leaves existing configuration files alone. On small instances the dashboard waits up to 90 seconds for background plugin installation to finish so the two processes do not compete for memory during startup.
- For an existing dashboard-only installation at 512 MiB, set `dashboard.sessions` to `legacy` in the configuration editor and restart. Changing the image alone keeps your previous settings.
- Give the service at least 1 GB before enabling messaging or scheduled jobs. To move chat to the full gateway, set `dashboard.sessions` to `gateway` and restart. Allow 2 GB or more for heavy use or the headless browser tool.

Notes and limits:

- The agent's terminal tool runs commands inside the container. The Docker terminal backend is not available on Railway.
- The dashboard password protects an agent that can run shell commands. Keep it strong and rotate it by changing the variable and redeploying.

### Upgrading from 0.23

Hermes 0.23.x has a high-severity hole that is fixed only in 1.0.1 and later ([CVE-2026-153026](https://github.com/NousResearch/hermes-agent/security/advisories/GHSA-jhq9-2fj9-wjvq)). A crafted link opened in a browser that is signed in to your dashboard can overwrite or empty any file Hermes can write, such as `.env`, `config.yaml` or `auth.json`. Move to `nousresearch/hermes-agent:v1.1.2` as described under **Upgrading** above. Your variables and start command stay as they are, and the config is migrated on the first boot, with a backup in `/opt/data/backups/config/`.

What changes:

- **Memory.** The default configuration runs a separate gateway from startup. See **Memory and chat** above for smaller deployments.
- **Slash commands:** `/reload-mcp` and `/reload-skills` are now `/reload mcp` and `/reload skills`, and `/heartbeat` is part of `/loop`. `/resume` is the one way back to an old chat and `/verbose` the one detail command. The old names reply with the new spelling, so update scheduled prompts or scripts that type them.
- **Webhooks:** generic senders must sign with `X-Webhook-Signature-V2` and `X-Webhook-Timestamp` (HMAC-SHA256 of `<timestamp>.<body>`). The old body-only `X-Webhook-Signature` gets a 401. GitHub and Linear signatures keep working.
- **Subagents** no longer stop at 250 steps. Set `delegation.max_iterations` in the config to bring a cap back.
- **Feishu/Lark, Weixin, QQ Bot, DingTalk, WeCom and Yuanbao** are plugins now, and so are ByteRover and RetainDB memory. A home that used them gets the plugin installed with the same settings.
- **Scheduled jobs created from a dashboard chat** deliver to the new Inbox instead of that chat.
- **Deprecation banner:** the dashboard calls itself deprecated in favour of the gateway's Webapp and suggests `hermes gateway migrate --backends`. This template keeps serving the dashboard on its domain. That move hasn't been tested here, so dismiss the banner rather than applying it.

## Why Deploy Hermes Agent on Railway?

Railway is a singular platform to deploy your infrastructure stack. Railway will host your infrastructure so you don't have to deal with configuration, while allowing you to vertically and horizontally scale it.

By deploying Hermes Agent on Railway, you are one step closer to supporting a complete full-stack application with minimal burden. Host your servers, databases, AI agents, and more on Railway.
