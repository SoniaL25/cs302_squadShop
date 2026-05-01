# GroupBuy Service (Orchestrator)

FastAPI microservice that orchestrates group buys:
- Creates/joins/leaves groups
- Holds deposits and collects balances via **Payment gRPC**
- Checks/reserves/releases stock via **Catalog gRPC**
- Publishes async notifications via **AMQP**
- Finalises a group with a **timer** (1-week by default)

## Quickstart (dev)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# generate gRPC stubs
make protos

# run
uvicorn app.main:app --reload

# run DB via docker compose
# start docker 
# run 
docker-compose up -d 

#to check postgres 
# go to localhost:5050

```

