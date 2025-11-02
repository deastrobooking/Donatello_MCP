
#!/bin/bash

# Build frontend
cd frontend
npm install
npm run build
cd ..

# Start backend (which now serves the frontend)
uvicorn web_app:app --host 0.0.0.0 --port 80
