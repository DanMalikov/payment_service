# Payment Service

Сервис асинхронной обработки платежей.

## Запуск

Собрать и запустить проект:

```bash
docker compose up --build
```

После запуска будут подняты:

- PostgreSQL
- RabbitMQ
- API
- Outbox Publisher
- Payment Consumer

Swagger:

```text
http://localhost:8000/docs
```

RabbitMQ UI:

```text
http://localhost:15672
```

Логин:

```text
guest
```

Пароль:

```text
guest
```

---

## Создание платежа

```bash
curl -X POST "http://localhost:8000/api/v1/payments/" \
-H "Content-Type: application/json" \
-H "X-API-Key: secret-key" \
-H "Idempotency-Key: order-123" \
-d '{
  "amount": "1000.00",
  "currency": "RUB",
  "description": "Test payment",
  "metadata": {
    "order_id": "123"
  },
  "webhook_url": "https://httpbin.org/post"
}'
```

Пример ответа:

```json
{
  "payment_id": "uuid",
  "status": "pending",
  "created_at": "2026-05-29T12:00:00Z"
}
```

---

## Получение платежа

```bash
curl \
-H "X-API-Key: secret-key" \
http://localhost:8000/api/v1/payments/{payment_id}
```

---

## Проверка работы

Посмотреть логи:

```bash
docker compose logs -f api
```

```bash
docker compose logs -f outbox_publisher
```

```bash
docker compose logs -f payment_consumer
```

Подключиться к PostgreSQL:

```bash
docker exec -it payment_service-postgres-1 \
psql -U postgres -d payment_service
```

Посмотреть платежи:

```sql
SELECT id, status FROM payments;
```

Посмотреть события Outbox:

```sql
SELECT id, status FROM outbox;
```

Для успешно обработанного события:

```text
payments.status = succeeded | failed
outbox.status = published
```