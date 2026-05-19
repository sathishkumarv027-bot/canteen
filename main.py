from sqlalchemy import Column,String,Integer,ForeignKey,Enum,create_engine,TIMESTAMP,func
from sqlalchemy.orm import Session,sessionmaker,declarative_base
import enum

DATABASE_URL="postgresql://postgres:sk123@localhost:5432/grgcanteen"

engine=create_engine(DATABASE_URL,echo=False)
SessionLocal=sessionmaker(bind=engine)
Base=declarative_base() 

class Companys(Base):
    __tablename__="company"
    id = Column(Integer,primary_key=True,autoincrement=True)
    company_name = Column(String)
    mail_id = Column(String)

class RoleEnum(str, enum.Enum):
    super_admin = "super_admin"
    admin = "admin"
    manager = "manager"
    hr = "hr"
    employee = "employee"

class employees(Base):
    __tablename__="users"
    id = Column(Integer,primary_key=True,autoincrement=True)
    name = Column(String)
    role = Column(Enum(RoleEnum))
    company_name = Column(String)
    company_id = Column(Integer,ForeignKey("company.id"))
    mobile_number = Column(String,unique=True)
    email_id = Column(String,unique=True)
    passwords = Column(String)

class menus(Base):
    __tablename__="canteen_menu"
    id = Column(Integer,primary_key=True,autoincrement=True)
    snack_name = Column(String)
    snack_price = Column(Integer)

class order(Base):
    __tablename__="orders"
    id = Column(Integer,primary_key=True,autoincrement=True)
    snack_name = Column(String)
    snack_price = Column(Integer)
    company_id = Column(Integer,ForeignKey("company.id"))
    employee_id = Column(Integer,ForeignKey("users.id"))
    purchase_date = Column(TIMESTAMP, server_default=func.current_timestamp())

Base.metadata.create_all(bind=engine)




    