#!/bin/bash
# Quick start script for FlexCode

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run FlexCode
python -m flexcode.main "$@"
