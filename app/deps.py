from fastapi import Header, HTTPException


# Simulación de seguridad mínima para demos
async def require_role(x_role: str | None = Header(default=None)):
    if x_role is None:
        raise HTTPException(status_code=403, detail="Falta cabecera X-Role")
    return x_role