# SquadShop (CS302 Group-Buy Platform) 🛍️💰

SquadShop is a microservices-based group-buy platform built to make niche product purchasing safer, fairer, and more transparent.

## Problem Statement

Today, buyers who want niche products not available on mainstream e-commerce sites face two major barriers:

1. High minimum order quantities set by suppliers.
2. Lack of trust and transparency in informal group-buy arrangements (unclear handling of deposits, delayed or lost payments).

## Solution

SquadShop addresses these problems by providing a secure, transparent, and automated group-buying platform that:

- Manages deposits and reallocations fairly when participants withdraw.
- Uses escrow payments to release funds only after delivery is confirmed, building trust.
- Tracks orders and payments while keeping participants updated in near real time.

## Core Group-Buy Logic
### 1. Stock reservation during create/join
- When a user creates or joins a group, the system temporarily reserves stock.
- The system prevents users from paying a deposit for items that are no longer available.
- Reservation is released if the group fails or expires before finalization.

### 2. Temporary Group ID before payment verification
- On create/join, a temporary Group ID is assigned.
- User and order data are persisted while waiting for payment verification.
- Once payment is confirmed, the temporary ID is replaced with the actual Group ID.

### 3. Group expiry and auto-cancellation
- Each group is created with a 7-day timer (or custom expiry).
- Expired groups are automatically cancelled so outdated/inactive listings do not remain visible.
- This keeps the marketplace fresh and reduces UI clutter.

### 4. Delivery confirmation window (7-day confirmation timer)
- Confirmation starts once all buyer statuses become Delivered.
- If more than 50% confirm delivery success, the delivery is finalized as successful.
- If more than 50% report delivery failure, delivery is finalized as failed.
- If neither side exceeds 50% by the end of the timer, delivery is auto-confirmed as successful.

## System Overview

SquadShop uses a microservices architecture with independent services for:

- User
- Catalog
- Group Buy
- Payment
- Delivery
- Notifications
- Frontend GraphQL gateway and React client

### External integrations
- Auth0 / OAuth-based login flow in the auth path
- Escrow API integration for secure payment release/refund behavior

## Tech Stack

### Frontend
- React
- React Router
- Apollo Client (GraphQL)
- Axios

### Backend services
- FastAPI (Python) for User, Group Buy, Delivery paths
- Spring Boot (Java) for Catalog and Payment
- Go for Notifications
- GraphQL server (Node.js) as frontend aggregation layer
- gRPC for internal service-to-service calls
- RabbitMQ for async events

### Data and infrastructure
- PostgreSQL (service-specific databases)
- Docker and Docker Compose for local orchestration
- AWS-oriented deployment artifacts (ALB/S3/ECR/Fargate patterns in project docs)

## Repository Structure

```text
cs302_squadshop/
  infra/                   # docker-compose orchestration and DB init scripts
  services/
    user/
    catalog/
    group-buy/
    payment/
    delivery/
    notifications/
  user-interfaces/
    frontend/
        client/            # React app
        server/            # GraphQL server
```

## Local Setup

### Prerequisites
- Docker Desktop (or Docker Engine + Compose)
- Node.js 18+ (for local frontend/server runs outside Docker)
- Java 17+ and Maven (if running payment service standalone)
- Python 3.10+ (if running user/group-buy/delivery standalone)
- Go 1.20+ (if running notifications standalone)

### Run the full stack with Docker Compose

From the project root:

```bash
cd infra
docker compose up --build
```

Key local endpoints (from compose):
- Frontend client: http://localhost:3000
- GraphQL server: http://localhost:4000
- User service: http://localhost:8002
- Catalog service: http://localhost:8081
- Payment service: http://localhost:8083
- Delivery service: http://localhost:8085
- Group-buy service: http://localhost:8000
- RabbitMQ management: http://localhost:15672

Stop services:

```bash
docker compose down
```

Remove volumes too (clears local DB data):

```bash
docker compose down -v
```

## Running Frontend Without Docker (optional)

Client:

```bash
cd user-interfaces/frontend/client
npm install
npm start
```

GraphQL server:

```bash
cd user-interfaces/frontend/server
npm install
npm run dev
```

## Notes
- Environment variables are required for several services (OAuth/Auth, DB URLs, RabbitMQ, Escrow integration, email SMTP, secrets).
- Keep all `.env` files out of source control.
- Service-level READMEs inside `services/` provide deeper setup/testing details.

## Screenshots

<table>
  <tr>
    <td align="center">
      <img src="ui-ss/login.png" alt="Login screen" width="360" />
      <br />Login
    </td>
    <td align="center">
      <img src="ui-ss/catalog.png" alt="Catalog screen" width="360" />
      <br />Catalog
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="ui-ss/item.png" alt="Item details screen" width="360" />
      <br />Item details
    </td>
    <td align="center">
      <img src="ui-ss/delivery-form.png" alt="Delivery form screen" width="360" />
      <br />Delivery form
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="ui-ss/profile.png" alt="Profile screen" width="360" />
      <br />Profile
    </td>
  </tr>
</table>