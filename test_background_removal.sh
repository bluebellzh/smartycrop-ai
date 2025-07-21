#!/bin/bash

echo "Testing background removal fix..."

# Test with the test image
curl -X POST http://localhost/api/v1/extractions/ \
  -F "file=@test-image.png" \
  -F "mode=icon" \
  -F "grid_rows=3" \
  -F "grid_cols=3" \
  -v

echo -e "\n\nJob submitted. Check the logs with:"
echo "docker logs iconextractor-celery_worker-1 --tail 100"