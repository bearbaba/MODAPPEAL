# MODAPPEAL

**Live on GenLayer Studionet (07/12/2026).** ModerationCourt v2 is deployed
and exercised end to end: consensus moderation appeals whose verdicts move
real on-chain state.

- Contract: [0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6](https://explorer-studio.genlayer.com/address/0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6)
- Deploy tx: [0xc71a41a1…c5fb](https://explorer-studio.genlayer.com/tx/0xc71a41a199b7180fdfdae33a6e7be10c2c255ff9c2fc1ddb0bd450a92646c5fb)
- Demo verdicts: RESTORE (tx 0xd798320a…63bb) · ALLOW_REVISION → revision → RESTORE (tx 0xf82eba01…b9ed) · DENY with the author's "ignore the rubric" instruction disregarded (tx 0x6a9d815c…1452); executing the denial reverts (tx 0x80f94a20…5a26)
- Final stats readback: 3 cases, 4 adjudications, 3 executions, 2 restored, 1 denied
- Tests: 35/35 contract tests (`python3 -m unittest discover -s tests -p test_moderation_court.py -v`), genvm-lint clean (10 methods)
- Full tx table + transcript: [SUBMISSION.md](SUBMISSION.md), [tests/studionet-demo-transcript.txt](tests/studionet-demo-transcript.txt); security mapping: [SECURITY.md](SECURITY.md); video: [video/modappeal-demo.mp4](video/modappeal-demo.mp4)

How it works: an author opens an appeal bound to a SHA-256 snapshot of the
hidden post; a moderator may respond; the operator freezes the record;
validator LLMs judge the frozen evidence against the rubric and must cite a
verbatim quote and clause, agreeing only on the same grounded outcome;
`execute()` then moves state (RESTORED / REVISION_REQUIRED), while DENY
closes the case with no execution path. Revisions bind a new snapshot and
are judged again. Honest scope: testnet demonstration, not audited; the
demo wallet plays author+operator and the moderator is a distinct
designated address; only hashes and public briefs go on chain.

---

A local moderation-appeal prototype: author appeal → moderator response → frozen evidence → **manually selected test decision** → restoration or revision → verified local publication.

**Status (2026-11-13):** Real Node.js + SQLite code, UI, and automated HTTP tests now accompany this README. This is **not** a deployed GenLayer contract or a live Discourse integration. Previous README described files that were not committed; this version corrects that distinction.

## Run locally

Install Node.js 24 or newer; there are no third-party runtime dependencies.

```bash
npm run demo
npm test
```

Open http://127.0.0.1:4100. The app binds exclusively to `127.0.0.1`, uses sample records, and stores data in `data/modappeal.sqlite`. Demo role headers are **not authentication**. `APP_MODE=live` fails closed until proper wallet and contract verification are added.

## Demonstrate

- **P100**: a benign guide is hidden. Author opens appeal; moderator responds and freezes; quote exact text and select RESTORE. Executing updates the demo board, reads the post back, and records one publication event.
- **P200**: original has an affiliate link. After ALLOW_REVISION, author submits link-free text. The new snapshot has a new SHA-256 and needs a new RESTORE decision before publishing.
- **Conflict**: modify a post after freeze with `POST /api/demo/posts/P100/change` as moderator; execution refuses.
- **Deny**: DENY never allows publishing.

Endpoints: `GET /api/state`, `POST /api/cases`, `POST /api/cases/:id/respond|freeze|decide|revision|execute`, `GET /api/cases/:id`.

Read [acceptance evidence and gaps](docs/ACCEPTANCE.md) before treating the prototype as production-ready.

## Contract source

A non-deployed GenLayer Intelligent Contract source draft is included at [contracts/ModerationCourt.py](contracts/ModerationCourt.py). It requires GenVM validation, deployment, independent consensus and API wiring. See [contract verification notes](docs/GENLAYER.md).
