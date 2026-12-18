"""Check an application assembly locally. Only --apply contacts the cluster."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import yaml


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def command(*args, data=None):
    return subprocess.run(
        args, input=data, text=True, stdout=subprocess.PIPE, timeout=660, check=True
    ).stdout.strip()


def render(directory, namespace, image):
    objects = {}
    versions = {
        "Service": "v1",
        "Deployment": "apps/v1",
        "Job": "batch/v1",
        "PersistentVolumeClaim": "v1",
        "Ingress": "networking.k8s.io/v1",
    }
    for obj in yaml.safe_load_all(command("kubectl", "kustomize", str(directory.resolve()))):
        kind = obj["kind"]
        meta = obj["metadata"]
        name = meta["name"]
        require(kind in versions and versions[kind] == obj["apiVersion"], "Unsupported resource")
        require(meta.setdefault("namespace", namespace) == namespace, "Namespace mismatch")
        require((kind, name) not in objects, "Duplicate resource")
        objects[kind, name] = obj

    deployments = []
    for (kind, name), obj in objects.items():
        spec = obj["spec"]
        if kind in {"Deployment", "Job"}:
            pod = spec["template"]["spec"]
            require(
                len(pod["containers"]) == 1 and not pod.get("initContainers"),
                "Adapt the single-image contract before using other containers",
            )
            container = pod["containers"][0]
            require(container["image"] in ("app:unreleased", image), "Image mismatch")
            container["image"] = image
            for volume in pod.get("volumes", []):
                if "persistentVolumeClaim" in volume:
                    claim = volume["persistentVolumeClaim"]["claimName"]
                    require(
                        kind != "Job" and ("PersistentVolumeClaim", claim) in objects,
                        "Unknown or premature claim reference",
                    )
            if kind == "Deployment":
                labels = spec["template"]["metadata"]["labels"]
                match = spec["selector"]["matchLabels"]
                require(match and match.items() <= labels.items(), "Deployment selector mismatch")
                deployments.append((labels, container.get("ports", [])))
    require(
        deployments and any(kind == "Service" for kind, _ in objects),
        "Expected an application Deployment and Service",
    )
    for (kind, name), obj in objects.items():
        spec = obj["spec"]
        if kind == "Service":
            selector = spec["selector"]
            matches = [ports for labels, ports in deployments if selector.items() <= labels.items()]
            require(selector and len(matches) == 1, "Service must select one deployment")
            for port in spec["ports"]:
                target = port.get("targetPort", port["port"])
                require(
                    any(target in (p.get("name"), p["containerPort"]) for p in matches[0]),
                    "Unmatched service port",
                )
        if kind == "Ingress":
            for rule in spec["rules"]:
                for path in rule["http"]["paths"]:
                    ref = path["backend"]["service"]
                    ports = objects["Service", ref["name"]]["spec"]["ports"]
                    require(
                        any(
                            ref["port"] in ({"number": p["port"]}, {"name": p.get("name")})
                            for p in ports
                        ),
                        "Unmatched ingress port",
                    )
    return objects


def check_context(objects, target, url):
    context = target["context"]
    namespace = target["namespace"]
    parsed = urlsplit(url)
    internal = {f"{name}.{namespace}.svc" for kind, name in objects if kind == "Service"}
    require(
        parsed.hostname
        and parsed.username is None
        and (parsed.scheme == "https" or (parsed.scheme == "http" and parsed.netloc in internal)),
        "Use HTTPS or the selected namespace's internal Service URL",
    )
    require(command("kubectl", "config", "current-context") == context, "Wrong Kubernetes context")
    server = command(
        "kubectl",
        "--context",
        context,
        "config",
        "view",
        "--minify",
        "-o",
        "jsonpath={.clusters[0].cluster.server}",
    )
    require(server == target["server"], "Wrong Kubernetes API endpoint")


def deploy(objects, context, namespace, url, image):
    client = ["kubectl", "--context", context, "--namespace", namespace]
    for (kind, name), obj in objects.items():
        if kind == "Job":
            # Use server-generated names so a prior successful Job cannot satisfy this release.
            meta = obj["metadata"]
            meta["generateName"] = meta.pop("name") + "-"
            job = command(*client, "create", "-f", "-", "-o", "name", data=yaml.safe_dump(obj))
            require(job.startswith(("job/", "job.batch/")), "No migration Job returned")
            command(*client, "wait", "--for=condition=complete", "--timeout=9m", job)
    resources = [obj for (kind, _), obj in objects.items() if kind != "Job"]
    command(*client, "apply", "-f", "-", data=yaml.safe_dump_all(resources))
    for kind, name in objects:
        if kind == "Deployment":
            command(*client, "rollout", "status", "deployment/" + name, "--timeout=5m")
            actual = command(
                *client,
                "get",
                "deployment/" + name,
                "-o",
                "jsonpath={.spec.template.spec.containers[0].image}",
            )
            require(actual == image, "Unexpected Deployment digest")
    status = command(
        "curl",
        "--silent",
        "--show-error",
        "--fail",
        "--max-time",
        "20",
        "--output",
        "/dev/null",
        "--write-out",
        "%{response_code}",
        "--",
        url,
    )
    require(re.fullmatch(r"2[0-9]{2}", status), "Expected a successful health response")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", type=Path, help="Independent delivery output from Terraform")
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--check-context", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--smoke", default="")
    args = parser.parse_args()
    target = json.loads(args.target.read_text())
    if args.platform:
        supplied = json.loads(args.platform.read_text())
        for key in ("context", "server", "registry", "namespace", "repository", "branch"):
            require(target[key] == supplied[key], f"Platform mismatch for {key}")
    context, namespace = target["context"], target["namespace"]
    server = urlsplit(target["server"])
    require(
        server.scheme == "https" and server.hostname and server.username is None,
        "Expected an HTTPS Kubernetes API",
    )
    require(
        context and args.branch and target["branch"] == args.branch,
        "Wrong release branch or missing context",
    )
    require(re.fullmatch(r"[a-z0-9](?:[-a-z0-9]{0,61}[a-z0-9])?", namespace), "Invalid namespace")
    repo = target["registry"] + "/" + target["repository"]
    require(
        re.fullmatch(r"[a-z0-9.-]+(:[0-9]+)?(/[a-z0-9][a-z0-9._-]*)+", repo),
        "Invalid registry or repository",
    )
    require(
        re.fullmatch(re.escape(repo) + "@sha256:[0-9a-f]{64}", args.image),
        "Expected an immutable digest from the selected repository",
    )
    objects = render(args.directory, namespace, args.image)
    print(f"Checked {args.branch} -> {context}/{namespace} using {args.image}")
    print(", ".join(f"{kind}/{name}" for kind, name in objects))
    if args.apply or args.check_context:
        check_context(objects, target, args.smoke)
    if args.apply:
        deploy(objects, context, namespace, args.smoke, args.image)
        print("Rollout, Deployment image and health check passed")
    else:
        print("Local only. CI, permissions, live targets and service health remain unverified.")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
        yaml.YAMLError,
    ) as exc:
        sys.exit(f"Release stopped: {exc}")
