from multiprocessing import Value

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import JSONResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from database import initialize_db, fetch_all, fetch_task, insert_task, put_task, remove_task
from dotenv import load_dotenv
from supabase import Client, create_client
from supabase_auth.errors import AuthApiError
import os


load_dotenv()

supabase: Client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

db_url = os.environ["DATABASE_URL"]

initialize_db(db_url)

app = FastAPI()

@app.exception_handler(HTTPException)
async def http_exception_handler(req: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})

bearer_scheme = HTTPBearer(auto_error=False)

@app.get("/")
async def root():
    """Task info."""
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }


@app.get("/health")
async def status():
    """Server status."""
    return { "status": "ok" }


@app.get("/tasks")
async def get_tasks():
    """Lists all tasks."""
    return fetch_all(db_url)


@app.get("/tasks/{id}")
async def get_task(id: int):
    """Lists a speific task by ID"""
    result = fetch_task(db_url, id)
    if result is not None:
        return result

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {id} not found"},
    )


@app.post("/tasks",
status_code=201,
openapi_extra={
    "requestBody": {
        "required": True,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "minLength": 1}
                    },
                    "required": ["title"],
                },
                "example": {"title": "Buy milk"},
            }
        },
    }
},)
async def create_task(req: Request):
    """Creates a new task."""
    body = await req.json()

    if not isinstance(body, dict):
        return JSONResponse(
            status_code=400,
            content={"error": "Request body must be a JSON object"},
        )

    title = body.get("title")

    if not isinstance(title, str) or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title must be a non-empty string"},
        )

    insertion_id = insert_task(db_url, title)
    if insertion_id is None:
        return JSONResponse(status_code=500, content={"error": "Failed to create task"})
    response = {"id": insertion_id, "title": title, "done": False}
    return JSONResponse(status_code=201, content = response)



@app.put(
    "/tasks/{id}",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "minLength": 1},
                            "done": {"type": "boolean"},
                        },
                        "anyOf": [
                            {"required": ["title"]},
                            {"required": ["done"]},
                        ],
                    },
                    "example": {"done": True},
                }
            },
        }
    },
)

async def update_task(id: int, req: Request):
    """Updates a task's title or done (completion status)."""
    try:
        body = await req.json()
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid request body"}
        )

    if not isinstance(body, dict):
        return JSONResponse(
            status_code=400,
            content={"error": "Request body must be a JSON object"},
        )

    title = body.get("title")
    done = body.get("done")

    if (not title) and (done is None):
        return JSONResponse(
            status_code=400,
            content={"error": "Request must contain either title (str) or done (bool)"},
        )

    if "title" in body and (not isinstance(title, str) or not title.strip()):
        return JSONResponse(
            status_code=400,
            content={"error": "Title must be a non-empty string"},
        )


    if "done" in body and not isinstance(done, bool):
        return JSONResponse(
            status_code=400,
            content={"error": "Done must be a non-empty boolean"},
        )


    updated_task = put_task(db_url, id, title, done)
    if updated_task:
        return JSONResponse(
            status_code=200,
            content = updated_task
        )

    return JSONResponse(
        status_code=404,
        content={"error": "Unknown id"}
    )


@app.delete("/tasks/{id}")
async def delete_task(id: int):
    """Deletes a task."""
    deletion_status = remove_task(db_url, id)
    if deletion_status:
        return Response(status_code=204)

    return JSONResponse(
        status_code=404,
        content={"error": "Unknown id"}
    )


@app.post("/auth/signup")
async def signup(req: Request):
    try:
        body = await req.json()
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    if not isinstance(body, dict):
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    email = body.get("email")
    password = body.get("password")

    if not isinstance(email, str) or not email.strip():
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    if not isinstance(password, str) or not password.strip():
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    try:
        res = supabase.auth.sign_up({"email": email.strip(), "password": password})
        if res.user is None:
            return JSONResponse(status_code=400, content={"error": "Bad Request"})
        return JSONResponse(
            status_code=201,
            content={"user": res.user.model_dump(mode="json")},
        )
    except AuthApiError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@app.post("/auth/login")
async def login(req: Request):
    try:
        body = await req.json()
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    if not isinstance(body, dict):
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    email = body.get("email")
    password = body.get("password")

    if not isinstance(email, str) or not email.strip():
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    if not isinstance(password, str) or not password.strip():
        return JSONResponse(status_code=400, content={"error": "Bad Request"})

    try:
        res = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
        if res.user is None or res.session is None:
            return JSONResponse(status_code=401, content={"error": "Invalid login credentials"})
        return JSONResponse(
            status_code=200,
            content={
                "access_token": res.session.access_token,
                "refresh_token": res.session.refresh_token,
            },
        )

    except AuthApiError as e:
        return JSONResponse(status_code=401, content={"error": "Invalid login credenttaisl"})


@app.get("/public/info")
async def public_info():
    return JSONResponse(
        status_code=200,
        content={"message": "Welcome stranger! This info is public."}
    )


def authenticate_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Access token required")

    token = credentials.credentials
    try:
        res = supabase.auth.get_user(token)
        if res is None or res.user is None:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        return res.user
    except AuthApiError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/protected/profile")
async def protected_profile(user=Depends(authenticate_user)):
    return JSONResponse(
        status_code=200,
        content={
            "id": user.id,
            "email": user.email,
            "created_at": str(user.created_at),
        },
    )


@app.get("/protected/dashboard")
async def protected_dashboard(user=Depends(authenticate_user)):
    return {"message": f"Welcome to your dashboard, {user.email}!"}


@app.post("/auth/logout")
async def logout(user=Depends(authenticate_user)):
    supabase.auth.sign_out()
    return Response(status_code=204)
