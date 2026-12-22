# Perkgo SEO playbook

Write for someone checking an exact job pitch, company name, or payment claim. Prioritize questions a reader might need to answer before they reply or pay.

## 1. Publish short scam case files (`scams/`)

- Watch for newly reported names and aliases in FCA warnings, police and consumer-protection releases, public court filings, and original community reports. Follow a community lead back to the person or original evidence; reposts do not count as independent confirmation.
- Aim to publish a short dossier the day a new name is independently verifiable. Use the exact name and variant readers might search for. Lead with what was reported, then give the date, offer pattern, evidence, what remains unknown, and what the reader should do if contacted or if they already paid.
- Publish only with at least one verifiable official record or two independent firsthand sources, plus at least three specific facts supported by those sources. A complaint is an allegation; a regulator warning is not proof of anyone's loss. If the evidence falls short, leave the piece as a draft even if the story is getting attention. Keep personal details out and never make a scam destination clickable.
- Set `related_guide` to the best matching prevention guide and add a case-specific sentence in `related_guide_context`. The case layout also points to `/report/` and the recovery-scam guide in the final reading block.

## 2. Check emerging platforms (`checks/`)

Prefer newly surfaced small and midsize AI-training, paid-task, and cashback platforms where people are already asking an exact-name question: **Is [platform] legit?** Distinguish a real operator from a convincing impersonator; a real platform does not make every offer in its name genuine.

Answer four questions in each check:

1. **Is this the genuine platform or an impersonation?** Verify the operator, official domain, and application or sign-up route. Label uncertainty plainly.
2. **How does it pay?** Verify eligibility, rates or reward terms, payout methods and timing, and written conditions where available. Do not treat terms, submitted work, or a dashboard balance as evidence of payment.
3. **Are there fake recruiters or fake offers?** Separate documented cases from unverified reports; show how to check a message without following its links.
4. **What are the main risks?** Cover the most relevant limits, such as approval, work availability, payment disputes, upfront fees, privacy, and regional restrictions. Explain what the reader should do if something does not match.

Link to at least two distinct official operator sources and the single best Perkgo guide to spotting fake recruitment or task scams. Do not include referral links or ad slots on checks. Follow the source and review rules in [the README](../README.md#editorial-checks).

## Before you publish

- Skip generic targets like `make money online` and `best cashback`. Pick a specific name, pitch, or reader decision where the evidence adds something useful.
- Add one or two reciprocal guide and cashback recommendations when they answer the reader's next question. Distinguish an ordinary purchase reward from a demand to pay for wages or a withdrawal. Don't force links into unrelated guides.
- Write a unique search title of at most 60 characters, counting ` | Perkgo`, and a unique description of at most 155 characters. If the page heading needs more space, use `seo_title` without changing the heading or URL. Run the local production build and `python3 scripts/check-build.py`; CI blocks deployment if the generated metadata fails.
