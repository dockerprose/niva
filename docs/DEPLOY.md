# Deploy (Docker only — owner runs on AWS)
./setup-aws.sh   # Docker, Compose, Git, secrets, clone/pull
cd niva && docker compose up --build -d
Frontend http://<ip>:3000 · Backend http://<ip>:8000/health
Security group: open 3000 + 8000. Never open 11434.
Ollama (optional, local): docker compose --profile ollama up -d ollama
  docker compose exec ollama ollama pull llama3.1
Data (SQLite DB + PDFs + generated secrets) persists in the niva_data volume.
CI/CD and orchestration: later phase, not now.
