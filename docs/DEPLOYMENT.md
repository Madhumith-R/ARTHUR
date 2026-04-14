# Deployment Guide (AWS/Azure)

## Local containerized run
1. Copy `.env.example` to `.env` and configure values.
2. From project root, run:

```bash
docker compose up --build
```

Frontend: `http://localhost:4200`
Backend: `http://localhost:8000`

## Azure deployment notes
1. Push backend and frontend images to Azure Container Registry (ACR).
2. Deploy backend to Azure Container Apps or App Service (Linux container).
3. Deploy frontend to Azure Static Web Apps or App Service.
4. Set app settings:
   - `LLM_PROVIDER=openai`
   - `OPENAI_API_KEY=<key from Key Vault reference>`
   - `OPENAI_MODEL=gpt-4o-mini`
5. Use Azure Key Vault + managed identity for secrets.

## AWS deployment notes
1. Push images to Amazon ECR.
2. Deploy backend/frontend via ECS Fargate or EKS.
3. Configure ALB routing:
   - `/api/*` -> backend
   - `/*` -> frontend
4. Store secrets in AWS Secrets Manager:
   - `OPENAI_API_KEY`
5. Set env variables for backend task definition.

## Production checks
- Disable `AUTO_CREATE_SCHEMA` and use Alembic migrations.
- Enable HTTPS termination at ingress/load balancer.
- Restrict CORS to production frontend domain(s).
- Set resource limits and autoscaling policies.
