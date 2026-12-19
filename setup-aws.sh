#!/usr/bin/env bash
# Niva AWS setup: Docker, Docker Compose, Git, essentials
# Works on Ubuntu (apt) and Amazon Linux (dnf). Safe to re-run:
# an existing clone is updated with git pull instead of cloned again.
set -euo pipefail

echo "== Updating packages =="
if command -v apt-get >/dev/null; then
  sudo apt-get update
  sudo apt-get install -y ca-certificates curl gnupg git unzip openssl
  echo "== Installing Docker =="
  sudo install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
    | sudo gpg --batch --yes --dearmor -o /etc/apt/keyrings/docker.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
    | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
  sudo apt-get update
  sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
elif command -v dnf >/dev/null; then
  sudo dnf update -y
  sudo dnf install -y git unzip openssl
  sudo dnf install -y docker
  case "$(uname -m)" in
    x86_64)  compose_arch="x86_64" ;;
    aarch64) compose_arch="aarch64" ;;
    *) echo "Unsupported CPU architecture: $(uname -m)"; exit 1 ;;
  esac
  sudo mkdir -p /usr/local/lib/docker/cli-plugins
  sudo curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-${compose_arch}" \
    -o /usr/local/lib/docker/cli-plugins/docker-compose
  sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
else
  echo "Unsupported OS. Install Docker manually: https://docs.docker.com/engine/install/"
  exit 1
fi

echo "== Starting Docker =="
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker "$USER" || true

echo "== Versions =="
docker --version
docker compose version
git --version

# llama3.1 is a ~5 GB download and needs real RAM; warn, do not block.
ram_mb="$(free -m | awk '/^Mem:/ {print $2}')"
if [ -n "${ram_mb:-}" ] && [ "$ram_mb" -lt 4096 ]; then
  echo "WARNING: only ${ram_mb} MB RAM. llama3.1 will be very slow or run out"
  echo "of memory here; a larger instance (8 GB RAM) is recommended for Ollama."
fi

echo "== Get Niva =="
if [ -d niva/.git ]; then
  git -C niva pull --ff-only
elif [ -e niva ]; then
  echo "A 'niva' folder exists but is not a git clone. Move it aside and re-run."
  exit 1
else
  git clone https://github.com/dockerprose/niva.git
fi
cd niva
[ -f .env ] || cp .env.example .env
chmod 600 .env
# Generate real secrets if missing/short: they sign JWTs and encrypt API keys.
for var in NIVA_KEY_ENCRYPTION_SECRET NIVA_JWT_SECRET; do
  if ! grep -Eq "^${var}=.{20,}" .env; then
    secret="$(openssl rand -hex 32)"
    if grep -q "^${var}=" .env; then sed -i "s|^${var}=.*|${var}=${secret}|" .env;
    else echo "${var}=${secret}" >> .env; fi
    unset secret; echo "Generated a fresh ${var} in .env (not printed)."
  fi
done

echo "Done. Next steps:"
echo "  1. Log out and back in (docker group), or prefix docker with sudo."
echo "  2. Optional: add Google/Facebook OAuth client ids in niva/.env (see README)."
echo "  3. cd niva && docker compose up --build -d"
echo "  4. Optional Ollama: docker compose --profile ollama up -d ollama && docker compose exec ollama ollama pull llama3.1"
echo "  5. curl http://localhost:3000/ && curl http://localhost:8000/health"
echo "     curl http://localhost:8000/settings/providers/ollama"
echo "Security group: open 3000 (frontend) and 8000 (backend) for public access."
echo "Website: http://<your-aws-ip>:3000   API: http://<your-aws-ip>:8000"
echo "Never open 11434 (Ollama) to the internet; compose binds it to localhost."
