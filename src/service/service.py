from typing import override

from repository.book_repository import BookRepository
from repository.user_repository import UserRepository


class BaseService:
    db = BookRepository()

    def list(self):
        return self.db.list()

    def create(self, **kwargs):
        return self.db(**kwargs)

    def update(self, **kwargs):
        return self.db.update(**kwargs)

    def delete(self, pk: any):
        return self.db.delete(pk)

    def retrieve(self, pk: any):
        return self.db.retrieve(pk)


class Bookservice(BaseService):
    db = BookRepository()

    @override
    def list(self):
        return self.db.list()

    @override
    def create(self, **kwargs):
        return self.db(**kwargs)

    @override
    def update(self, **kwargs):
        return self.db.update(**kwargs)

    @override
    def delete(self, pk: any):
        return self.db.delete(pk)

    @override
    def retrieve(self, pk: any):
        return self.db.retrieve(pk)


class UserService(BaseService):
    db = UserRepository()

    def create_user(self):
        pass
