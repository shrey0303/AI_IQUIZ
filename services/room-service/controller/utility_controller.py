from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from model.room_model import rooms

router = APIRouter(tags=["utility"])

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "active_rooms": len(rooms)}

@router.get("/", response_class=HTMLResponse)
async def test_page():
    """Serve the test HTML page"""
    try:
        with open("test_view.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="""
        <html>
        <head><title>Room Service</title></head>
        <body>
            <h1>Room Service is Running!</h1>
            <p>Test page not found. Make sure test_view.html exists in the same directory.</p>
            <p><a href="/docs">API Documentation</a></p>
            <p><a href="/health">Health Check</a></p>
        </body>
        </html>
        """)

@router.get("/test", response_class=HTMLResponse)
async def test_page_alt():
    """Alternative route for the test HTML page"""
    return await test_page()
