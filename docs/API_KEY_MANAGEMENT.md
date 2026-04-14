# Production API Key Management

## Required secrets
- `OPENAI_API_KEY`
- Optional provider-specific overrides: `OPENAI_BASE_URL`, `OPENAI_MODEL`

## Rules
1. Never hardcode API keys in source code.
2. Never commit `.env` files containing secrets.
3. Inject secrets at runtime via secret managers.

## Local development
- Use `.env` (gitignored) from `.env.example`.
- Keep `LLM_PROVIDER=ollama` for local-only operation when possible.

## Azure
- Store secrets in Key Vault.
- Reference Key Vault secrets in Container App/App Service settings.
- Use managed identities to avoid credential sprawl.

## AWS
- Store secrets in Secrets Manager or Parameter Store.
- Inject into ECS task definitions / EKS secrets.
- Rotate keys periodically.

## Rotation policy
- Rotate production keys every 60-90 days.
- Immediately rotate on suspected exposure.
- Keep audit logs of key creation and rotation events.
