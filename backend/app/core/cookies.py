from fastapi import Response

from app.core.config import get_settings

settings = get_settings()


def set_auth_cookies(response: Response, access_token: str, refresh_token: str, tipo: str) -> None:
    secure = settings.ENVIRONMENT == "production"
    access_max_age = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    refresh_max_age = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=access_max_age,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=refresh_max_age,
        path="/",
    )
    response.set_cookie(
        key="user_tipo",
        value=tipo,
        httponly=False,
        secure=secure,
        samesite="lax",
        max_age=access_max_age,
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    for key in ("access_token", "refresh_token", "user_tipo"):
        response.delete_cookie(key=key, path="/")
