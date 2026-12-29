"""Optional accounts: the same searches on every device."""

from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, StringConstraints

from app.api.v1.access import COOKIE, MaybeUser, SignedIn, visitor
from app.core.quota import Quota
from app.infrastructure import accounts
from app.infrastructure.accounts import LOGIN_DAYS, User

Email = Annotated[
    str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
]
Password = Annotated[str, Field(min_length=8, max_length=128)]

per_visitor = Quota(10, 60)
per_email = Quota(10, 900)  # guessing one account's password from many addresses
new_accounts = Quota(200, 86400)


class Credentials(BaseModel):
    email: Email
    password: Password
    sessions: List[UUID] = Field([], max_length=30, description="Searches made in this browser before signing in")


class Recovery(Credentials):
    code: str = Field(..., max_length=40)


class PasswordChange(BaseModel):
    password: str = Field(..., max_length=128)
    new_password: Password


class PasswordCheck(BaseModel):
    password: str = Field(..., max_length=128)


def limit_tries(request: Request) -> None:
    if not per_visitor.take(visitor(request)):
        raise HTTPException(429, "too_many_tries")


router = APIRouter(prefix="/account")
guarded = [Depends(limit_tries)]


def _limit_email(email: str) -> None:
    if not per_email.take(email):
        raise HTTPException(429, "too_many_tries")


def _sign_in(response: Response, user: User) -> None:
    response.set_cookie(
        COOKIE, accounts.sign_in(user), max_age=LOGIN_DAYS * 86400, path="/", secure=True, httponly=True, samesite="strict"
    )


def _sign_out(response: Response) -> None:
    response.delete_cookie(COOKIE, path="/", secure=True, httponly=True, samesite="strict")


def _check_password(user: User, password: str) -> None:
    _limit_email(user.email)
    if not accounts.with_password(user.email, password):
        raise HTTPException(403, "wrong_password")


@router.get("")
def read_account(user: MaybeUser):
    return {"email": user.email if user else None}


@router.post("", status_code=201, dependencies=guarded)
def create_account(form: Credentials, response: Response):
    if not new_accounts.take():
        raise HTTPException(429, "too_many_tries")
    try:
        user, code = accounts.create(form.email, form.password)
    except accounts.EmailTaken as error:
        raise HTTPException(409, "email_taken") from error
    accounts.claim(user, [str(s) for s in form.sessions])
    _sign_in(response, user)
    return {"email": user.email, "recovery_code": code}


@router.post("/sign-in", dependencies=guarded)
def sign_in(form: Credentials, response: Response):
    _limit_email(form.email)
    user = accounts.with_password(form.email, form.password)
    if not user:
        raise HTTPException(403, "wrong_sign_in")
    accounts.claim(user, [str(s) for s in form.sessions])
    _sign_in(response, user)
    return {"email": user.email}


@router.post("/recover", dependencies=guarded)
def recover(form: Recovery, response: Response):
    _limit_email(form.email)
    done = accounts.recover(form.email, form.code, form.password)
    if not done:
        raise HTTPException(403, "wrong_code")
    user, code = done
    accounts.claim(user, [str(s) for s in form.sessions])
    _sign_in(response, user)
    return {"email": user.email, "recovery_code": code}


@router.post("/sign-out", status_code=204)
def sign_out(response: Response, token: Annotated[str | None, Cookie(alias=COOKIE)] = None):
    if token:
        accounts.sign_out(token)
    _sign_out(response)


@router.post("/password", status_code=204, dependencies=guarded)
def change_password(form: PasswordChange, user: SignedIn, response: Response):
    _check_password(user, form.password)
    accounts.change_password(user, form.new_password)
    _sign_in(response, user)


@router.post("/delete", status_code=204, dependencies=guarded)
def delete_account(form: PasswordCheck, user: SignedIn, response: Response):
    _check_password(user, form.password)
    accounts.delete(user)
    _sign_out(response)
