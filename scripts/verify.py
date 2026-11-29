"""Portable CLI, packaging and submission-identity checks. Python stdlib only."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/SongYZZZ/moon-liberty"
NAME = "MoonLiberty"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--executable", required=True, type=Path)
    ap.add_argument("--identity", action="store_true")
    ap.add_argument("--benchmark", action="store_true")
    args = ap.parse_args()
    exe = args.executable.resolve()
    count = 0

    def run(*argv, code=0, parse=True):
        nonlocal count
        p = subprocess.run([str(exe), *map(str, argv)], cwd=ROOT, text=True,
                           encoding="utf-8", capture_output=True, timeout=30, check=False)
        assert p.returncode == code, (argv, code, p.returncode, p.stdout, p.stderr)
        count += 1
        return json.loads(p.stdout) if parse else p

    basic = ROOT / "tests/fixtures/basic.lib"
    bad = ROOT / "tests/fixtures/bad-reference.lib"
    query = ["query", basic, "--cell", "INV_X1", "--pin", "Y", "--related", "A",
             "--table", "cell_rise", "--slew", "6e-11", "--load", "1.1e-14", "--json"]
    assert run("inspect", basic, "--json")["cells"] == 2
    assert run("lint", basic, "--json")["errors"] == 0
    rejected = run("lint", bad, "--json", code=1)
    findings = {f["code"]: f for f in rejected["findings"]}
    assert {"NegativeArea", "UnknownSignal", "UnknownRelatedPin"} <= findings.keys()
    pin_error = findings["UnknownRelatedPin"]
    assert pin_error["path"] == "bad/cell:INV/pin:Y/timing:NO_PIN"
    assert (pin_error["line"], pin_error["column"]) == (9, 7)
    reference_delay = run(*query)["seconds"]
    assert math.isclose(reference_delay, 9e-11, rel_tol=1e-12)
    out_of_range = query.copy()
    out_of_range[out_of_range.index("--slew") + 1] = "1e-6"
    assert "OutOfRange" in run(*out_of_range, code=2, parse=False).stderr
    assert run(*out_of_range, "--policy", "clamp")["clamped"]
    assert run(*out_of_range, "--policy", "extrapolate")["extrapolated"]
    assert run("diff", basic, basic, "--json")["total_changes"] == 0
    rows = run("truth", "!(A & B)", "--json")["rows"]
    assert [r["output"] for r in rows] == [True, True, True, False]
    assert run("truth", "A", "--max-inputs", "1.00000000000000001", code=2, parse=False).stderr
    assert run("diff", basic, basic, "--max-changes", "2.00000000000000001", code=2, parse=False).stderr
    assert run("--version", parse=False).stdout.strip() == "moon-liberty 0.5.0"
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cli-", dir=artifacts) as tmp:
        target = Path(tmp)
        output = target / "normalized.lib"
        run("normalize", basic, "-o", output, "--json")
        before = hashlib.sha256(output.read_bytes()).hexdigest()
        refused = run("normalize", basic, "-o", output, "--json", code=2, parse=False)
        assert refused.stderr and hashlib.sha256(output.read_bytes()).hexdigest() == before
        run("normalize", basic, "-o", output, "--force", "--json")
        assert run("diff", basic, output, "--json")["total_changes"] == 0
        changed = target / "changed.lib"
        changed.write_text(basic.read_text(encoding="utf-8").replace("area : 2.0", "area : 2.5"), encoding="utf-8")
        difference = run("diff", basic, changed, "--json", code=1)
        assert difference["total_changes"] == 1, difference

        # Trace one actual timing-table change from the diff to its SI result.
        revised = target / "revised.lib"
        original = basic.read_text(encoding="utf-8")
        old_values = 'values ("0.02, 0.06", "0.12, 0.16")'
        new_values = 'values ("0.06, 0.10", "0.16, 0.20")'
        assert original.count(old_values) == 1
        revised.write_text(original.replace(old_values, new_values), encoding="utf-8")
        timing_diff = run("diff", basic, revised, "--json", code=1)
        assert timing_diff["total_changes"] == 1 and not timing_diff["truncated"], timing_diff
        timing_change, = timing_diff["changes"]
        assert timing_change["kind"] == "modified" and not timing_change["preview_truncated"]
        assert "INV_X1" in timing_change["path"] and "cell_rise" in timing_change["path"]
        assert "values" in timing_change["path"], timing_change
        revised_delay = run("query", revised, *query[2:])["seconds"]
        assert math.isclose(revised_delay, 1.3e-10, rel_tol=1e-12)

        subset = target / "inv.lib"
        run("extract", revised, "--cells", "INV_X1", "-o", subset, "--json")
        assert run("inspect", subset, "--json")["cell_names"] == ["INV_X1"]
        assert run("lint", subset, "--json")["errors"] == 0
        subset_delay = run("query", subset, *query[2:])["seconds"]
        assert math.isclose(subset_delay, revised_delay, rel_tol=1e-12)
        assert "InvalidLibrary" in run("diff", basic, bad, "--json", code=2, parse=False).stderr
        malformed = target / "broken.lib"
        malformed.write_text("library(x){cell(A){", encoding="utf-8")
        failed = run("normalize", malformed, "-o", target / "absent.lib", code=2, parse=False)
        assert failed.stderr and not (target / "absent.lib").exists()
        invalid_utf8 = target / "utf8.lib"
        invalid_utf8.write_bytes(b"\xff\xfe")
        assert run("inspect", invalid_utf8, code=2, parse=False).stderr
        # Illegal characters cannot hide in comments or publish partial output.
        for label, comment in (("block", "/*\x00*/"), ("line", "//\x00\n")):
            source = target / f"nul-{label}.lib"
            source.write_text("library(x){" + comment + "}", encoding="utf-8")
            absent = target / f"nul-{label}-output.lib"
            failed = run("normalize", source, "-o", absent, code=2, parse=False)
            assert "InvalidCharacter" in failed.stderr and not absent.exists()
        for index, newline in enumerate(("\n", "\r\n")):
            source = target / f"continued-{index}.lib"
            source.write_bytes(("library(x){cell(C){area:1\\" + newline + ";}}").encode())
            assert run("lint", source, "--json")["errors"] == 0
        signed = target / "bom.lib"
        signed.write_bytes(b"\xef\xbb\xbf" + basic.read_bytes())
        assert run("lint", signed, "--json")["errors"] == 0
        unsigned = target / "bom-normalized.lib"
        run("normalize", signed, "-o", unsigned, "--json")
        assert not unsigned.read_bytes().startswith(b"\xef\xbb\xbf")
        assert run("diff", basic, unsigned, "--json")["total_changes"] == 0
        # A malformed integer cannot silently turn into a truncated limit.
        assert run("truth", "A", "--max-inputs", "1.5", code=2, parse=False).stderr
        # Failure paths must preserve an existing output and neighboring data.
        run("normalize", malformed, "-o", output, "--force", code=2, parse=False)
        assert hashlib.sha256(output.read_bytes()).hexdigest() == before
        missing = target / "missing-parent" / "out.lib"
        run("normalize", basic, "-o", missing, code=2, parse=False)
        assert not missing.exists()
        directory_output = target / "directory-output"
        directory_output.mkdir()
        keeper = directory_output / "keep.bin"
        keeper.write_bytes(b"preserve")
        run("normalize", basic, "-o", directory_output, "--force", code=2, parse=False)
        assert keeper.read_bytes() == b"preserve"
        assert not list(target.glob("*.moonliberty-*.tmp"))

    sources = [p for p in ROOT.rglob("*.mbt") if not any(part in
               {".mooncakes", "_build", ".tools", "artifacts"} for part in p.parts)]
    effective = sum(1 for p in sources for line in p.read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.lstrip().startswith("//"))
    report = {"cli_assertions": count, "moonbit_files": len(sources),
              "effective_moonbit_lines": effective, "identity_checked": args.identity,
              "review_scenarios": {
                  "lint_rejection": {key: pin_error[key] for key in ("code", "path", "line", "column")},
                  "nldm_query": {"reference_seconds": reference_delay, "out_of_range_exit": 2},
                  "revision_audit": {
                      "changed_path": timing_change["path"],
                      "revised_seconds": revised_delay,
                      "extracted_seconds": subset_delay,
                  },
              }}
    if args.identity:
        proposal = (ROOT / "PROJECT_APPLICATION.md").read_text(encoding="utf-8")
        module = (ROOT / "moon.mod").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        assert NAME in proposal and REPOSITORY in proposal and len(proposal) <= 2200
        assert not any(old in proposal for old in ["MoonFirmware", "MoonDBC", "moon-firmware", "moon-dbc"])
        assert f'name = "SongYZZZ/moon-liberty"' in module and REPOSITORY in module
        assert NAME in readme and REPOSITORY in readme
        remote = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT,
                                text=True, capture_output=True, check=True).stdout.strip()
        assert remote.removesuffix(".git") == REPOSITORY, remote
        commits = int(subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=ROOT,
                                    text=True, capture_output=True, check=True).stdout)
        assert commits >= 11, commits
        report["commits"] = commits
    if args.benchmark:
        real = ROOT / "tests/fixtures/ihp-sg13g2-typ.lib"
        samples = []
        for _ in range(7):
            start = time.perf_counter()
            run("inspect", real, "--json")
            samples.append((time.perf_counter() - start) * 1000)
        report["real_inspect_wall_ms_including_process_and_io"] = samples
    (artifacts / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
