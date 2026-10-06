import json
import subprocess
import sys
from pathlib import Path


def test_agent_lifecycle():
    root = Path(__file__).resolve().parents[1]
    proc = subprocess.Popen([sys.executable, str(root / "src" / "benchmark_agent.py")], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    assert proc.stdin and proc.stdout
    def send(value):
        proc.stdin.write(json.dumps(value) + "\n")
        proc.stdin.flush()
        return json.loads(proc.stdout.readline())
    assert send({"type":"initialize","protocol_version":"1.0","request_id":"d0","game_id":"g","seat":0,"ruleset":"triad-bluff-v1","config":{"max_turns":1000}})["type"] == "ready"
    obs = {"phase":"PLACE","hand":[{"card_ref":"h0","rank":"A"}],"pending_claim":None}
    assert send({"type":"act","protocol_version":"1.0","game_id":"g","request_id":"d1","observation":obs})["type"] == "action"
    assert send({"type":"game_over","protocol_version":"1.0","game_id":"g","request_id":"d2","outcome":{}})["type"] == "done"
    proc.stdin.close()
    assert proc.wait(timeout=5) == 0


def test_committed_contract_hashes():
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, str(root / "tools/check_contract.py")], check=True)
