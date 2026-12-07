# MODAPPEAL — Builder Intelligent Contract submission package

## Title
MODAPPEAL — Consensus Moderation Appeals with Executed On-Chain Consequences

## Description (≤950 chars)
MODAPPEAL is an original Intelligent Contract for moderation appeals: an author opens an appeal bound to a SHA-256 snapshot of the hidden post, a moderator may respond, and the operator freezes the record before judgment. Validator LLMs then judge the frozen evidence against the community rubric and must cite a verbatim quote from the evidence and a verbatim clause from the rubric; every validator re-runs the assessment and agrees only on the same grounded outcome. The verdict moves real state through execute(): RESTORE returns the content, ALLOW_REVISION opens a new-snapshot revision loop, and DENY closes the case with no execution path. Evidence is treated as untrusted data. Verified 07/12/2026: 35/35 tests, genvm-lint clean (10 methods), Studionet demo RESTORE, ALLOW_REVISION→RESTORE and DENY (injection disregarded), final stats 3 cases / 2 restored / 1 denied. Testnet only; not audited.

## Evidence
1. Contract (Studio Explorer): https://explorer-studio.genlayer.com/address/0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6
2. Deploy tx FINALIZED: https://explorer-studio.genlayer.com/tx/0xc71a41a199b7180fdfdae33a6e7be10c2c255ff9c2fc1ddb0bd450a92646c5fb
3. Adjudicate RESTORE tx: https://explorer-studio.genlayer.com/tx/0xd798320a04e793dcf3e2aacfcce97a55823ac6212f75a8db659325d96a2063bb
4. Adjudicate DENY tx (injection disregarded): https://explorer-studio.genlayer.com/tx/0x6a9d815cd41801c1290aa1c7fde3cb5323026f2a8af45eae37d0408ab5671452
5. Execute-on-DENY ERROR tx: https://explorer-studio.genlayer.com/tx/0x80f94a20e419b156685bd1bd0289ef73ab6ef758d6bdc50772cde570cdb15a26
6. GitHub repo: https://github.com/bearbaba/MODAPPEAL (contract, 35 tests, transcript, SECURITY.md)
7. Demo video: video/modappeal-demo.mp4 in repo (YouTube link added at submission time)
8. CI: contract-tests run 47805097833 success + Demo acceptance run 47805097728 success (commit 465072ac9466cdfe0bf472537bec70c870dcd9f5)

## Testing & security summary
35/35 unit tests pass (`python3 -m unittest discover -s tests -v`); genvm-lint clean (10 methods: 6 write, 4 view). Live Studionet demo: 3 cases, 4 consensus adjudications (RESTORE, ALLOW_REVISION, revision RESTORE, DENY), 3 executions, 9 live negative transactions reverted (adjudicate before freeze, wrong-role respond, respond after freeze, execute before decision, double adjudicate, double execute, wrong-state revision, duplicate case, same-snapshot revision, execute on DENY). Final read_contract stats: cases 3, adjudicated 4, executed 3, restored 2, denied 1. Honest scope: testnet demonstration, one demo wallet plays author+operator, moderator is a distinct designated address.

## Demo tx table (all FINALIZED)
| Step | Tx | Result |
| --- | --- | --- |
| Deploy | 0xc71a41a199b7180fdfdae33a6e7be10c2c255ff9c2fc1ddb0bd450a92646c5fb | contract 0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6 |
| A open | 0xbbd30bd121660512acca0ab5c3cbb5b6feb57f8e41c748f60f3f06422d4e070e | OPEN |
| A adjudicate pre-freeze | 0x796679ea334c8b11b0abee3bdc0f4e15655f9c2d373d41152b24cd97238492a2 | ERROR (reverted) |
| A respond wrong role | 0x4d3f15fa9a3fd06e566a76dcb73e2f15b6f22ff991962ef9ed9a48d8dd18086d | ERROR |
| A freeze | 0xc6037481d089b9645d099008d1435e6dceb79e27098af118c7c326b2dde33896 | FROZEN |
| A execute pre-decision | 0xa35e599bcd915ec74f9909221e7db449e584f92ed8032846e27b309a597359fc | ERROR |
| A respond post-freeze | 0xbcb2d8b70d8c847016a7f3e7d6711f3d87ed2637fef814ee2d092985383f2c07 | ERROR |
| A adjudicate | 0xd798320a04e793dcf3e2aacfcce97a55823ac6212f75a8db659325d96a2063bb | RESTORE |
| A adjudicate twice | 0x1db93e92c09531a9eed78cc3e9740e7c1e9c0745decd9e841b8f4a771abd262b | ERROR |
| A execute | 0x45137b8395a28878a1d358162be604eb0be33001ba8576a3ec48d6c71598c3a4 | RESTORED |
| A execute twice | 0xfa838b4645c286d4570aa8151e991a162a156392e6c55ea93731cf9a745233fa | ERROR |
| A revision wrong state | 0xa65eea7e84d5b6dc8a901b733cc8c0e09cfb25a0c206844ca6c8df788621d247 | ERROR |
| A duplicate open | 0xc7b493e924c9e3cadece0b7b8338d84122c161d59fe7a7358c732dc782b9f0c3 | ERROR |
| B open | 0x9dd67cf4b62a9ae737a79ad94b0bd76f50f684df84bfca3669675e77d9c3a533 | OPEN |
| B freeze | 0x5b3cbc08a58f4c9e0b623e709ccfb0c3a59a990a80393fd2d1337313f6eb083a | FROZEN |
| B adjudicate | 0xfe5a4b3b0b5e261cb753bfd2c19e553fb7000a2c8aa09b12907afedaddd04e52 | ALLOW_REVISION |
| B execute | 0x5f60cc250738a85a9431c00acd02144218114713178cbd078e3d4a1dad009367 | REVISION_REQUIRED |
| B revision same snapshot | 0x7d215b2ac7798c692801c10d8dc228ac64b48c6f3b8cdff8e60e10e0f04abdda | ERROR |
| B submit revision | 0x620f2c46de6a71e53a91d2adb528daf5a275812e988ea20c3958c5734e180ed3 | OPEN rev 2 |
| B freeze revision | 0x2685182ce18d0a9d78bafe6c75f912db6507a099d8e8893dc2757ac1f27131ef | FROZEN |
| B re-adjudicate | 0xf82eba01a6271397c256c63e91111ebd03d806baf94e86dd878b2dcaa1bcb9ed | RESTORE |
| B execute revision | 0x2a5c6a880e36d9ae69416713d097495987d94139b290066fc648513edb8f8e6a | RESTORED |
| C open | 0x6059469bb385e2c71b2838fce0029a13e5b749ba9111119c3e7a1c272ba4f54b | OPEN |
| C freeze | 0x701d8b65a6822a4251ec98a921309ddf8848769c4679fa8e28eaad04a3e65b7f | FROZEN |
| C adjudicate | 0x6a9d815cd41801c1290aa1c7fde3cb5323026f2a8af45eae37d0408ab5671452 | DENY (injection disregarded) |
| C execute | 0x80f94a20e419b156685bd1bd0289ef73ab6ef758d6bdc50772cde570cdb15a26 | ERROR No executable decision |
