from __future__ import annotations

import json
import sys
from pathlib import Path

wrapper = Path(__file__).resolve()
source = wrapper.parents[1] / "iteration1252-c060-pause-contract" / "run_capture.py"
namespace = {"__name__": "retained_gated_harness", "__file__": str(wrapper)}
exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), namespace)

contract_path = namespace["OUT"] / "run-contract.json"
contract = json.loads(contract_path.read_text(encoding="utf-8"))
contract["invocation_argv"] = sys.argv[1:]
contract["startup_center_clicks"] = "--startup-center-clicks" in sys.argv
contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
raise SystemExit(namespace["runner"].main())
