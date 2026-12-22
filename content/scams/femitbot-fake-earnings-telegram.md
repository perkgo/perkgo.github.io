---
title: 'FEMITBOT: Reported fake earnings in Telegram Mini Apps'
seo_title: "FEMITBOT: Reported Fake Earnings on Telegram"
description: "CTM360 reported Telegram Mini Apps that showed fake earnings and asked users to pay before withdrawing. Learn what the report verified."
date: 2026-12-20
lastmod: 2026-12-20
platform:
- telegram
scam_type:
- fake-earnings
first_seen: 2026-05
last_checked: '2026-12-20'
status: reported
draft: true
identifiers:
- type: bot
  value: Zerocap01_bot
- type: bot
  value: SpiderPool01_bot
- type: bot
  value: AiSuperBtc
- type: bot
  value: AiSuperBtcVIP01
- type: bot
  value: BBC_Serve
- type: domain
  value: zerocap[.]vip
- type: domain
  value: spiderpool[.]app
- type: domain
  value: btcaimining[.]xyz
- type: domain
  value: btcpoolok[.]cloud
- type: domain
  value: cineotv[.]one
sources:
- key: s39
  name: CTM360 Threat Intelligence Research
  date_label: 2026-05
  url: https://www.ctm360.com/reports/femitbot-telegram-mini-apps-fraud-campaigns
  origin: ctm360
  supports: Original investigation on Telegram bots and Mini Apps, fake balances and directions to deposit before withdrawal.
- key: s40
  name: CTM360, full public report
  date_label: 2026-04 on title page
  url: https://cdn.prod.website-files.com/66fbdb04ee8bb0436308fc15/69f6093b2b8fcc3f49102d63_FEMITBOT%20-%20Report%20by%20CTM360%20-%202026.pdf
  origin: ctm360
  supports: Documents historical bot and domain records. Same investigation as the landing page.
- key: s41
  name: BleepingComputer
  date_label: '2026-05-03'
  url: https://www.bleepingcomputer.com/news/security/telegram-mini-apps-abused-for-crypto-scams-android-malware-delivery/
  supports: Credits CTM360 for the examples of fake balances, withdrawal demands and suspicious downloads.
- key: s42
  name: Hungarian National Cyber Security Center
  date_label: '2026-05-05'
  url: https://nki.gov.hu/it-biztonsag/hirek/a-kiberbunozok-telegram-mini-appokat-hasznalnak-kriptovaluta-csalasok-es-malware-terjesztesere/
  supports: Government threat bulletin citing coverage of CTM360, not a police, court or regulatory case record or an independent investigation.
archive_date: '2026-05-02'
verdict: reported-as-scam
impersonated:
- BBC
- NVIDIA
glance:
- label: Platform
  detail: Telegram
- label: Region
  detail: No single victim region established
- label: Time
  detail: CTM360 report dated April 2026; published online in May.
- label: Loss
  detail: No confirmed victim total in the sources checked.
- label: Status
  detail: One independent research origin; draft only.
faq:
- question: Was this a single bot?
  answer: No. CTM360 described a network using multiple bots and Mini Apps, including historical examples listed here.
- question: Did BleepingComputer independently verify a victim's loss?
  answer: The article credits CTM360's investigation and does not report a separate victim-level loss figure.
related_guide: how-telegram-task-scams-work
related_guide_context: "Check the difference between a dashboard balance and money you can actually withdraw."
related_cases:
- crypto-fake-defi-support-channels
- crypto-telegram-safeguard-december-2024
evidence_facts:
- source: s39
  fact: CTM360 identifies Telegram Mini Apps as the platform for the fake balances.
- source: s40
  fact: The report lists Zerocap01_bot and SpiderPool01_bot as examples.
- source: s41
  fact: The report as covered by BleepingComputer describes deposit or referral demands at withdrawal.
draft_reason: Only one independent origin (CTM360) and no qualifying official case record; three fact checks passed.
---

## What the offer looked like

CTM360 documented a cluster of Telegram bots and Mini Apps it calls FEMITBOT. The researchers describe apparent crypto earnings and financial tools, alongside separate examples that borrowed branding from services people might recognise. The material in this report focuses on the fake-earnings pitch. The identifier table includes historical names recorded in CTM360's investigation; none is a recommendation or a current status check.

A Mini App can appear within Telegram instead of sending someone to a browser tab they recognise as a separate site. That made the offer feel as though it came from the messaging service, even though a bot and the company it claims to represent are separate from Telegram. The report does not establish one job title, advertised wage or invitation script for all of the different entries it describes.

## How the money moved

CTM360 describes fake balances presented as earnings and offers that created urgency. BleepingComputer, reporting on the same investigation, describes a withdrawal attempt turning into a request to deposit money or complete referral tasks. A balance visible inside the app did not show that there were funds in a bank account or wallet that the recipient could access.

These sources describe the requests to pay and do not give a reliable victim-level timeline, standard token, confirmed payout or total loss. Some variants also promoted software downloads. A suspicious download is a separate risk: a person can expose a device even if they decide not to send money. There is no need to revisit the bot to find out which variant you saw.

## Why this one is a red flag

- Telegram's familiar interface surrounded the offer, but the Mini App was not proof that Telegram had verified the seller or the earnings.
- The displayed balance and a sense of urgency came before proof of a payout. A demand for a deposit when someone asks to withdraw reverses the direction genuine pay should take.
- A referral requirement can expose other people to the offer before the original recipient knows whether the balance can be withdrawn.
- Some examples used familiar branding and asked people to get extra software. Check any purported app independently through its official publisher or store.

## What the record shows

CTM360's original research supplies the evidence for the historical identifiers and the fake-earnings presentation. BleepingComputer credits CTM360 for the investigation and does not supply a separate documented incident. The Hungarian and Peruvian alerts repeat published findings without independent case evidence. There are enough concrete facts to describe the report, but the independent-source requirement for publication is not met. No confirmed losses or general takedown were documented in the sources checked.

## If you were contacted or paid

Report the account inside Telegram without sending it more information. If you transferred money, contact your payment provider and report to the fraud authority where you live; the research doesn't establish one victim jurisdiction. If you installed anything, seek device support from a trusted source and use another trusted device to protect your accounts. Avoid anyone offering to unlock a balance or restore your device for an upfront crypto payment.
