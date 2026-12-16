# Flags 0.1.0
Persian modular geography game. Educational alpha: 14 project-authored country drafts across six continents and original SVG drawings. The economy categories are illustrative, not verified current rankings; individual factual and flag geometry review pending. Reference sources: https://www.wikidata.org/wiki/Wikidata:Licensing (CC0 structured data), https://unstats.un.org/unsd/methodology/m49/ (regional taxonomy), https://european-union.europa.eu/principles-countries-history/eu-countries/greece_en (Greece). National symbol usage restrictions still apply. No commercial artwork copied. Full 195-country dataset is not included.
Docker: run bash install.sh; expose only behind HTTPS reverse proxy. Admin: /admin.html. Embed via iframe or import game.js and use <flags-game> with same-origin API. Every version requires commit, tag and release before deployment.

## Web 0.2.0 / PWA 0.1.0
Flashcard UI contract: docs/UI-UX.md. PWA install via supported browser, offline public cards after first successful cache, explicit update button when a new worker waits. Admin remains online-only. Test: python3 -m unittest discover -s tests; FLAGS_TEST_URL=http://127.0.0.1:8196 python tests/browser_ui.py (Playwright Chromium). Native APKs are separate future builds, not PWA artifacts. Rollback: use previous tagged source and image, preserve .env and flags_data volume.

## Web 0.3.0 / PWA 0.2.0
195 country records with CC0 Wikidata metadata and original schema. Public-domain/CC0 flag files admitted only after individual Commons metadata and SVG safety checks; existing original artwork remains draft where no replacement is available. See public/flag-provenance.json and docs/data-import-report.json. Missing flags and missing economy/city data are explicitly shown as incomplete. National symbol restrictions still apply. The import was stopped by HTTP 429; respect rate limits before refreshing. No claim of exhaustive verified data or exclusive ownership of public domain assets. Country language fields may contain regional or disputed classifications and need individual review.

## Canonical production URL
- Game: https://flags.masirad.ir/
- Admin: https://flags.masirad.ir/admin.html
- Android: https://flags.masirad.ir/downloads/Flags-Android-1.0.0.apk
- Domain migration and rollback: ops/domain-migration/README.md
