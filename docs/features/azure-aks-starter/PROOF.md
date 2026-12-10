# Azure AKS template proof

Run `docs/features/azure-aks-starter/proof/run.sh` from the harness checkout. The runner needs Git, Terraform, and access to the AzureRM provider package.

The runner copies the template into a temporary directory, compares it with the source, and checks that a second copy preserves an existing file. It checks Git visibility and separate state keys, then initializes and validates both Terraform roots. Terraform tests with mocked providers check the cluster and registry settings, admin group selection and creation, and the optional kubelet, control-plane, DNS, and Key Vault grants. Both Key Vault authorization modes have a fixture. The integration mock supplies a kubelet block because Terraform's mock provider leaves that block empty when Azure would populate it. The runner also validates the configured root without that mock override.

The runner checks that the copy includes the AzureRM backend and the state bootstrap folder. It runs a standalone copy of the bootstrap against a mocked Azure CLI that denies Blob data-plane calls. It checks the generated account name, retry after a failed container creation, reuse from a fresh copy, and refusal to choose between multiple matching accounts. It checks that reruns create only missing resources.

The run covers the documented copy operation and AzureRM schema. Azure sign-in, permissions, service quotas, VM availability, and live cluster access require a subscription.
