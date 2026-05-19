from fastapi import FastAPI,Depends,HTTPException
import xlsxwriter
import smtplib
from email.message import EmailMessage
from mimetypes import guess_type
from main import Session,SessionLocal, Companys, employees, menus, order
from pyda import companys,Employee,menu,Order,Login
from jose import jwt
from datetime import datetime, timedelta, timezone


app=FastAPI()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

SECRET_KEY = "Sathish@123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_token(data: dict):   
    to_encode = data
    expire = datetime.now(timezone.utc)+ timedelta(minutes=30)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@app.post("/login")
def login(credentials: Login, db: Session = Depends(get_db)):
    user = db.query(employees).filter(employees.email_id == credentials.Email_ID).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email_id")

    if user.passwords != credentials.password:
        raise HTTPException(status_code=401, detail="Invalid password")

    if user.role != "super_admin":
        raise HTTPException(status_code=403, detail="Access denied: not a super_admin")

    token = create_token(data={"sub": user.email_id, "user_id": user.id, "passwords": user.passwords})
    
    return {"Message":"Login successfully", "token":token}


@app.post("/create_company")
def create_company(c1:companys,db : Session = Depends(get_db)):
    new_company=Companys(company_name=c1.company_name,mail_id=c1.mail_id)
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    return{"Message":"New company added successfully"}

@app.post("/create_user")
def create_user(e1:Employee,db: Session = Depends(get_db)):
    get_company_data = db.query(Companys).filter(Companys.company_name.ilike(e1.company_name),Companys.id == e1.company_id).first()
    
    if not get_company_data:
        return{"message":"Invalid company name"}
    
    new_user = employees(name=e1.name,role=e1.role,mobile_number=e1.mobile_number,company_name=e1.company_name,company_id=e1.company_id,email_id=e1.email_id,passwords=e1.passwords)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return{"message":"user added Successfully"}

@app.post("/create_menu")
def create_menu(m1:menu,db: Session = Depends(get_db)):
    new_menu=menus(snack_name=m1.snack_name,snack_price=m1.snack_price)
    db.add(new_menu)
    db.commit()
    db.refresh(new_menu)
    return{"Message":"New menu added sucessfully"}

@app.post("/create_order")
def create_order(ord1:Order,db:Session = Depends(get_db)):
    new_order=order(snack_name=ord1.snack_name,snack_price=ord1.snack_price,company_id=ord1.company_id,employee_id=ord1.employee_id)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return{"Message":"New order added sucessfully"}

@app.put("/update_menu/{id}")
def update_menu(id:int,m2:menu,db:Session = Depends(get_db)): 
    updates_menu = db.query(menus).filter(menus.id == id).first()
    updates_menu.snack_name=m2.snack_name
    updates_menu.snack_price=m2.snack_price
    db.commit()
    db.refresh(updates_menu)
    return{"Message":"New menu updated successfully"}

@app.put("/update_company/{id}")
def update_company(id:int,c2:companys,db:Session = Depends(get_db)):
    updates_company = db.query(Companys).filter(Companys.id == id).first()
    updates_company.company_name=c2.company_name
    updates_company.mail_id=c2.mail_id
    db.commit()
    db.refresh(updates_company)
    return{"Message":"New company details updated succesfully"}

@app.get("/test")
def get_company_users(db: Session = Depends(get_db)):
    results = (
        db.query(Companys.id.label("company_id"),Companys.company_name, Companys.mail_id, employees.name.label("employee_name"),employees.id.label("employee_id"),employees.role,employees.mobile_number,menus.snack_name,menus.snack_price,order.purchase_date)
        .join(employees, Companys.id == employees.company_id)
        .join(order, employees.id == order.employee_id)  
        .join(menus, menus.snack_name == order.snack_name)
        .filter(Companys.company_name == "pentafox") 
        .all() 
    )
    data = []
    for r in results:
        data.append({
            "company_id": r.company_id,
            "company_name": r.company_name,
            "employee_id": r.employee_id,
            "employee_name": r.employee_name,
            "snack_name": r.snack_name,
            "snack_price": r.snack_price,
            "purchase_date": r.purchase_date,
        })

    generate_excel_report(data)

    return {"message : ":"Report added successfully"}

def generate_excel_report(data):
    workbook = xlsxwriter.Workbook("canteen_report.xlsx")
    worksheet = workbook.add_worksheet("users_report")

    total_amount = sum(entry["snack_price"] for entry in data)
    total_items = len(data)

    worksheet.write(0, 0, "SUMMARY")
    worksheet.write(1, 0, "Total Amount")
    worksheet.write(1, 1, total_amount)
    worksheet.write(2, 0, "Total Snack Item's")
    worksheet.write(2, 1, total_items)

    worksheet.write(4, 0, "S.No")
    worksheet.write(4, 1, "company_id")
    worksheet.write(4, 2, "company_name")
    worksheet.write(4, 3, "employee_name")
    worksheet.write(4, 4, "snack_name")
    worksheet.write(4, 5, "snack_price")
    worksheet.write(4, 6, "purchase_date")

    for index, entry in enumerate(data):
        row = 4 + 1 + index
        worksheet.write(row, 0, index + 1)
        worksheet.write(row, 1, entry["company_id"])
        worksheet.write(row, 2, entry["company_name"])
        worksheet.write(row, 3, entry["employee_name"])
        worksheet.write(row, 4, entry["snack_name"])
        worksheet.write(row, 5, entry["snack_price"])
        worksheet.write(row, 6, str(entry["purchase_date"]))

    workbook.close()

@app.get("/sent_email")
def sent_email():
    EMAIL_ADDRESS = "sathishveerasamy5@gmail.com"  
    EMAIL_PASSWORD = "khxbrwdomthaijyn"
    

    msg = EmailMessage()

    msg['Subject'] = "GRG canteen report"
    msg['To'] = "sathishkumar88351@gmail.com"

    msg.set_content("Find attached the GRG canteen report.")

    filepath = "canteen_report.xlsx" 

    with open(filepath, "rb") as f:
        data = f.read()
        mime_type, _ = guess_type(filepath)
        maintype, subtype = mime_type.split("/") 
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filepath)


    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)

        return {"message": "Email sent successfully."}