# Release acceptance and limitations

Five sequential feature releases: illustrated atlas, advanced search, study review, TV-friendly UI, local backup. Each source commit has independent Web, PWA and signed Android tags; companion atlas program and skill are versioned separately. Verify browser acceptance against a temporary loopback Docker container; run data tests and extracted APK asset tests, verify signer continuity, publish assets and compare SHA-256 from deployed HTTPS origin. Run standalone Docker browser tests and verify release tags point to the source commit.

Local backup contains only validated country-code marks, colors, layer preferences and presentation preferences. No passwords, cookies or arbitrary localStorage keys. Reject unknown schema/keys, invalid IDs, malformed JSON and oversized input. Explicit confirmation before replacing settings, rollback best-effort if storage writes fail.

These are pre-releases. Physical Android / TV installation, independent TV APK, commercial national-symbol clearance, authoritative country facts and terrain model remain out of scope. A browser D-pad test is not a native TV certification.

## Learning-path home integration
Three bilingual tabs, exactly three SVG cards per tab (including 320px layouts), launch through existing controllers, return to the hub, keyboard tab selection and offline assets. The historical library is limited to the three source-backed Afghanistan/Oman designs. The standalone atlas provides a reusable reference, not the complete flag game.

## Geometry optimization
Cache the flat projected path per feature while the fixed projection is reused. Country path rendering on the globe is invalidated when longitude, latitude, zoom or loaded feature count changes; cosmetic grid changes do not regenerate country paths. Verify DOM path writes rather than claim unmeasured runtime improvements.\n\n## Activity routing\nHome shows only the three learning tabs. Hash routes expose a single active panel, with Back/Forward, direct offline links and country-specific flashcards. Unknown routes return home. The independent atlas does not mount this full-game router.\n

## Backup schema 2
Include validated per-country correct/incorrect practice counts. Reject unknown codes and non-integer or out-of-range counts before storage writes. Schema 1 backups remain accepted and preserve existing practice history. No account data, cookies or arbitrary storage keys.

## Offline entry links
Navigation to the app root or index can reuse the versioned app shell even with query parameters. Fragment routing remains local. This does not cache arbitrary query strings or extend the offline fallback to other server paths. APIs retain their existing handling; authorization-bearing requests are excluded. Test fresh entry links offline after service worker control is established.
