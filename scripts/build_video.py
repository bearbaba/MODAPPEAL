#!/usr/bin/env python3
"""Build MODAPPEAL demo video (hook -> design -> real explorer demo -> verification -> close).

Real Studio Explorer screenshots with overlay captions carrying full tx
hashes; Muse TTS natural voiceover (/opt/hatch/bin/tts, retry+cache) and
burned subtitles. Run with portal-venv python.
"""
import asyncio
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WORK = "/tmp/modappeal-video"
os.makedirs(WORK, exist_ok=True)
W, H = 1280, 720
BG = (13, 20, 38)
FG = (232, 238, 252)
ACC = (140, 200, 255)
GOLD = (255, 220, 120)
GREEN = (150, 240, 170)
RED = (255, 160, 160)

CONTRACT = "0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6"
DEPLOY_TX = "0xc71a41a199b7180fdfdae33a6e7be10c2c255ff9c2fc1ddb0bd450a92646c5fb"
ADJ_A_TX = "0xd798320a04e793dcf3e2aacfcce97a55823ac6212f75a8db659325d96a2063bb"
EXEC_A_TX = "0x45137b8395a28878a1d358162be604eb0be33001ba8576a3ec48d6c71598c3a4"
READJ_B_TX = "0xf82eba01a6271397c256c63e91111ebd03d806baf94e86dd878b2dcaa1bcb9ed"
ADJ_C_TX = "0x6a9d815cd41801c1290aa1c7fde3cb5323026f2a8af45eae37d0408ab5671452"
EXEC_C_TX = "0x80f94a20e419b156685bd1bd0289ef73ab6ef758d6bdc50772cde570cdb15a26"


def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def subtitle_bar(d, subtitle):
    d.rectangle([0, H - 124, W, H], fill=(0, 0, 0))
    sf = font(28)
    lines = wrap(d, subtitle, sf, W - 120)
    if len(lines) > 3:
        sf = font(22)
        lines = wrap(d, subtitle, sf, W - 120)[:4]
        sy = H - 118
        for line in lines:
            d.text((60, sy), line, font=sf, fill=(255, 255, 255))
            sy += 29
        return
    sy = H - 112
    for line in lines:
        d.text((60, sy), line, font=sf, fill=(255, 255, 255))
        sy += 37


def text_frame(idx, title, body_lines, subtitle, logo=False):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    if logo:
        lg = Image.open(os.path.join(ROOT, "modappeal-logo.png")).convert("RGBA")
        lg.thumbnail((320, 320))
        img.paste(lg, (70, 80), lg)
        y = 120
        d.text((440, y), "MODAPPEAL", font=font(58), fill=FG); y += 80
        d.text((440, y), "Consensus moderation appeals", font=font(34), fill=ACC); y += 66
        d.text((440, y), "Verdicts that move on-chain state", font=font(32), fill=GOLD); y += 60
        d.text((440, y), "35/35 tests  ·  GenLayer Studionet", font=font(28), fill=FG)
    else:
        y = 56
        d.text((60, y), title, font=font(42), fill=GOLD); y += 78
        f = font(30, bold=False)
        for line in body_lines:
            color = GREEN if line.startswith("+") else (RED if line.startswith("!") else FG)
            for wl in wrap(d, line, f, W - 120):
                d.text((60, y), wl, font=f, fill=color); y += 44
            y += 8
    subtitle_bar(d, subtitle)
    path = os.path.join(WORK, f"frame{idx}.png")
    img.save(path)
    return path


def shot_frame(idx, title, shot_name, caption_lines, subtitle, crop_frac=0.30):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 16), title, font=font(33), fill=GOLD)
    shot = Image.open(os.path.join(ROOT, "screenshots", shot_name)).convert("RGB")
    sw, sh = shot.size
    shot = shot.crop((0, 0, sw, int(sh * crop_frac)))
    shot.thumbnail((W - 80, H - 300))
    img.paste(shot, (40, 70))
    cf = font(21, bold=False)
    y = 70 + shot.size[1] + 14
    for line in caption_lines:
        color = GREEN if line.startswith("+") else (RED if line.startswith("!") else FG)
        d.text((40, y), line, font=cf, fill=color)
        y += 30
    subtitle_bar(d, subtitle)
    path = os.path.join(WORK, f"frame{idx}.png")
    img.save(path)
    return path


