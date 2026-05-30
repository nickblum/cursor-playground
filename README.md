# Kafka integration playground

Containerized Apache Kafka (KRaft, single broker) with a Python integration test that publishes and consumes a message.

## Prerequisites

- Docker and Docker Compose v2
- Python 3.12+

## Start Kafka

```bash
docker compose up -d kafka
```

Kafka listens on `localhost:9092`. Check health:

```bash
docker compose ps
```

## Run integration tests

Install dependencies and run the integration test suite (starts Kafka via Compose if it is not already running):

```bash
pip install -r requirements.txt
pytest -m integration
```

The test `tests/integration/test_kafka_pub_sub.py` connects as a producer and consumer, sends `hello-kafka-integration-test` on topic `integration-test-topic`, and asserts the subscriber receives the same payload.

## Stop Kafka

```bash
docker compose down -v
```
