from __future__ import annotations

import uuid

import pytest
from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import NoBrokersAvailable

pytestmark = pytest.mark.integration

TEST_TOPIC = "integration-test-topic"
TEST_MESSAGE = "hello-kafka-integration-test"


def test_publish_and_subscribe(kafka_bootstrap_servers: str) -> None:
    producer = KafkaProducer(
        bootstrap_servers=kafka_bootstrap_servers,
        value_serializer=lambda value: value.encode("utf-8"),
    )
    consumer = KafkaConsumer(
        TEST_TOPIC,
        bootstrap_servers=kafka_bootstrap_servers,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        consumer_timeout_ms=15_000,
        group_id=f"integration-test-{uuid.uuid4()}",
        value_deserializer=lambda value: value.decode("utf-8"),
    )

    try:
        producer.send(TEST_TOPIC, TEST_MESSAGE).get(timeout=10)
        producer.flush()

        received = None
        for record in consumer:
            received = record.value
            break

        assert received == TEST_MESSAGE
    except NoBrokersAvailable as exc:
        pytest.fail(f"Could not connect to Kafka at {kafka_bootstrap_servers}: {exc}")
    finally:
        producer.close()
        consumer.close()
