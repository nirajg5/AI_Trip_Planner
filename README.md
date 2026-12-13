```uv --version
```


```import shutil
print(shutil.which("uv"))```

```pip install uv```

```uv init AI_Travel_Planner```

```uv pip list```

```uv python list```

```uv python install ypy-3.10.16-windows-x86_64-none```

```uv python list```

```uv venv env --python cpython-3.10.18-windows-x86_64-none```

```uv add pandas```

#if you have conda then first deactivate that
```conda deactivate```

```uv venv env --python cpython-3.10.18-windows-x86_64-none```

## use this command from your virtual env
```C:\Users\sunny\AI_Trip_Planner\env\Scripts\activate.bat```

## Run the travel planner

1. Add the required API keys to the project `.env` file (see `.env.example`).
2. From the project root, start the FastAPI app:

   ```powershell
   uvicorn main:app --reload
   ```

3. Open [http://localhost:8000](http://localhost:8000). The app serves the frontend
   from `frontend/`; its chat form sends trip requests to `POST /query`.

The API can also be opened at [http://localhost:8000/docs](http://localhost:8000/docs).

## Deploy with Docker Compose

The Compose deployment pulls the published images from Docker Hub and runs the
frontend and backend on the same private network. The frontend proxies `/query`
to the backend, so publish only the frontend's port.

Set `GROQ_API_KEY` in the deployment platform's environment variables. For a
local Compose deployment, put it in the root `.env` file (see `.env.example`),
then run:

```sh
docker compose pull
docker compose up -d
```

Set the optional tool keys (`GPLACES_API_KEY`, `TAVILY_API_KEY`,
`OPENWEATHERMAP_API_KEY`, and `EXCHANGE_RATE_API_KEY`) in the same environment
to enable their corresponding trip-planning tools. Check startup and request
errors with `docker compose logs -f backend frontend`.
