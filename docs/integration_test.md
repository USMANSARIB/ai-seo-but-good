# Integration Test Plan: Frontend <> Backend
**Date:** 2026-01-04

## Objective
Verify that the Next.js Frontend can successfully communicate with the Python FastAPI Backend.

## Prerequisites
- Frontend dependencies installed (`npm install`).
- Backend dependencies installed (`pip install -r requirements.txt`).

## Test Procedure

### 1. Start Backend
```bash
cd d:/seobodyguard/backend
# Install dependencies if not done
pip install fastapi uvicorn
# Run server
uvicorn main:app --reload
```
*Expected Output:* Server running on `http://127.0.0.1:8000`.

### 2. Start Frontend
```bash
cd d:/seobodyguard/frontend
npm run dev
```
*Expected Output:* Server running on `http://localhost:3000`.

### 3. Verification Steps
1. Open browser to `http://localhost:3000`.
2. Look at the "System Header" (top right) or "Footer".
3. **PASS Condition**: Text reads `BACKEND: ONLINE` in Green.
4. **FAIL Condition**: Text reads `BACKEND: OFFLINE` or `ERROR` in Red.

## Troubleshooting
- **CORS Error**: Ensure `main.py` has `http://localhost:3000` in `allow_origins`.
- **Fetch Error**: Inspect Console Network tab.
