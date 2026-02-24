from fastapi import APIRouter


router = APIRouter(prefix"/api/books", tags=["Books"])


# TODO: Verificar se o tipo de usuário que está fazendo a requisição
# Se não puder é barrado, claro
@router.post("/create_user/")
def create_user(params: dict):
    return { "message": params }

@router.get("/list_users/")
def list_users():
    return {"message": "Contruindo ..."}

@router.get("/create_user/") # TODO: Fazer algo como /{pk}
def retrieve_user():
    return {"message": "Contruindo ..."}

# TODO: params: dict
@router.get("/create_user/")
def create_user(params: dict):
    return {"message": "Contruindo ..."}

# TODO: update/{pk}
@router.get("/update_user/")
def update_user():
    return {"message": "Contruindo ..."}

# TODO: delete/{pk}
@router.get("/delete_user/")
def delete_user():
    return {"message": "Contruindo ..."}

@router.get("/books/")
def list_books():
    return {"message": "Contruindo ..."}

@router.get("/book/") # TODO: Fazer algo como /{pk}
def retrieve_book():
    return {"message": "Contruindo ..."}

# TODO: params: dict
@router.get("/book/")
def create_book(params: dict):
    return {"message": "Contruindo ..."}

# TODO: update/{pk}
@router.get("/update_book/")
def update_book():
    return {"message": "Contruindo ..."}

# TODO: delete/{pk}
@router.get("/delete/")
def delete_book():
    return {"message": "Contruindo ..."}



