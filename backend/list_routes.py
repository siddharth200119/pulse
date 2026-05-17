from src.api import main_router
for route in main_router.routes:
    print(f"{route.methods} {route.path}")
