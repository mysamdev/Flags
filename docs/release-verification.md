# Release acceptance and limitations

Five sequential feature releases: illustrated atlas, advanced search, study review, TV-friendly UI, local backup. Each source commit has independent Web, PWA and signed Android tags; companion atlas program and skill are versioned separately. Verify browser acceptance against a temporary loopback Docker container; run data tests and extracted APK asset tests, verify signer continuity, publish assets and compare SHA-256 from deployed HTTPS origin. Run standalone Docker browser tests and verify release tags point to the source commit.

Local backup contains only validated country-code marks, colors, layer preferences and presentation preferences. No passwords, cookies or arbitrary localStorage keys. Reject unknown schema/keys, invalid IDs, malformed JSON and oversized input. Explicit confirmation before replacing settings, rollback best-effort if storage writes fail.

These are pre-releases. Physical Android / TV installation, independent TV APK, commercial national-symbol clearance, authoritative country facts and terrain model remain out of scope. A browser D-pad test is not a native TV certification.
