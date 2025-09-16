# --- Imports ---
from config import DATABASE_URL
from sqlalchemy import (
    create_engine, Column, Integer, String, DateTime, ForeignKey,
    Enum, Table, UniqueConstraint, Double
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime
import enum

# --- Database Config ---
engine = create_engine(DATABASE_URL, echo=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


# --- Enums ---
class UserType(enum.Enum):
    admin = "admin"
    tuteur = "tuteur"
    etudiant = "etudiant"


class ExamType(enum.Enum):
    exam = "Exam"
    ds = "DS"
    tp = "TP"
    EXAM="exam"

# --- Many-to-Many association table ---
tutor_class_subject = Table(
    "tutor_class_subject",
    Base.metadata,
    Column("tutor_id", ForeignKey("tutors.id"), primary_key=True),
    Column("class_id", ForeignKey("classes.id"), primary_key=True),
    Column("subject_id", ForeignKey("subjects.id"), primary_key=True),
    UniqueConstraint("tutor_id", "class_id", "subject_id", name="uq_tutor_class_subject")
)


# --- Models ---
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    secret_otp = Column(String, nullable=True)
    type = Column(Enum(UserType), nullable=False)
    creation_date = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="user", uselist=False)
    tutor = relationship("Tutor", back_populates="user", uselist=False)


class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id"))

    user = relationship("User", back_populates="student")
    student_class = relationship("Class", back_populates="students")
    encrypted_ids = relationship("EncryptedStudent", back_populates="student")


class Tutor(Base):
    __tablename__ = "tutors"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)

    user = relationship("User", back_populates="tutor")
    corrections = relationship("Correction", back_populates="tutor")
    created_exams = relationship("Exam", back_populates="creator")

    # Many-to-many with Class and Subject
    classes = relationship("Class", secondary=tutor_class_subject, back_populates="tutors")
    subjects = relationship("Subject", secondary=tutor_class_subject, back_populates="tutors")


class Subject(Base):
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True)
    subject_name = Column(String, nullable=False)
    code = Column(String, unique=True, nullable=False)

    exams = relationship("Exam", back_populates="subject")

    # Many-to-many with Tutor and Class
    tutors = relationship("Tutor", secondary=tutor_class_subject, back_populates="subjects")
    classes = relationship("Class", secondary=tutor_class_subject, back_populates="subjects")


class Class(Base):
    __tablename__ = "classes"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    year = Column(Integer, nullable=False)

    students = relationship("Student", back_populates="student_class")
    exams = relationship("Exam", back_populates="student_class")

    # Many-to-many with Tutor and Subject
    tutors = relationship("Tutor", secondary=tutor_class_subject, back_populates="classes")
    subjects = relationship("Subject", secondary=tutor_class_subject, back_populates="classes")


class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    class_id = Column(Integer, ForeignKey("classes.id"))
    created_by_id = Column(Integer, ForeignKey("tutors.id"))
    
    type = Column(Enum(ExamType), nullable=False)
    title = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)
    coefficient = Column(Integer, nullable=False)
    copies_number = Column(Integer, nullable=True)
    corrected = Column(Integer, default=0)
    encrypted = Column(Integer, default=0)


    subject = relationship("Subject", back_populates="exams")
    student_class = relationship("Class", back_populates="exams")
    creator = relationship("Tutor", back_populates="created_exams")

    corrections = relationship("Correction", back_populates="exam")
    encrypted_students = relationship("EncryptedStudent", back_populates="exam")


class EncryptedStudent(Base):
    __tablename__ = "encrypted_students"
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_id = Column(Integer, ForeignKey("exams.id"))
    student_encrypted_id = Column(String, nullable=False)

    student = relationship("Student", back_populates="encrypted_ids")
    exam = relationship("Exam", back_populates="encrypted_students")
    corrections = relationship("Correction", back_populates="student")

    __table_args__ = (
        UniqueConstraint("student_id", "exam_id", name="uq_student_exam"),
    )


class Correction(Base):
    __tablename__ = "corrections"
    
    id = Column(Integer, primary_key=True)
    student_encrypted_id = Column(Integer, ForeignKey("encrypted_students.id"))
    exam_id = Column(Integer, ForeignKey("exams.id"))
    tutor_id = Column(Integer, ForeignKey("tutors.id"))
    date = Column(DateTime, default=datetime.utcnow)
    note = Column(Double, nullable=False, default=0.0)
    remarks = Column(String, nullable=True)
    filepath = Column(String, nullable=True)

    exam = relationship("Exam", back_populates="corrections")
    tutor = relationship("Tutor", back_populates="corrections")
    student = relationship("EncryptedStudent", back_populates="corrections")


# --- Init DB ---
def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("✅ Database created successfully!")
