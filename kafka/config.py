import os

BOOTSTRAP_SERVER = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9094"
)

BATCH_SIZE = 65536
LINGER_MS = 3              # Wait up to 20ms to fill the 64 KB batch
COMPRESSION_TYPE = "lz4"    # Fast compression with very low CPU overhead
QUEUE_BUFFERING_MAX_KB = 131072  # 128 MB internal buffer

CONSUMER_GROUP_ID = "fraud-detection-group"
AUTO_OFFSET_RESET = "earliest"

ACKS = "all"