from fastapi import FastAPI

from routers import exercises_router, sets_router, workouts_router

app = FastAPI()

app.include_router(workouts_router)
app.include_router(exercises_router)
app.include_router(sets_router)


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
