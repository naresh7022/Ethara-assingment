from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
from fastapi.templating import Jinja2Templates

# ✅ FIRST: app define karo
app = FastAPI()

# ✅ templates setup
templates = Jinja2Templates(directory="templates")

# ✅ DB create
models.Base.metadata.create_all(bind=engine)

# ✅ dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ routes (ab app defined hai, isliye error nahi aayega)
@app.get("/", response_class=HTMLResponse)
def read_tasks(request: Request, db: Session = Depends(get_db)):
    tasks = db.query(models.Task).all()
    return templates.TemplateResponse("index.html", {"request": request, "tasks": tasks})

@app.post("/add")
def add_task(title: str = Form(...), db: Session = Depends(get_db)):
    new_task = models.Task(title=title)
    db.add(new_task)
    db.commit()
    return RedirectResponse("/", status_code=303)

@app.get("/delete/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    db.delete(task)
    db.commit()
    return RedirectResponse("/", status_code=303)

@app.get("/complete/{task_id}")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    task.completed = not task.completed
    db.commit()
    return RedirectResponse("/", status_code=303)