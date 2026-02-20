from fastapi import APIRouter

router = APIRouter(prefix"/api/books", tags=["Books"])

@router.get("/")
def list_books():
    return {"message": "Contruindo ..."}

@router.get("/") # TODO: Fazer algo como /{pk}
def list_retrieve():
    return {"message": "Contruindo ..."}

@router.get("/")
def list_create():
    return {"message": "Contruindo ..."}

@router.get("/update/")
def list_update():
    return {"message": "Contruindo ..."}

@router.get("/delete/")
def list_delete():
    return {"message": "Contruindo ..."}

