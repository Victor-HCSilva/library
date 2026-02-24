from fastapi import APIRouter, FastAPI

app = FastAPI()

# Definição do Router
router = APIRouter(prefix="/api/books", tags=["Books"])


@app.get("/")
async def root():
    return {"message": "Hello World"}


@router.get("/list_users/")
def list_users():
    return {"message": "Listando usuários..."}


@router.get("/user/{user_id}")
def retrieve_user(user_id: int):
    return {"message": f"Retornando usuário {user_id}"}


@router.post("/create_user/")
def create_user(params: dict):
    return {"message": "Usuário criado!", "dados": params}


@router.put("/update_user/{user_id}")
def update_user(user_id: int, params: dict):
    return {"message": f"Usuário {user_id} atualizado"}


@router.delete("/delete_user/{user_id}")
def delete_user(user_id: int):
    return {"message": f"Usuário {user_id} deletado"}


app.include_router(router)
