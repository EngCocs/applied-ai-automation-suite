from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.schemas.provider import ProviderCreate, ProviderUpdate, ProviderResponse
from app.repositories.provider_repository import provider_repository

router = APIRouter()

@router.post("/", response_model=ProviderResponse, status_code=status.HTTP_201_CREATED)
def create_provider(provider_in: ProviderCreate, db: Session = Depends(get_db)):
    
    existing_provider = provider_repository.get_by_nit(db, nit=provider_in.nit)
    if existing_provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un proveedor registrado con este NIT."
        )
    return provider_repository.create(db, obj_in=provider_in.model_dump())

@router.get("/", response_model=list[ProviderResponse])
def read_providers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    
    return provider_repository.get_multi(db, skip=skip, limit=limit)

@router.get("/{provider_id}", response_model=ProviderResponse)
def read_provider(provider_id: int, db: Session = Depends(get_db)):
    
    db_provider = provider_repository.get(db, id=provider_id)
    if not db_provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proveedor no encontrado."
        )
    return db_provider

@router.put("/{provider_id}", response_model=ProviderResponse)
def update_provider(provider_id: int, provider_in: ProviderUpdate, db: Session = Depends(get_db)):
    
    db_provider = provider_repository.get(db, id=provider_id)
    if not db_provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proveedor no encontrado."
        )
    
    # Si actualiza el NIT, validar unicidad
    if provider_in.nit is not None and provider_in.nit != db_provider.nit:
        nit_check = provider_repository.get_by_nit(db, nit=provider_in.nit)
        if nit_check:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe otro proveedor registrado con este NIT."
            )
            
    update_data = provider_in.model_dump(exclude_unset=True)
    return provider_repository.update(db, db_obj=db_provider, obj_in=update_data)

@router.delete("/{provider_id}", response_model=ProviderResponse)
def delete_provider(provider_id: int, db: Session = Depends(get_db)):

    db_provider = provider_repository.get(db, id=provider_id)
    if not db_provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proveedor no encontrado."
        )
    return provider_repository.remove(db, id=provider_id)
