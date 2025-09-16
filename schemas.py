from pydantic import BaseModel

class LoginData(BaseModel):
    username: str
    password: str
    otp: str | None = None
class RegisterDataAdmin(BaseModel): 
    username: str
    password: str
    type:str 
class RegisterDataTutor(BaseModel):
    username: str
    password:str
    type:str
    name:str
    surname:str
class RegisterDataStudent(BaseModel):
    username: str
    password:str
    type:str
    name:str
    surname:str
    class_name:str
class PasswordChangeData(BaseModel):
    username: str
    new_password: str
class UpdateTutorData(BaseModel):
    username: str
    name:str | None = None
    surname:str | None = None
class UpdateStudentData(BaseModel):
    username: str
    name:str | None = None
    surname:str | None = None
    class_name:str | None = None
class ClassData(BaseModel):
    name:str
    year:str
class SubjectData(BaseModel):
    subject_name:str
    code:str
class ExamData(BaseModel):
    subject_code: str
    class_name: str
    type: str
    title: str
    date: str
    coefficient: int
    copies_number: int | None = None
    encrypted:int | None = 0
class UpdateExamData(BaseModel):
    subject_code: str | None = None 
    class_name: str | None = None
    type: str | None = None
    title: str | None = None
    date: str | None = None
    coefficient: int | None = None
    copies_number: int | None = None
    encrypted:int | None = None
class EncyptedStudentData(BaseModel):
    exam_id:int
    student_username:str
    student_encrypted_username:str



