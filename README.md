# Scalable E-Commerce Platform

A microservices-based e-commerce platform built with FastAPI, PostgreSQL, and Docker.

## Architecture

```
                    ┌─────────────┐
                    │ API Gateway │ :80
                    │   (NGINX)   │
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
   ┌─────┴─────┐   ┌──────┴──────┐   ┌──────┴──────┐
   │   User     │   │  Product    │   │    Cart     │
   │  Service   │   │  Service    │   │   Service   │
   │   :8000    │   │   :8001     │   │   :8002     │
   └─────┬──────┘   └──────┬──────┘   └──────┬──────┘
         │                 │                 │
         │          ┌──────┴──────┐   ┌──────┴──────┐
         │          │   Order     │   │  Payment    │
         │          │  Service    │   │  Service    │
         │          │   :8003     │   │   :8004     │
         │          └──────┬──────┘   └──────┬──────┘
         │                 │                 │
         │          ┌──────┴──────┐          │
         │          │Notification │          │
         │          │  Service    │          │
         │          │   :8005     │          │
         └────┬─────┴─────────────┴────┬─────┘
              │                        │
        ┌─────┴──────┐         ┌───────┴───────┐
        │ PostgreSQL │         │  Prometheus   │
        │   :5432    │         │  + Grafana    │
        └────────────┘         └───────────────┘
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| API Gateway | 80 | NGINX reverse proxy, routes to all services |
| User Service | 8000 | Registration, login (JWT), profile |
| Product Service | 8001 | Product CRUD, categories, search, pagination |
| Cart Service | 8002 | Shopping cart management |
| Order Service | 8003 | Order placement, tracking, history |
| Payment Service | 8004 | Stripe payment processing + webhooks |
| Notification Service | 8005 | Email notifications (SMTP) |

## Tech Stack

- **Framework:** FastAPI + Uvicorn
- **Database:** PostgreSQL 16 + SQLAlchemy 2.0
- **Auth:** JWT (PyJWT) + bcrypt
- **Payments:** Stripe
- **Gateway:** NGINX
- **Monitoring:** Prometheus + Grafana
- **Logging:** ELK Stack (Elasticsearch, Logstash, Kibana)
- **CI/CD:** GitHub Actions
- **Containers:** Docker + Docker Compose

## Quick Start

### Local Development (SQLite)

```bash
cd services/user-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Each service runs independently with SQLite by default.

### Docker Compose (Full Stack)

```bash
# Start all services
docker compose up -d --build

# Start core services only (no monitoring/logging)
docker compose up -d postgres user-service product-service cart-service order-service payment-service notification-service api-gateway
```

### Access Points

| Tool | URL |
|------|-----|
| API Gateway | http://localhost |
| Swagger (per service) | http://localhost:800X/docs |
| Grafana | http://localhost:3000 (admin/admin) |
| Kibana | http://localhost:5601 |
| Prometheus | http://localhost:9090 |

## Running Tests

```bash
# Test a single service
cd services/user-service
pip install pytest httpx
python -m pytest tests/ -v

# Test all services
for svc in user-service product-service cart-service order-service payment-service notification-service; do
  echo "=== $svc ==="
  cd services/$svc && python -m pytest tests/ -v && cd ../..
done
```

## API Endpoints

### User Service
- `POST /register` — Register new user
- `POST /login` — Login, returns JWT
- `GET /profile` — Get current user profile (auth required)

### Product Service
- `POST /categories` — Create category (auth)
- `GET /categories` — List categories
- `POST /products` — Create product (auth)
- `GET /products` — List/search/filter products
- `GET /products/{id}` — Get product
- `PUT /products/{id}` — Update product (auth)
- `DELETE /products/{id}` — Delete product (auth)

### Cart Service
- `GET /cart` — Get cart (auth)
- `POST /cart/items` — Add item (auth)
- `PUT /cart/items/{id}` — Update quantity (auth)
- `DELETE /cart/items/{id}` — Remove item (auth)
- `DELETE /cart` — Clear cart (auth)

### Order Service
- `POST /orders` — Place order (auth)
- `GET /orders` — List orders (auth)
- `GET /orders/{id}` — Get order (auth)
- `PUT /orders/{id}/status` — Update status (auth)

### Payment Service
- `POST /payments` — Create payment intent (auth)
- `GET /payments` — List payments (auth)
- `GET /payments/{id}` — Get payment (auth)
- `POST /webhooks/stripe` — Stripe webhook

### Notification Service
- `POST /notifications/email` — Send email (auth)
- `POST /notifications/order-confirmation` — Order confirmation (auth)
- `POST /notifications/shipping-update` — Shipping update (auth)

## Environment Variables

Copy `.env.example` to `.env` in each service directory. Key variables:

| Variable | Service | Description |
|----------|---------|-------------|
| `DATABASE_URL` | All DB services | PostgreSQL connection string |
| `JWT_SECRET` | All services | Shared JWT signing secret |
| `STRIPE_SECRET_KEY` | Payment | Stripe API key |
| `SMTP_HOST/USER/PASSWORD` | Notification | Email server credentials |
