# Postfiatd NFTokenCancelOffer Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/NFTokenCancelOffer.cpp` L31-L35 flags mask; L37-L52 preflight: empty list or > maxTokenOfferCancelCount `temMALFORMED` L40-L42, duplicate IDs rejected after sort/adjacent-find L44-L50.
- `include/xrpl/protocol/Protocol.h:72` maxTokenOfferCancelCount = 500.
- NFTokenCancelOffer.cpp L54-L95 preclaim: missing offer assumed consumed and skipped L63-L69; existing non-NFTokenOffer object gives no permission L71-L74; anyone may cancel expired L76-L78; owner always L80-L82; destination recipient always L84-L86; otherwise `tecNO_PERMISSION` for the whole transaction L89-L94.
- NFTokenCancelOffer.cpp L97-L113 doApply: deletes each existing offer via deleteTokenOffer, missing offers skipped, deletion failure `tefBAD_LEDGER` L100-L110; owner count freed per deleted offer inside deleteTokenOffer.

## Findings
- F1 (low): one unauthorized ID fails the entire batch (`tecNO_PERMISSION`, L89-L94) — batch builders must pre-filter; modelled mixed-one-bad-fails-all.
- F2 (low): missing offers are silently skipped in both preclaim and apply (L63-L69, L100) — cancel is idempotent; success does not prove the offer existed.
- F3 (info): expired offers are permissionlessly garbage-collectable (L76-L78), freeing owner reserve; live offers are owner/destination only.
- F4 (low): 500-ID cap bounds transaction size/work (Protocol.h:72); 10000 offers need 20 batches modelled.
- F5 (info): duplicate rejection prevents double-counting work in one transaction (L44-L50).

## Claim-to-evidence index
- Preflight bounds/duplicates: [source-derived] NFTokenCancelOffer.cpp#L37-L52, Protocol.h:72; cases empty-list, one-offer, max-500, over-max-501, duplicate-ids, unsorted-unique, max-cancel-count-value.
- Permission rules: [source-derived] NFTokenCancelOffer.cpp#L54-L95; cases owner-cancel, dest-cancel, anyone-cancel-expired, stranger-cancel-live, non-offer-object.
- Missing-offer idempotence: [source-derived] NFTokenCancelOffer.cpp#L63-L69, L100; cases missing-offer-skipped, apply-none-exist.
- Batch atomicity of permission: [source-derived] NFTokenCancelOffer.cpp#L89-L94; cases mixed-one-bad-fails-all, mixed-all-ok.
- Apply deletion: [source-derived] NFTokenCancelOffer.cpp#L97-L113; case apply-deletes-existing. [unsupported] live tefBAD_LEDGER path.
- Account deletion interaction: [source-derived] expired offers of a deleted owner remain anyone-cancellable (L76-L78) and consumed offers skip (L63-L69); cases account-deletion-owner-gone-expired-cleanup, account-deletion-offer-consumed. [unsupported] live deleted-owner ledger state.
- Resource exhaustion: [modelled] 500 cap; cases resource-exhaustion-500-batch, resource-exhaustion-batches-10000. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/nftcanceloffer.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
