from sqlalchemy.orm import Session
from app.models.schema import Provider
from app.repositories.base import BaseRepository

class ProviderRepository(BaseRepository[Provider]):
    """
    Repositorio para la entidad de Proveedores.
    Hereda todos los métodos CRUD estándar de BaseRepository:
      - get(db, id)
      - get_multi(db, skip, limit)
      - create(db, obj_in)
      - update(db, db_obj, obj_in)
      - remove(db, id)
    """

    def get_by_nit(self, db: Session, *, nit: str) -> Provider | None:
        """
        Obtener un proveedor buscando por su NIT único.
        """
        return db.query(self.model).filter(self.model.nit == nit).first()

# Instancia global del repositorio de proveedores
provider_repository = ProviderRepository(Provider)
