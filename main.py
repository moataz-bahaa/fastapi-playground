from fastapi import FastAPI

api = FastAPI()


@api.get("/")
def index():
    return [{"id": 1, "name": "test todo"}]


@api.get("/cacluations")
def calculations():
    # do some heavy calculations
    pass
    return ""
