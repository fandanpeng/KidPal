---
name: "qqbot-reply-diagnosis"
description: "Diagnose QQ Bot messages with no reply when channel shows connected: dm_policy drops, plugin/core mismatch, billing cooldown."
---

# Diagnose QQ Bot "no reply" failures

The QQ channel shows `connected` but user messages get no reply. Locate which layer dropped the message by reading the gateway log, then apply only the matching fix. Do not change configuration before identifying the layer.

## Steps

1. Confirm channel state: run `openclaw channels status`. It must report `connected`. If it does not, fix connection first (appId/clientSecret, token, WebSocket link) before anything else.

2. Find the message's fate in the gateway log:
   `grep -E "Processing message|Blocked|Dropped|Message processor error|channel exited|model-fetch.*status=" /tmp/openclaw/openclaw-*.log | tail -20`
   The sender's message appears as `Processing message from <openid>`. The lines right after it name the failing layer.

3. `Blocked qqbot inbound: ... dm_policy_not_allowlisted` / `Dropped inbound qqbot message` means the DM policy rejected the sender. The QQBot plugin schema forbids `"*"` inside `allowFrom` (only openids or `openclaw:approval-disabled` are accepted), while `dmPolicy: "open"` requires `"*"` — an unconfigurable combination that drops every DM. Fix: set `channels.qqbot.dmPolicy` to `allowlist` and add the sender's openid to `channels.qqbot.allowFrom`, then restart the gateway (`systemctl restart openclaw-gateway`).

4. `Message processor error: ... formatInboundEnvelope is not a function` or `channel exited: ... ingress queue is unavailable ... origin "global"` means the qqbot plugin version does not match the core runtime, or the plugin came from an untrusted source. Fix: find the official source with `openclaw plugins search qqbot`, reinstall it (`openclaw plugins install clawhub:@openclaw/qqbot --accept-capabilities` or the provider's official package), disable any older conflicting plugin so exactly one owns the `qqbot` channel id (`openclaw plugins disable qqbot`), then restart the gateway.

5. `Provider <name> is in cooldown (billing)` or model-fetch responses that are not `status=200` mean the model provider is out of credit — not a channel fault. Tell the user to top up; replies resume once the provider accepts calls again. Verify with a fresh model call returning `status=200`.

6. A log line `deliver kind=tool textLen=...` followed by a `[KidPal] ask-user question passthrough textLen=...` line and `Sent markdown chunk` means the `ask_user` question was delivered as a normal text reply (quoted from the user's original message). The user answers by replying directly in the same chat; the next plain-text message in that session is claimed as the answer — this delivery only works when the second-version answer-bypass patch is in place. If the parent's reply is still not adopted within a few seconds, first run the check script to confirm the second-version patch is applied: `python3 /opt/kidpal/openclaw-patch/261213-qqbot-ask-user-question-patch/qqbot_patch_check.py` — a `normal` verdict with `patch_level: 2` means it is; a `drift` reason mentioning `第一版` means only the first version is present (the question reaches the parent but the answer is never claimed), so re-run apply to upgrade. If instead `deliver kind=tool` has no send after it and the run ends in `stalled session: ... activeTool=ask_user` waiting for the timeout, the ask-user patch is missing from the deployed plugin. Check it first with `python3 /opt/kidpal/openclaw-patch/261213-qqbot-ask-user-question-patch/qqbot_patch_check.py` — a `drift` verdict (exit code 1) means the plugin was reinstalled or upgraded and overwrote the patched `dist/index.cjs`. Only while the patch is absent: get the answer from another surface (the main/webchat session), apply it to the artifact yourself, then hand the decision to the blocked session (`sessions_send` with the clarification and "do not call ask_user again"); restarting the gateway also clears the stuck run.

7. Verify end to end: ask the user to send a new message, then confirm the log shows `Processing message` → a successful model call (`status=200`) → `Sent markdown chunk` / `onMessageSent` for that openid. Only then report success.

## Notes

- Restarting the gateway interrupts the current session; expect the tool call to be aborted and resume after restart completes.
- Keep `channels.qqbot.groupAllowFrom` as-is when only DMs are affected.
