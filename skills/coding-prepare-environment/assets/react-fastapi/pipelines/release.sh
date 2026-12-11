#!/usr/bin/env bash
set -euo pipefail

for key in TARGET_ENV REGISTRY_NAME RESOURCE_GROUP CLUSTER_NAME APP_NAMESPACE APP_DOMAIN INGRESS_CLASS RELEASE_ID; do
  value="${!key:-}"
  if [[ -z "$value" || "$value" == *'$('* ]]; then
    printf 'Missing pipeline setting: %s\n' "$key" >&2
    exit 1
  fi
done
case "$TARGET_ENV" in dev|prod) ;; *) echo 'Unknown environment' >&2; exit 1 ;; esac
[[ "$RELEASE_ID" =~ ^[0-9]+$ ]] || { echo 'Release ID must be numeric' >&2; exit 1; }
release="r${RELEASE_ID}"
work_dir="$(mktemp -d)"
trap 'rm -rf "$work_dir"' EXIT
export KUBECONFIG="$work_dir/kubeconfig"

az aks get-credentials --resource-group "$RESOURCE_GROUP" --name "$CLUSTER_NAME" --file "$KUBECONFIG"
kubectl -n "$APP_NAMESPACE" get secret app-secrets app-tls >/dev/null
registry="$(az acr show --name "$REGISTRY_NAME" --query loginServer --output tsv)"
[[ "$registry" =~ ^[a-zA-Z0-9.-]+$ ]] || { echo 'Invalid registry endpoint' >&2; exit 1; }
backend_image="$registry/app/backend:$release"
web_image="$registry/app/web:$release"
python3 deployments/local/render_k8s.py --environment "$TARGET_ENV" \
  --backend-image "$backend_image" --web-image "$web_image" --domain "$APP_DOMAIN" \
  --namespace "$APP_NAMESPACE" --release "$release" --ingress-class "$INGRESS_CLASS" \
  --output "$work_dir/manifests"
az acr login --name "$REGISTRY_NAME"
docker build -t "$backend_image" backend
docker build -t "$web_image" frontend/app
docker push "$backend_image"
docker push "$web_image"

kubectl -n "$APP_NAMESPACE" apply -f "$work_dir/manifests/db-service.json" -f "$work_dir/manifests/db.json"
kubectl -n "$APP_NAMESPACE" rollout status statefulset/db --timeout=180s
kubectl -n "$APP_NAMESPACE" apply -f "$work_dir/manifests/migrate.json"
kubectl -n "$APP_NAMESPACE" wait --for=condition=complete "job/migrate-$release" --timeout=300s
kubectl -n "$APP_NAMESPACE" apply -f "$work_dir/manifests/backend-service.json" -f "$work_dir/manifests/backend.json"
kubectl -n "$APP_NAMESPACE" rollout status deployment/backend --timeout=180s
kubectl -n "$APP_NAMESPACE" apply -f "$work_dir/manifests/web-config.json" -f "$work_dir/manifests/web-service.json" -f "$work_dir/manifests/web.json"
kubectl -n "$APP_NAMESPACE" rollout status deployment/web --timeout=180s
kubectl -n "$APP_NAMESPACE" apply -f "$work_dir/manifests/ingress.json"
