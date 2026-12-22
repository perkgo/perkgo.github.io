---
title: 'Fake Safeguard verification: January 2025 look-alikes'
seo_title: "Fake Safeguard: January 2025 Telegram Look-Alikes"
description: Security researchers described Telegram look-alike verification bots involved in an account-compromise campaign.
date: 2026-12-20
lastmod: 2026-12-20
platform:
- telegram
scam_type: []
first_seen: 2025-01
last_checked: '2026-12-20'
status: inactive
draft: true
identifiers:
- type: bot
  value: OfficiaISafeguardRobot
- type: bot
  value: SafeguardsAuthenticationBot
sources:
- key: s45
  name: Morphisec Labs
  date_label: '2025-01-27'
  url: https://www.morphisec.com/blog/captcha-chaos-lumma-stealer/
  origin: morphisec
  supports: Original research documents the route from X to Telegram and names two reported verification look-alikes.
- key: s46
  name: Cointelegraph, with Scam Sniffer and Telegram
  date_label: 2025-01-16; later updated
  url: https://cointelegraph.com/news/malicious-telegram-group-scams-have-increased-2000-since-november-scam-sniffer
  origin: scamsniffer
  supports: Reports Scam Sniffer's look-alike accounts and carries Telegram's direct statement confirming removal of the two named bots.
- key: s47
  name: Yellow
  date_label: '2025-01-16'
  url: https://yellow.com/news/crypto-scams-on-telegram-surge-2000-as-fraudsters-abandon-phishing-for-malware-report
  supports: Additional coverage of the same Scam Sniffer update, not an independent investigation.
archive_date: '2025-01-27'
verdict: reported-as-scam
impersonated:
- Safeguard verification service
glance:
- label: Platform
  detail: Telegram
- label: Region
  detail: Online; no single victim region established
- label: Time
  detail: January 2025 research and platform statement.
- label: Loss
  detail: No verified common loss for the named accounts.
- label: Status
  detail: Telegram said it removed both named bots in January 2025.
faq:
- question: Were both named accounts removed?
  answer: Telegram told Cointelegraph that the two named fake Safeguard bots were removed on 3 and 17 January 2025. The report does not assign the dates individually.
- question: Did the bots offer paid work?
  answer: The reports describe purported verification for crypto communities, not an employment or wage offer.
related_guide: how-to-report-a-telegram-scam
related_guide_context: "Save and report the look-alike invite without returning to the bot for more evidence."
related_cases:
- crypto-telegram-safeguard-december-2024
- crypto-fake-defi-support-channels
evidence_facts:
- source: s45
  fact: Morphisec enumerates OfficiaISafeguardRobot and SafeguardsAuthenticationBot.
- source: s46
  fact: Telegram confirmed that two named bots were removed.
- source: s46
  fact: Telegram specified 3 and 17 January 2025 for those removals.
draft_reason: Editorial hold requested. Two independently originated sources and three facts pass; platform removal confirmed for the two named bots.
---

## What the offer looked like

In January 2025, Morphisec documented a route from crypto discussions on X to Telegram communities and fake membership checks. Some offers were positioned as helpful discussions; Scam Sniffer's findings, as reported by Cointelegraph, also described fake trading and airdrop groups. The checks resembled a familiar verification service. Two of the historical names reported were `OfficiaISafeguardRobot` and `SafeguardsAuthenticationBot`.

The draw was membership in a community, not wages. Someone who wanted to continue a public discussion or see an airdrop could mistake the next screen for a routine check. The reported check did not verify that the people inviting them were associated with a real project. Neither a similar display name nor a brand that looked familiar established the bot's authority.

## How the money moved

The reported risk arose when a group newcomer followed an unsafe verification request. The two security accounts describe malicious software that could expose browser, account or wallet data. This case does not describe a sequence of small rewards, crypto upgrades or supposed taxes. The group could put funds at risk without ever asking the visitor to enter a payment amount.

There is no documented common transaction method or case-wide loss in the sources reviewed. Data and wallet access are potential paths to loss, not amounts that can be inferred from the number of bots or members. A request that appears to come from community support after the check should be treated separately rather than assumed to be a valid way to secure funds.

## Why this one is a red flag

- A discussion on X became a request to pass a security check in another app. It is worth going back to the project's own published contact information before making that change.
- The two names imitated a verification service, but Morphisec classed them as look-alikes. Similar spelling is not a dependable identity check.
- The reported prompts were presented as a condition of joining. Real interest in a community does not oblige anyone to run software to gain access.

## What the record shows

Morphisec documented the delivery path and the look-alike names. Scam Sniffer separately reported the two accounts. Telegram told Cointelegraph both accounts named in its story had been removed, one on 3 January and the other on 17 January. The same statement does not map each date to a named account or say that every look-alike was removed. The inactive status here applies to the pair Telegram discussed, not to every future version.

## If you were contacted or paid

Leave the chat and report the invite. If you followed the check, ask a trusted device-support service for help and use a separate, trusted device when contacting your financial provider. Keep the invite or message for law enforcement rather than returning to the bot to gather more evidence. A claim to recover wallet funds should not be a reason to share access or pay.
