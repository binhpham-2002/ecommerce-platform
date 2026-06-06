# E-Commerce Platform Architecture

## Services

### User Service (port 8000)
Responsible for:
- Registration with email validation
- JWT-based authentication
- User profile management

Database: PostgreSQL (`users_db`)
Tables: `users`

### Product Service (port 8001)
Responsible for:
- Product catalog (CRUD)
- Category management
- Search and filtering
- Pagination

Database: PostgreSQL (`products_db`)
Tables: `products`, `categories`

### Cart Service (port 8002)
Responsible for:
- Shopping cart per user
- Add/remove/update items
- Auto-merge duplicate products
- Cart totals calculation

Database: PostgreSQL (`carts_db`)
Tables: `cart_items`

### Order Service (port 8003)
Responsible for:
- Order placement with line items
- Order status lifecycle (pending → confirmed → shipped → delivered)
- Order history and pagination

Database: PostgreSQL (`orders_db`)
Tables: `orders`, `order_items`

### Payment Service (port 8004)
Responsible for:
- Stripe PaymentIntent creation
- Payment status tracking
- Webhook processing for async payment updates

Database: PostgreSQL (`payments_db`)
Tables: `payments`

### Notification Service (port 8005)
Responsible for:
- Email sending via SMTP
- Order confirmation emails
- Shipping update emails

Database: None (stateless)

## Infrastructure

### API Gateway (NGINX, port 80)
- Single entry point for all clients
- Routes requests by URL path to correct service
- Handles CORS, rate limiting (configurable)

### Authentication Flow
1. User registers/logs in via User Service → receives JWT
2. JWT shared secret across all services
3. Each service validates JWT independently (no inter-service call needed)
4. GET endpoints on Product Service are public; all others require JWT

### Inter-Service Communication
- Currently: REST APIs via API Gateway
- Each service is independently deployable
- No direct service-to-service calls (loose coupling)

### Monitoring
- **Prometheus** (port 9090): Metrics collection
- **Grafana** (port 3000): Dashboards and visualization

### Centralized Logging
- **Elasticsearch** (port 9200): Log storage and search
- **Logstash** (port 5000): Log ingestion and processing
- **Kibana** (port 5601): Log visualization

### CI/CD
- GitHub Actions pipeline
- Per-service test matrix
- Docker image build verification
- Integration testing with Docker Compose
