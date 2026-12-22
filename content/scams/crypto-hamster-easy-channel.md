---
title: 'HAMSTER EASY: Reported fake game download channel'
description: ESET reported that a Telegram channel distributed spyware under the name of a popular crypto-themed game.
date: 2026-12-20
lastmod: 2026-12-20
platform:
- telegram
scam_type: []
first_seen: '2024-07-23'
last_checked: '2026-12-20'
status: reported
draft: true
identifiers:
- type: channel
  value: HAMSTER EASY (hamster_easy)
sources:
- key: s51
  name: ESET WeLiveSecurity
  date_label: '2024-07-23'
  url: https://www.welivesecurity.com/en/eset-research/tap-estry-threats-targeting-hamster-kombat-players/
  origin: eset
  supports: 'Original HAMSTER EASY finding: unofficial Telegram channel, a fake game download, Android spyware, no game functionality.'
- key: s52
  name: BleepingComputer
  date_label: '2024-07-23'
  url: https://www.bleepingcomputer.com/news/security/hamster-kombats-250-million-players-targeted-in-malware-attacks/
  supports: Reports ESET's finding without a separate analysis of the channel.
- key: s53
  name: The Record
  date_label: '2024-07-24'
  url: https://therecord.media/hamster-kombat-mobile-game-abused-by-cybercriminals-malware
  supports: Covers ESET's findings, without a second case origin or a separate loss figure.
archive_date: '2024-07-23'
verdict: reported-as-scam
impersonated:
- Hamster Kombat team
glance:
- label: Platform
  detail: Telegram
- label: Region
  detail: Online; no single victim region established
- label: Time
  detail: ESET report dated 23 July 2024.
- label: Loss
  detail: No victim-loss amount confirmed for the channel.
- label: Status
  detail: Reported unofficial channel, not a named bot.
faq:
- question: Was HAMSTER EASY a bot?
  answer: ESET identified it as an unofficial Telegram channel that shared an Android download.
- question: Did the downloaded file contain the real game?
  answer: ESET reported that the file it examined included spyware and did not offer the game's features.
related_guide: how-to-report-a-telegram-scam
related_guide_context: "Report a channel that promoted a suspicious download without opening the file again."
related_cases:
- crypto-telegram-safeguard-december-2024
- crypto-telegram-safeguard-january-2025
evidence_facts:
- source: s51
  fact: ESET identifies an unofficial channel called HAMSTER EASY.
- source: s51
  fact: The downloadable copy carried Ratel spyware.
- source: s51
  fact: The sample lacked the gameplay of the genuine game.
draft_reason: Editorial hold requested. Additionally, only one independent origin and no qualifying official case record; three fact checks passed.
---

## What the offer looked like

In July 2024, ESET documented an unofficial Telegram channel called HAMSTER EASY that shared a download presented as Hamster Kombat. The genuine game was already available through Telegram. The download used a familiar name to suggest a copy of the game or another way to play it. ESET's finding concerns the unofficial channel, not a bot called HAMSTER EASY and not a claim that the game itself contained the reported spyware.

This matters because a reader who hears there is a separate app may assume that it offers a better experience than playing inside the messaging service. Research on the channel showed the opposite: the copy did not contain the real game's features. The report does not describe a guaranteed payment, job or legitimate payout that depended on getting that file.

## How the money moved

ESET identified an Android spyware sample it calls Ratel in the fake download. The user's immediate risk came from installing something from the channel and giving it access on the device. ESET described capabilities affecting text messages, with potential consequences for accounts that rely on those messages. Seeing a request for permission does not prove the application actually needs it for gameplay.

The channel account is not a record of deposits, commissions or a blocked withdrawal. ESET did not publish a person-by-person payment history for the channel or a verified recovery total. Mention of payments in other coverage of Hamster Kombat should not be read as proof of losses from this Android download.

## Why this one is a red flag

- The channel borrowed the name of a game that already had its own route in Telegram. A download from another channel does not become official because the same name appears on both.
- The file ESET examined had none of the expected gameplay. If something presented as a game asks for access without showing the game, stop using it.
- Notification access and messages matter well beyond a game. Do not grant broad access just because an unsolicited app says it needs it.

## What the record shows

ESET provides the channel name, the date of reporting and the spyware finding. BleepingComputer and The Record describe that research rather than verifying new evidence for HAMSTER EASY. ESET also discusses different fake stores and desktop tools; those examples should not be counted as additional incidents tied to this Telegram channel. No confirmed takedown or channel-wide loss is stated in the sources reviewed.

## If you were contacted or paid

Do not reopen the file to check it. If it was installed, seek help from a trusted device support provider and use a separate device to contact your mobile carrier or bank if messages or payments look wrong. Report the channel in Telegram and contact local police for suspected theft. Treat paid offers to repair the device or recover crypto with caution.
