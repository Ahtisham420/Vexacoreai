# VexaCore AI - Technical Assessment

## Quick Start

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Access
- Backend: http://localhost:8000
- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs

## Tests Implemented

1. **FastAPI + AI Integration** - `backend/app/api/v1/ai_router.py`
2. **React Component System** - `frontend/src/components/chat/SmartChatInterface.jsx`
3. **Database & Business Logic** - `backend/app/services/analytics_service.py`

## File Structure
```
assessment/
├── backend/
│   ├── app/
│   │   ├── api/v1/ai_router.py
│   │   ├── services/analytics_service.py
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/components/chat/SmartChatInterface.jsx
│   └── package.json
├── database/
│   ├── schema.sql
│   └── sample_data.sql
└── README.md
``` 