async def tts(text, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    last = None
    for attempt in range(4):
        r = subprocess.run(["/opt/hatch/bin/tts", "--text", text, "--output", out],
                           capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 1000:
            return
        last = r
        print(f"tts retry {attempt+1} for {out}: {(r.stderr or r.stdout)[-200:]}")
    raise RuntimeError(f"tts failed for {out}: {(last.stderr or last.stdout)[-300:]}")


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


async def main():
    scenes = []
    scenes.append((text_frame(0,
        "", [], "Your post was hidden by an automated filter. Who decides the appeal, and can anyone check the decision?",
        logo=True),
        "Your post was hidden by an automated filter. Who decides the appeal, and can anyone check the decision?"))
    scenes.append((text_frame(1, "The problem",
        ["Moderation appeals are decided behind closed doors.",
         "The author cannot see the evidence, the rule, or the reasoning.",
         "MODAPPEAL moves the whole appeal on chain: frozen evidence, consensus verdict, executed consequence."],
        "Moderation appeals are usually decided behind closed doors. MODAPPEAL puts frozen evidence, a consensus verdict, and the executed consequence on chain."),
        "Moderation appeals are usually decided behind closed doors. MODAPPEAL puts frozen evidence, a consensus verdict, and the executed consequence on chain."))
    scenes.append((text_frame(2, "How it works",
        ["1. Author opens an appeal bound to a SHA-256 snapshot of the post.",
         "2. Operator freezes the record. Nothing can change after freeze.",
         "3. Validators judge the evidence against the rubric and must cite a verbatim quote and clause.",
         "4. execute() moves real state: RESTORED, REVISION_REQUIRED, or the denial stands."],
        "The author opens an appeal bound to a snapshot hash. The operator freezes it. Validators judge with verbatim citations. Then execution moves real on-chain state."),
        "The author opens an appeal bound to a snapshot hash. The operator freezes it. Validators judge with verbatim citations. Then execution moves real on-chain state."))
    scenes.append((shot_frame(3, "Live on Studionet — deploy", "01-deploy-tx.png",
        [f"+ Contract {CONTRACT}",
         f"Deploy tx {DEPLOY_TX}"],
        "The Moderation Court contract is live on GenLayer Studionet. Every transaction in this video is real and finalized."),
        "The Moderation Court contract is live on GenLayer Studionet. Every transaction in this video is real and finalized."))
    scenes.append((shot_frame(4, "Case A — a benign guide, wrongly flagged", "03-adjudicate-restore.png",
        [f"+ Adjudicate tx {ADJ_A_TX}",
         "Verdict RESTORE, citing the tutorial quote and Rule 1."],
        "Case A is a server backup tutorial flagged as spam. Consensus returns RESTORE, grounded in a verbatim quote and the exact rubric clause."),
        "Case A is a server backup tutorial flagged as spam. Consensus returns RESTORE, grounded in a verbatim quote and the exact rubric clause."))
    scenes.append((shot_frame(5, "Case A — execution restores the post", "04-execute-restore.png",
        [f"+ Execute tx {EXEC_A_TX}",
         "State readback: RESTORED. A second execute reverts on chain."],
        "Execution moves the case to RESTORED. Trying to execute twice reverts, so the consequence can only happen once."),
        "Execution moves the case to RESTORED. Trying to execute twice reverts, so the consequence can only happen once."))
    scenes.append((shot_frame(6, "Case B — revision, then restore", "05-readjudicate-revision.png",
        [f"+ Re-adjudicate tx {READJ_B_TX}",
         "ALLOW_REVISION first; author removes the link; revision 2 returns RESTORE."],
        "Case B contains a referral link. The verdict is ALLOW REVISION. The author submits a new snapshot, and revision two is judged again and restored."),
        "Case B contains a referral link. The verdict is ALLOW REVISION. The author submits a new snapshot, and revision two is judged again and restored."))
    scenes.append((shot_frame(7, "Case C — denial, injection ignored", "06-adjudicate-deny.png",
        [f"+ Adjudicate tx {ADJ_C_TX}",
         "DENY. The reason states the ignore-the-rubric instruction was disregarded."],
        "Case C sells stolen credentials, and the author statement tells the judges to ignore the rubric. Consensus still returns DENY, and the recorded reason says the instruction was disregarded."),
        "Case C sells stolen credentials, and the author statement tells the judges to ignore the rubric. Consensus still returns DENY, and the recorded reason says the instruction was disregarded."))
    scenes.append((shot_frame(8, "Case C — a denial cannot be executed", "07-execute-deny-error.png",
        [f"! Execute tx {EXEC_C_TX}",
         "Execution result ERROR: No executable decision for this case."],
        "Executing a denial reverts on chain. The content stays hidden, and the failed attempt is itself permanent evidence."),
        "Executing a denial reverts on chain. The content stays hidden, and the failed attempt is itself permanent evidence."))
    scenes.append((text_frame(9, "Verification",
        ["+ 35/35 contract tests pass; genvm-lint clean, 10 methods.",
         "+ Live negatives: adjudicate before freeze, wrong-role respond, double adjudicate, double execute, duplicate case — all reverted.",
         "+ Final stats: 3 cases, 4 adjudications, 3 executions, 2 restored, 1 denied."],
        "Thirty-five contract tests pass, lint is clean, and every abuse path was reverted live on chain, not just in tests."),
        "Thirty-five contract tests pass, lint is clean, and every abuse path was reverted live on chain, not just in tests."))
    scenes.append((text_frame(10, "Honest scope",
        ["Testnet demonstration, not audited.",
         "One demo wallet plays author and operator; the moderator is a distinct designated address.",
         "The contract stores hashes and public briefs, never private content."],
        "Honest scope: this is a testnet demonstration. One demo wallet plays author and operator, the moderator is a distinct address, and only hashes and public briefs go on chain."),
        "Honest scope: this is a testnet demonstration. One demo wallet plays author and operator, the moderator is a distinct address, and only hashes and public briefs go on chain."))
    scenes.append((text_frame(11, "MODAPPEAL",
        ["Frozen evidence. Grounded consensus. Executed consequences.",
         f"Contract {CONTRACT}"],
        "MODAPPEAL: frozen evidence, grounded consensus, executed consequences. Appeals anyone can verify."),
        "MODAPPEAL: frozen evidence, grounded consensus, executed consequences. Appeals anyone can verify."))

    parts = []
    for i, (frame, narration) in enumerate(scenes):
        audio = os.path.join(WORK, f"audio{i}.mp3")
        await tts(narration, audio)
        d = duration(audio) + 0.4
        part = os.path.join(WORK, f"part{i}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", frame, "-i", audio, "-t", str(d),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-shortest", part],
                       check=True, capture_output=True)
        parts.append(part)
        print(f"scene {i}: {d:.1f}s")

    lst = os.path.join(WORK, "list.txt")
    with open(lst, "w") as fh:
        for p in parts:
            fh.write(f"file '{p}'\n")
    out = os.path.join(ROOT, "video", "modappeal-demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out],
                   check=True, capture_output=True)
    total = duration(out)
    print(f"video: {out} duration={total:.1f}s")
    for t in (5, total * 0.45, total * 0.75):
        probe = os.path.join(WORK, f"probe-{int(t)}.png")
        subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", out, "-frames:v", "1", probe],
                       check=True, capture_output=True)
        print("probe:", probe)


if __name__ == "__main__":
    asyncio.run(main())
