# AI Trip Planner

AI Trip Planner is a web app that creates travel itineraries using a Groq-powered
LangGraph agent. The FastAPI backend serves the browser interface and accepts trip
requests at `POST /query`. Docker Compose runs the backend and an Nginx frontend;
Nginx serves the static files and forwards `/query` to FastAPI.

## Requirements

- Python 3.11 or newer for local development
- Docker Engine and the Docker Compose plugin for container deployment
- A Groq API key

Optional API keys enable related trip-planning tools:

| Variable | Use |
| --- | --- |
| `GPLACES_API_KEY` | Google Places search |
| `TAVILY_API_KEY` | Web search |
| `OPENWEATHERMAP_API_KEY` | Weather information |
| `EXCHANGE_RATE_API_KEY` | Currency conversion |
| `ALPHAVANTAGE_API_KEY` | Alpha Vantage data |

## Run locally

1. Create a `.env` file from the example and set `GROQ_API_KEY`:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Create and activate a virtual environment, then install dependencies:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   On Linux or macOS, use `python3.11 -m venv .venv` and
   `source .venv/bin/activate` instead of the Windows activation command.

3. Start the app from the repository root:

   ```powershell
   python -m uvicorn main:app --reload
   ```

   Open [http://localhost:8000](http://localhost:8000). FastAPI's API
   documentation is at [http://localhost:8000/docs](http://localhost:8000/docs).

The trip endpoint expects JSON with a `question` field, for example:

```json
{"question":"Plan a 2-day trip to Goa"}
```

## Run with Docker Compose

The Compose file pulls the published images from Docker Hub. Make sure the root
`.env` file contains `GROQ_API_KEY`, then run:

```bash
docker compose pull
docker compose up -d
docker compose ps
```

The frontend is published on port 80. Open [http://localhost](http://localhost)
on the Docker host. The backend is reachable only on the Compose network. To
check logs or stop the stack:

```bash
docker compose logs --tail=100 backend frontend
docker compose down
```

## Deploy on EC2

The EC2 instance needs Docker Engine and Docker Compose installed. Keep a `.env`
file containing `GROQ_API_KEY` beside `docker-compose.yml` on the instance. The
EC2 security group must allow inbound TCP port 80 for public HTTP access. Start
or update the app from the directory containing the Compose file:

```bash
docker compose pull
docker compose up -d
docker compose ps
```

Open `http://<EC2-public-IP>/` or the domain name configured for the instance.
An Elastic IP or another static address is recommended for DNS records because
an instance's automatically assigned public IP can change. The Compose setup
serves HTTP; HTTPS requires a TLS certificate and a TLS-enabled proxy or load
balancer.

## GitHub Actions CI/CD

The workflow in `.github/workflows/ci.yml` runs on pushes and pull requests to
`main` and `master`:

- Pull requests run lint, Python syntax checks, and the test suite.
- Pushes run those checks first. If they pass, Actions builds and pushes the
  backend and frontend images to Docker Hub, then connects to EC2 and runs
  `docker compose pull` and `docker compose up -d --remove-orphans`.

Before deployment, add these repository secrets in **GitHub → Settings → Secrets
and variables → Actions**:

| Secret | Value |
| --- | --- |
| `DOCKERHUB_USERNAME` | Docker Hub account that can push to the `nirajg5` image repositories |
| `DOCKERHUB_TOKEN` | Docker Hub access token with permission to push images |
| `EC2_HOST` | EC2 Elastic IP or DNS name reachable by SSH |
| `EC2_USER` | SSH user for the instance; use `ubuntu` for the current Ubuntu host |
| `EC2_DEPLOY_PATH` | Absolute EC2 directory containing `docker-compose.yml` and `.env` |
| `EC2_SSH_KEY` | Contents of the private SSH key used by GitHub Actions to access EC2 |
| `EC2_KNOWN_HOSTS` | Verified SSH host-key entry for `EC2_HOST` |

`EC2_KNOWN_HOSTS` can be collected with `ssh-keyscan -H <EC2_HOST>`; verify the
host-key fingerprint before saving it. Keep the private SSH key and API keys in
GitHub Actions secrets or the EC2 `.env` file. Do not commit them to the
repository. The EC2 host must be able to pull the published Docker Hub images.

The workflow publishes both `latest` and commit-SHA tags. Compose currently
deploys the `latest` tags. Push a commit to `main` or `master` to run deployment;
pull requests do not deploy.

## Troubleshooting

- Check container state with `docker compose ps`.
- Inspect startup and request errors with `docker compose logs --tail=100 backend frontend`.
- If the page loads but a trip request fails, confirm the browser sends
  `POST /query` with JSON shaped like `{"question":"..."}`.
- If the site is unreachable externally, confirm the instance security group
  allows inbound TCP port 80 and use the instance's public IP or configured
  domain name.
