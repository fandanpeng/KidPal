"""Temporary mutation evidence harness (planner, 261214-pet-k1a-cloud). DELETE AFTER USE."""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:/AI/KidPal-pod-channel")
SERVER = ROOT / "server"
PYTEST = [sys.executable, "-m", "pytest", "-q", "--import-mode=importlib",
          "-m", "not live"]

MUTATIONS = [
    {
        "id": "EP-B3",
        "file": ROOT / "server/gateway/front/front_app.py",
        "old": '            if awarded:\n                text_payload["data"]["points_award"] = gw_points.STORY_AWARD_POINTS',
        "new": '            if True:\n                text_payload["data"]["points_award"] = gw_points.STORY_AWARD_POINTS',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpB3StoryAwardFrontWiring::test_ep_b3_story_text_points_award_only_on_fresh_award",
    },
    {
        "id": "EP-C1",
        "file": ROOT / "server/gateway/front/front_app.py",
        "old": "        preview = gw_points.preview_pet_purchase(POINTS_STATE_PATH, item)",
        "new": "        preview = gw_points.buy_pet_item(POINTS_STATE_PATH, item)",
        "test": "acceptance/test_electronic_pet.acceptance.py::EpC1BuyIntentConfirm::test_ep_c1_buy_intent_preview_confirm_no_write",
    },
    {
        "id": "EP-C2",
        "file": ROOT / "server/gateway/front/front_app.py",
        "old": "    if not pending or not isinstance(cid, str) or cid not in pending:",
        "new": "    if False:",
        "test": "acceptance/test_electronic_pet.acceptance.py::EpC2CancelTimeoutEphemeral::test_ep_c2_cancel_timeout_and_cross_connection_no_write",
    },
    {
        "id": "EP-C6",
        "file": ROOT / "server/gateway/front/front_app.py",
        "old": '    is_pet_buy = entry.get("kind") == "pet_buy"',
        "new": '    is_pet_buy = True',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpC6OrdinaryDeductUntouched::test_ep_c6_ordinary_and_qq_deduct_do_not_touch_pet",
    },
    {
        "id": "EP-D1",
        "file": ROOT / "server/gateway/front/front_app.py",
        "old": "    await _send_pet_summary(upstream, cid)",
        "new": "    pass  # MUTATION: reinjection removed",
        "test": "acceptance/test_electronic_pet.acceptance.py::EpD1PetSummaryInjection::test_ep_d1_injected_for_all_pages_and_reinjected_after_deal",
    },
    {
        "id": "EP-D3",
        "file": ROOT / "server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md",
        "old": "buy_pet_item",
        "new": "buy_pet_iten_MUTATED",
        "test": "acceptance/test_electronic_pet.acceptance.py::EpD3PromptDiscipline::test_ep_d3_workspace_agents_pet_round_discipline",
        "all": True,
    },
    {
        "id": "EP-E1",
        "file": ROOT / "server/gateway/points.py",
        "old": '            "deleted": False,\n            "undeletable": "pet_purchase",',
        "new": '            "deleted": True,\n            "undeletable": "pet_purchase_MUTATED",',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpE1DeleteRefusalExecutor::test_ep_e1_purchase_entry_delete_refused_all_invariants",
    },
    {
        "id": "EP-A1",
        "file": ROOT / "server/gateway/points.py",
        "old": '            "purchase_ids": [],',
        "new": '            "purchase_ids": ["mut"],',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpA1PetWhitelistAndInit::test_ep_a1_pet_survives_every_write_and_initial_full",
        "all": True,
    },
    {
        "id": "EP-A4",
        "file": ROOT / "server/gateway/points.py",
        "old": '        eff["purchase_ids"] = list(eff.get("purchase_ids") or []) + [entry["id"]]',
        "new": '        eff["purchase_ids"] = list(eff.get("purchase_ids") or [])',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpA4InitRepair::test_ep_a4_single_purchase_repairs_missing_timestamps",
    },
    {
        "id": "EP-A6",
        "file": ROOT / "server/gateway/points.py",
        "old": '    if hibernating and item_id in ("yarn", "bath"):',
        "new": '    if False:',
        "test": "acceptance/test_electronic_pet.acceptance.py::EpA6RefusalsZeroWrite::test_ep_a6_refusals_ordered_zero_write",
    },
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    results = []
    for m in MUTATIONS:
        f = Path(m["file"])
        backup = Path(str(f) + ".mutbak")
        shutil.copyfile(f, backup)
        before = sha(f)
        text = f.read_text(encoding="utf-8")
        if m.get("all"):
            n = text.count(m["old"])
            if n == 0:
                results.append((m["id"], "SKIP: anchor count=0"))
                backup.unlink()
                continue
            text = text.replace(m["old"], m["new"])
        elif m.get("count"):
            idx = text.find(m["old"])
            if idx < 0:
                results.append((m["id"], "SKIP: anchor not found"))
                backup.unlink()
                continue
            text = text[:idx] + m["new"] + text[idx + len(m["old"]):]
        else:
            n = text.count(m["old"])
            if n != 1:
                results.append((m["id"], "SKIP: anchor count=%d" % n))
                backup.unlink()
                continue
            text = text.replace(m["old"], m["new"])
        f.write_text(text, encoding="utf-8", newline="")
        r = subprocess.run(PYTEST + [m["test"]], cwd=str(SERVER),
                           capture_output=True, text=True, timeout=300)
        tail = (r.stdout or "").strip().splitlines()
        summary = tail[-1] if tail else "rc=%s" % r.returncode
        f.write_bytes(backup.read_bytes())
        after = sha(f)
        restored = after == before
        backup.unlink()
        results.append((m["id"], "%s | restored=%s" % (summary, restored)))
    for rid, msg in results:
        print(rid, "->", msg)


if __name__ == "__main__":
    main()
