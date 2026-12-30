import uvicorn
from fastapi import FastAPI
from app.routers import languages_route, course_route, problem_route, exam_route

app = FastAPI(title="IPASS Backend API", version="0.1.0")
app.include_router(languages_route.router)
app.include_router(course_route.router)
app.include_router(problem_route.router)
app.include_router(exam_route.router)

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

  

  