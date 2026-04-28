from routers.auth import router as auth_router
from routers.exercises import router as exercises_router
from routers.sets import router as sets_router
from routers.users import router as users_router
from routers.workouts import router as workouts_router

routers = [
    workouts_router,
    exercises_router,
    sets_router,
    users_router,
    auth_router,
]
