# Assignment 7: Practical (Docker)

## Objective
Containerize a simple Python Flask web application using Docker, demonstrating image building, port mapping, bind-mount live code reloading, container logs, and interactive container inspection/debugging.

## Tools Used
- Docker Desktop `4.101.0` (Docker Engine `29.10.1`)
- Python `3.13-slim` base image (`Python 3.13.18` inside container)
- Flask `3.1.0`

## What Was Implemented
1. **Flask Application & Dockerfile (`Q1`):**
   - `app.py`: Simple Flask web application serving `/` (HTML status card) and `/health` (`{"status": "ok"}`) on `0.0.0.0:5000`, with optional `FLASK_DEBUG=1` toggle for live reload.
   - `requirements.txt`: Pins `Flask==3.1.0`.
   - `Dockerfile`: Uses `python:3.13-slim`, sets `WORKDIR /app`, installs `requirements.txt`, copies `app.py`, exposes port `5000`, and runs `python app.py`.
2. **Image Build & Port Mapping (`Q2`):**
   - Built `flask-docker-demo:1.0` with `docker build`.
   - *macOS Port 5000 Note:* Attempting `docker run -d -p 5000:5000` failed with `bind: address already in use` because macOS AirPlay Receiver (`ControlCenter`) listens on `0.0.0.0:5000` (`AirTunes/980.77.5`). Host port `5001` was mapped to container port `5000` (`-p 5001:5000`) while keeping container port `5000` unchanged, and verified via `docker ps`, `curl -i http://localhost:5001/health`, and Brave Browser (`http://localhost:5001`).
3. **Bind Volume Mounting & Live Reload (`Q3`):**
   - Launched `flask-dev` with `-e FLASK_DEBUG=1 -v "$(pwd)":/app`.
   - Edited the heading and status message in `app.py` and verified Werkzeug automatically detected the file change (`Detected change in '/app/app.py', reloading`) and served the updated content in both `curl` and Brave Browser without rebuilding the image.
4. **Logs & Container Debugging (`Q4`):**
   - Inspected container logs with `docker logs flask-dev` (saved in `docker_logs.txt`).
   - Entered the running container interactively via `docker exec -it flask-dev sh` (`pwd`, `ls -la`, `python --version`, `env | grep FLASK`).
   - Verified container state and metadata with `docker ps` and `docker inspect flask-dev` (saved in `container_verification.txt`).

## Commands Executed
All executed commands are recorded in `commands_executed.txt`.

## Verification
```zsh
docker build -t flask-docker-demo:1.0 .
docker run -d -p 5001:5000 --name flask-app flask-docker-demo:1.0
docker ps
curl -i http://localhost:5001/health
```
*(If host port `5000` is freed by disabling macOS AirPlay Receiver in System Settings, `-p 5000:5000` can be used directly.)*
