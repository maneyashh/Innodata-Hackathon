#!/bin/bash
mkdir -p /logs/verifier
cp /tests/test_feature.py /app/tests/test_feature.py
cd /app
/opt/venv/bin/python /tests/grade.py
