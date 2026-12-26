# Perkgo

Perkgo is an English-language reference site on task scams, platform checks, fraud reporting, and legitimate cashback. The production address is <https://perkgo.github.io/>. Do not add a `CNAME` or a custom domain.

## Build locally

Use Hugo Extended 0.172.4, pinned in `.github/workflows/hugo.yml`. The site uses no theme, JavaScript framework, or custom font. Node 24 and npm build the pinned Pagefind search index, and Python 3 runs the checks.

```sh
hugo --minify --panicOnWarning
npm ci --ignore-scripts
npm run build:search
python3 scripts/check-build.py --require-search
python3 -m http.server --directory public 8000
```

Open <http://localhost:8000/scams/> to try search. Rebuild the Hugo output and index after editing articles; `hugo server` alone does not refresh the Pagefind files. Search indexes published guides, cashback articles, platform checks and scam reports, not menus, policy pages, taxonomy aliases or drafts. Set `show_toc: true` on a long guide or check to enable the inline contents.

GitHub Actions builds and uploads `public/` on pushes to `main` and supports manual dispatch. The repository owner must select **Settings → Pages → Build and deployment → Source → GitHub Actions**. If the first workflow ran before enabling that setting, rerun it after enabling the source. The flow follows [Hugo's official GitHub Pages guide](https://gohugo.io/host-and-deploy/deploy-to-github-pages/).

## Analytics and search verification

GA4 measurement ID `G-27GF34BG0E` uses Google Consent Mode v2 with regional defaults. On a first visit, the tag can send cookieless signals in default-denied regions (EU/EEA, GB, CH, CA, TR, RU); the unmatched default allows analytics cookies. A saved opt-out prevents loading the tag. Advertising consent stays denied and analytics advertising features are off in the tag. Keep Google Signals and analytics advertising sharing off in the linked GA4 property. Check the privacy notice against actual property settings before publishing. Google and Bing verification files in `static/` are emitted at the site root. The repository owner handles verification and sitemap submission in those dashboards.

## Editorial checks

See the [SEO playbook](docs/SEO-PLAYBOOK.md) for topic selection, internal links, and search metadata.

- Keep slugs lowercase and hyphenated; do not rename published URLs.
- Put scam case files in `content/scams/`. Copy the draft specimen; replace its dates with verified case dates. `platform` and `scam_type` are lists. Set `draft: false` only when both checks pass: (1) at least one publicly verifiable official record (police, regulator, attorney general, court filing, or an FCA or IOSCO warning), or at least two independent sources reporting on the case firsthand; and (2) at least three specific facts directly verifiable in those sources, such as names, domains, amounts, dates, steps, or platforms. Reprints and mirrors do not count separately. A company’s own fraud warning and a security company’s original research can count as independent sources. Otherwise leave `draft: true`. Never link to a scam destination.
- Put platform checks in `content/checks/`. Use `last_checked`, `lastmod`, `verdict`, `verdict_reason`, `faq`, and a `sources` list with an ID, publisher, title, date, URL, source kind and the facts supported. `official` is reserved for the platform operator's own verified pages; classify court/registry records, original reporting and review profiles separately. Add verified operator source hosts for each new route to `CHECK_OFFICIAL_HOSTS` in `scripts/check-build.py`. Public checks require a rendered verdict, at least two distinct operator sources, and no ads or referral links. Keep unresolved checks as drafts.
- Put updated review dates in `lastmod`. File a claim about an entity only when the public sources support it. Preserve the source references and redact personal details from evidence.
- Guide and tutorial bodies start with two ordinary paragraphs so their inline ad placeholder falls after paragraph two. The case layout keeps the inline placeholder after the identifiers and the first body paragraph; the verdict is shown below the title. It is never placed in the payment-help section.
- Before launch, confirm that Contact displays the owner-provided editorial address. Provide public evidence before publishing any real archive entries. Confirm that privacy disclosures match the live AdSense and any consent setup. Before serving personalized ads to the UK, EEA, or Switzerland, review [Google’s certified consent-management requirements](https://support.google.com/adsense/answer/13554116?hl=en). There are no ad units or AdSense script; use ads.txt to verify the site and leave Auto ads off. Empty ad placeholders are disabled while ads are not active, including the desktop rail. Placement hooks are retained for later. Even with `showAdPlaceholders = true`, only a production build targeting `https://perkgo.github.io/` includes inert slot templates, and browsers mount them only at the exact origin `https://perkgo.github.io`. `hugo server`, localhost, preview domains and mirrors cannot display the slots. This flag does not load ads. Keep any future ad loader behind this same origin check and keep provider Auto ads off until separately approved. No placeholder is rendered on `/report/` or in `/checks/`.
- After launch, run `python3 scripts/check-live.py` to check that deployed files match the approved local build, including all internal targets, custom 404, `ads.txt`, `robots.txt`, and `sitemap.xml`. Run mobile Lighthouse against the deployed site. Keep Auto ads off while submitting the site with verification only.
