from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
import sqlite3


# Validation
class vehicle(BaseModel):
    name: str
    type: str
    regno: str
    fuel: str
    price: int
    image: str
    status: int


# Database Connection
def get_connection():
    connection = sqlite3.connect("vehicles.db")
    return connection


# Create Table
def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    q = """
    CREATE TABLE IF NOT EXISTS vehicles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        type TEXT,
        regno TEXT,
        fuel TEXT,
        price INTEGER,
        image TEXT,
        status INTEGER
    )
    """

    cursor.execute(q)

    connection.commit()
    connection.close()


create_table()


# FastAPI Application
app = FastAPI()

templates = Jinja2Templates(
    directory="templates"
)


# Home Page
@app.get("/")
def home_page(req: Request):

    connection = get_connection()
    cursor = connection.cursor()

    q = "SELECT * FROM vehicles"

    cursor.execute(q)

    vehicles = cursor.fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=req,
        name="home.html",
        context={"v": vehicles}
    )


# Add Vehicle Page
@app.get("/vehicles/add")
def vehicle_add(req: Request):

    return templates.TemplateResponse(
        request=req,
        name="add.html",
        context={}
    )


# Insert Vehicle
@app.post("/vehicles/add")
def create_vehicle(
    name=Form(),
    type=Form(),
    regno=Form(),
    fuel=Form(),
    price=Form(),
    image=Form(),
    status=Form()
):

    # Validation
    veh = vehicle(
        name=name,
        type=type,
        regno=regno,
        fuel=fuel,
        price=price,
        image=image,
        status=status
    )

    values = (
        veh.name,
        veh.type,
        veh.regno,
        veh.fuel,
        veh.price,
        veh.image,
        veh.status
    )

    connection = get_connection()
    cursor = connection.cursor()

    q = """
    INSERT INTO vehicles
    (name, type, regno, fuel, price, image, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    cursor.execute(q, values)

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# Single Vehicle
@app.get("/vehicles/{vehicle_id}")
def single_vehicle(req: Request, vehicle_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    q = "SELECT * FROM vehicles WHERE id=?"

    cursor.execute(q, (vehicle_id,))

    vehicle_data = cursor.fetchone()

    connection.close()

    if vehicle_data is None:
        return {"message": "Vehicle not found"}

    return templates.TemplateResponse(
        request=req,
        name="vehicle.html",
        context={"veh": vehicle_data}
    )


# Delete Vehicle
@app.post("/vehicles/del/{vehicle_id}")
def delete_vehicle(vehicle_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    q = "DELETE FROM vehicles WHERE id=?"

    cursor.execute(q, (vehicle_id,))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# Edit Vehicle Page
@app.get("/vehicles/edit/{vehicle_id}")
def edit_vehicle(req: Request, vehicle_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    q = "SELECT * FROM vehicles WHERE id=?"

    cursor.execute(q, (vehicle_id,))

    vehicle_data = cursor.fetchone()

    connection.close()

    if vehicle_data is None:
        return {"message": "Vehicle not found"}

    return templates.TemplateResponse(
        request=req,
        name="edit.html",
        context={"veh": vehicle_data}
    )


# Update Vehicle
@app.post("/vehicles/edit/{vehicle_id}")
def update_vehicle(
    vehicle_id: int,
    name=Form(),
    type=Form(),
    regno=Form(),
    fuel=Form(),
    price=Form(),
    image=Form(),
    status=Form()
):

    # Validation
    veh = vehicle(
        name=name,
        type=type,
        regno=regno,
        fuel=fuel,
        price=price,
        image=image,
        status=status
    )

    values = (
        veh.name,
        veh.type,
        veh.regno,
        veh.fuel,
        veh.price,
        veh.image,
        veh.status,
        vehicle_id
    )

    connection = get_connection()
    cursor = connection.cursor()

    q = """
    UPDATE vehicles
    SET name=?, type=?, regno=?, fuel=?,
        price=?, image=?, status=?
    WHERE id=?
    """

    cursor.execute(q, values)

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )
