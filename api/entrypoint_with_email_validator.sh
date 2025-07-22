#!/bin/bash

echo "Installing email-validator..."
pip install email-validator==2.1.0

echo "Starting API server..."
uvicorn app.main:app --host 0.0.0.0 --port 8000