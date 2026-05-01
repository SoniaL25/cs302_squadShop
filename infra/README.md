# Infra
This repo orchestrates all services in the **g4-team7** project using Docker Compose.  
It does not contain service code itself — it pulls from sibling repos in the `g4-team7/` group.

## Project Structure

```
g4-team7/
├── services/
│ ├── user/
│ ├── catalog/
│ └── notifications/
├── user-interfaces/
│ └── frontend/
└── infra/ <-- this repo
```

### 1. Clone all repos

From your working folder (e.g. `~/Documents/GitHub/`):

```bash
# Infra repo (this one)
git clone <infra-repo-url> g4-team7/infra

# Backend services
git clone <user-repo-url> g4-team7/services/user
git clone <catalog-repo-url> g4-team7/services/catalog
git clone <notifications-repo-url> g4-team7/services/notifications

# Frontend
git clone <frontend-repo-url> g4-team7/user-interfaces/frontend
```
Replace <...> with the actual GitLab URLs.
You should end up with the folder layout shown above.

### 2. Environment Variables
Each service may require its own ```.env```.
In addition, place an ```.env``` in the infra repo for shared values.

⚠️ Do not commit ```.env``` files

### 3. Build and start services
From the ```infra/``` folder:

```
docker compose up --build
```
This will spin up:
- User Postgres DB → localhost:15432
- Catalog Postgres DB → localhost:25432
- RabbitMQ Broker → localhost:5672 (management UI at http://localhost:15672)
- User Service → http://localhost:8002
- Catalog Service → http://localhost:8081
- Notifications Service → connected to RabbitMQ
- Frontend GraphQL Server → http://localhost:4000
- Frontend Client → http://localhost:3000

### 4. Stopping services
```
docker compose down
```

Use ```-v``` to also remove volumes (DB data will be lost):
```
docker compose down -v
```