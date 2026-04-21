from fastapi import FastAPI

from routers import routers

app = FastAPI()

for router in routers:
    app.include_router(router)


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
