from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import auth, db

BASE = Path(__file__).parent
STATUSES = ["envoyée", "relancée", "entretien", "refusée", "acceptée"]

app = FastAPI(title="Suivi de stage")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")
db.init_db()


def current_user(request: Request):
    user_id = auth.read_token(request.cookies.get("session", ""))
    if user_id is None:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user_id


def open_session(user_id):
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("session", auth.create_token(user_id))
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {})


@app.post("/register")
def register(request: Request, email: str = Form(...), password: str = Form(...)):
    if db.get_user_by_email(email):
        return templates.TemplateResponse(
            request, "register.html", {"error": "Cet e-mail est déjà utilisé."}, status_code=400
        )
    return open_session(db.create_user(email, auth.hash_password(password)))


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {})


@app.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...)):
    user = db.get_user_by_email(email)
    if user is None or not auth.verify_password(password, user["password_hash"]):
        return templates.TemplateResponse(
            request, "login.html", {"error": "E-mail ou mot de passe incorrect."}, status_code=401
        )
    return open_session(user["id"])


@app.post("/logout")
def logout():
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("session")
    return response


@app.get("/")
def home(request: Request, q: str = "", user_id: int = Depends(current_user)):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"applications": db.list_applications(user_id, q), "q": q, "statuses": STATUSES},
    )


@app.post("/applications")
def add(
    company: str = Form(...),
    position: str = Form(...),
    status: str = Form("envoyée"),
    notes: str = Form(""),
    user_id: int = Depends(current_user),
):
    if status not in STATUSES:
        raise HTTPException(status_code=400, detail="Statut inconnu")
    db.add_application(user_id, company, position, status, notes)
    return RedirectResponse("/", status_code=303)


@app.get("/applications/{application_id}")
def detail(request: Request, application_id: int, user_id: int = Depends(current_user)):
    application = db.get_application(application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return templates.TemplateResponse(request, "detail.html", {"application": application})


@app.post("/applications/{application_id}/delete")
def delete(application_id: int, user_id: int = Depends(current_user)):
    if db.get_application(application_id) is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    db.delete_application(application_id)
    return RedirectResponse("/", status_code=303)
