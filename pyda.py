from pydantic import BaseModel,EmailStr
from main import RoleEnum

class companys(BaseModel):
    company_name : str
    mail_id : EmailStr

class Employee(BaseModel):
    name : str
    role : RoleEnum
    mobile_number : str
    company_name : str
    company_id : int
    email_id :EmailStr
    passwords : str

class menu(BaseModel):
    snack_name : str
    snack_price : int

class Order(BaseModel):
    snack_name : str
    snack_price : int
    company_id : int
    employee_id : int

class Login(BaseModel):
    Email_ID: EmailStr
    password: str
