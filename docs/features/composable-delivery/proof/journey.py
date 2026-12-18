"""Exercise a copied application and the release entry point, without cloud access."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

assets = Path("skills/coding-infrastructure-delivery/assets").resolve()
image = "registry.example.invalid/team/api@sha256:" + "a" * 64
with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    shutil.copytree(assets / "kubernetes/application", root / "k8s")
    shutil.copytree(assets / "pipelines", root / "ci")
    entry = root / "ci/release.py"

    def pipeline(name):
        return yaml.safe_load((root / "ci" / name).read_text())

    gitlab = pipeline("gitlab.yml")["release_dev"]
    azure = pipeline("azure-pipelines.yml")
    github = pipeline("github-actions.yml")
    assert gitlab["rules"][0]["when"] == "manual"
    assert azure["trigger"] == "none" and azure["pr"] == "none"
    assert list(github["on"]) == ["workflow_dispatch"]
    steps = azure["stages"][0]["jobs"][0]["strategy"]["runOnce"]["deploy"]["steps"]
    commands = [
        gitlab["script"][0],
        steps[-1]["bash"],
        github["jobs"]["release"]["steps"][-1]["run"],
    ]
    target = root / "platform.json"
    target.write_text(
        json.dumps(
            {
                "context": "test",
                "server": "https://test.invalid",
                "registry": "registry.example.invalid",
                "namespace": "demo",
                "repository": "team/api",
                "branch": "next",
            }
        )
    )
    real = shutil.which("kubectl")
    assert real
    for name, script in {
        "kubectl": """if [ "$1" = kustomize ]; then exec "$REAL" "$@"; fi
echo "$*" >> calls
case " $* " in
 *" config current-context "*) echo "${CONTEXT:-test}";;
 *" config view "*) echo "${SERVER:-https://test.invalid}";;
 *" get deployment/"*) if [ -n "${DRIFT:-}" ]; then echo stale; else awk '/image:/ {print $NF; exit}' rollout; fi;;
 *" create "*) cat > migration; echo job.batch/schema-123;;
 *" wait "*) exit "${FAIL_JOB:-0}";;
 *" apply "*) cat > rollout;;
esac""",
        "curl": 'echo "health $*" >> calls; echo "${HTTP_CODE:-200}"',
    }.items():
        tool = root / name
        tool.write_text("#!/bin/sh\nset -eu\n" + script + "\n")
        tool.chmod(0o755)
    paths = {"REAL": real, "PATH": work + os.pathsep + os.environ["PATH"]}
    calls = root / "calls"

    def run(folder="extended", branch="next", ref=image, apply=False, ok=True, **extra):
        calls.write_text("")
        args = [
            sys.executable,
            entry,
            "--target",
            target,
            "--branch",
            branch,
            "--image",
            ref,
            "--directory",
            root / "k8s" / folder,
        ]
        if apply:
            args += ["--apply", "--smoke", "https://api.example.invalid/health"]
        result = subprocess.run(
            args,
            cwd=root,
            env={**paths, **extra},
            text=True,
            check=False,
            capture_output=True,
            timeout=30,
        )
        assert (result.returncode == 0) == ok, (args, result.stderr, result.stdout)
        return calls.read_text()

    assert run("base") == ""
    assert run("public") == ""
    assert run() == ""
    for kwargs in [
        {"branch": "other"},
        {"ref": image.replace("team/", "other/")},
        {"ref": "registry.example.invalid/team/api:latest"},
        {"CONTEXT": "wrong"},
        {"SERVER": "https://unexpected.invalid"},
    ]:
        trace = run(apply=True, ok=False, **kwargs)
        assert "create" not in trace and "apply" not in trace
    trace = run(apply=True, FAIL_JOB="1", ok=False)
    assert "create" in trace and "wait" in trace and "apply" not in trace
    assert "health" not in run(apply=True, DRIFT="yes", ok=False)
    assert "health" in run(apply=True, HTTP_CODE="302", ok=False)
    trace = run(apply=True)
    assert (
        trace.index("wait") < trace.index("apply") < trace.index("rollout") < trace.index("health")
    )
    assert trace.count("rollout status") == 2
    docs = list(yaml.safe_load_all((root / "rollout").read_text()))
    assert {d["kind"] for d in docs} >= {"Service", "Deployment", "PersistentVolumeClaim"}
    assert all(d["metadata"]["namespace"] == "demo" and d["kind"] != "Job" for d in docs)
    job = yaml.safe_load((root / "migration").read_text())
    assert job["kind"] == "Job"
    for d in [job] + [d for d in docs if d["kind"] == "Deployment"]:
        assert d["spec"]["template"]["spec"]["containers"][0]["image"] == image
    # Exercise the actual CI command and immutable build metadata for distinct consumers.
    (root / "pipelines").symlink_to(root / "ci")
    environment = root / "deployments/dev"
    environment.mkdir(parents=True)
    (environment / "k8s").symlink_to(root / "k8s")
    app = environment / "target.json"
    builder = root / "docker"
    builder.write_text("""#!/bin/sh
set -eu
test "$1 $2" = "buildx build"
echo "build $*" >> calls
while [ "$1" != "--metadata-file" ]; do shift; done
printf '{"containerimage.digest":"sha256:%064d"}' 7 > "$2"
""")
    builder.chmod(0o755)
    original = target.read_text()
    for service_name, script in zip(("one", "one", "two"), commands, strict=True):
        intended = dict(
            json.loads(original),
            namespace="dev-" + service_name,
            repository=service_name + "/api",
        )
        app.write_text(json.dumps(intended))
        calls.write_text("")
        args = ["bash", "-eu", "-c", script]
        env = dict(
            **paths,
            CI_COMMIT_BRANCH="next",
            CI_COMMIT_SHA="b" * 40,
            BUILD_SOURCEBRANCH="refs/heads/next",
            BUILD_SOURCEVERSION="b" * 40,
            GITHUB_REF_NAME="next",
            GITHUB_SHA="b" * 40,
            SMOKE_URL=f"http://api.dev-{service_name}.svc/health",
            PLATFORM_OUTPUT=str(target),
        )
        rejected = subprocess.run(
            args, cwd=root, env=env, check=False, capture_output=True, timeout=30
        )
        assert rejected.returncode and "build" not in calls.read_text()
        target.write_text(json.dumps(intended))
        subprocess.run(args, cwd=root, env=env, check=True, timeout=30)
        trace = calls.read_text()
        assert trace.index("build") < trace.index("apply") < trace.index("health")
        rollout = list(yaml.safe_load_all((root / "rollout").read_text()))
        assert all(obj["metadata"]["namespace"] == intended["namespace"] for obj in rollout)
        dep = next(obj for obj in rollout if obj["kind"] == "Deployment")
        assert dep["spec"]["template"]["spec"]["containers"][0]["image"] == (
            f"registry.example.invalid/{service_name}/api@sha256:{7:064d}"
        )
        target.write_text(json.dumps(dict(intended, context="other")))
    target.write_text(original)
    service = root / "k8s/base/service.yaml"
    data = yaml.safe_load(service.read_text())
    data["spec"]["selector"] = {"app": "missing"}
    service.write_text(yaml.safe_dump(data))
    assert "apply" not in run(apply=True, ok=False)
    print(
        "PASS: copied API, worker, storage, migration, target mismatches, failure ordering and smoke"
    )

with tempfile.TemporaryDirectory() as work:
    app = Path(work)
    for item in [".ruff_cache", "deployments/migration", "deployments/local"]:
        (app / item).mkdir(parents=True)
    for stage in ("dev", "prod"):
        for part, file in (("tf", "main.tf"), ("k8s", "deployment.yaml")):
            folder = app / "deployments" / stage / part
            folder.mkdir(parents=True)
            (folder / file).touch()
    check = [sys.executable, "skills/coding-prepare-environment/scripts/check_structure.py", app]
    assert subprocess.run(check, check=False, capture_output=True).returncode == 1
    subprocess.run(check + ["--tooling", "migration"], check=True)
    assert (
        subprocess.run(check + ["--tooling", "dev"], check=False, capture_output=True).returncode
        != 0
    )
    (app / "deployments/dev/compose.yaml").touch()
    assert (
        subprocess.run(
            check + ["--tooling", "migration"], check=False, capture_output=True
        ).returncode
        == 1
    )
    print("PASS: optional shared tooling does not exempt deployment environments")

for file in (assets / "kubernetes/components").rglob("*.yaml"):
    for obj in yaml.safe_load_all(file.read_text()):
        assert obj["kind"] and obj["metadata"]["name"]
print("PASS: optional Kubernetes components parse")
