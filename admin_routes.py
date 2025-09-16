from dependencies import get_db, get_current_user
from models import User, Tutor, Student, Class,Subject, tutor_class_subject,Exam,EncryptedStudent,Correction
from auth import hash_password, generate_otp_secret
from schemas import RegisterDataAdmin, RegisterDataTutor, RegisterDataStudent, PasswordChangeData,UpdateTutorData,UpdateStudentData ,ClassData,SubjectData,ExamData,UpdateExamData,EncyptedStudentData
from fastapi import APIRouter ,Depends, HTTPException,File, UploadFile,Form
from logger_config import log_event
import os
from fastapi.responses import FileResponse 
from config import STORAGE_DIR
import shutil
router = APIRouter()


@router.post("/register/admin")
def register_user(data: RegisterDataAdmin, db=Depends(get_db),user = Depends(get_current_user) ):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de s'enregistrer sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can register users.")
    if not data.username or not data.password or not data.type:
        raise HTTPException(status_code=400, detail="Username, password, and type are required.")
    if len(data.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")
    if not data.type in ["etudiant", "tuteur", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid user type. Must be 'student', 'tutor', or 'admin'.")
    if not data.username.isalnum():
        raise HTTPException(status_code=400, detail="Username must be alphanumeric.")
    if len(data.username) < 3 or len(data.username) > 20:
        raise HTTPException(status_code=400, detail="Username must be between 3 and 20 characters long.")
    if not data.password.isalnum():
        raise HTTPException(status_code=400, detail="Password must be alphanumeric.")
    if not data.username[0].isalpha():
        raise HTTPException(status_code=400, detail="Username must start with a letter.")
    if len(data.password) > 100:
        raise HTTPException(status_code=400, detail="Password must not exceed 100 characters.")  
    log_event(f"Tentative d'enregistrement pour {data.username}")
    if db.query(User).filter(User.username == data.username).first():
        log_event(f"Échec d'enregistrement: nom d'utilisateur '{data.username}' déjà enregistré", level="warning")
        raise HTTPException(status_code=400, detail="Username already registered")
    otp_secret = generate_otp_secret()
    hashed_password = hash_password(data.password)
    new_user = User(username=data.username, hashed_password=hashed_password, secret_otp=otp_secret, type=data.type)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    log_event(f"Nouvel utilisateur '{data.username}' enregistré avec succès")
    return {"message": "User registered successfully", "otp_secret": otp_secret}
@router.post("/register/tutor")
def register_tutor(data: RegisterDataTutor, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de s'enregistrer sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can register users.")
    if not data.username or not data.password or not data.type:
        raise HTTPException(status_code=400, detail="Username, password, and type are required.")
    if len(data.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")
    if not data.type in [ "tuteur"]:
        raise HTTPException(status_code=400, detail="Invalid user type. Must be tutor.")
    if not data.username.isalnum():
        raise HTTPException(status_code=400, detail="Username must be alphanumeric.")
    if len(data.username) < 3 or len(data.username) > 50:
        raise HTTPException(status_code=400, detail="Username must be between 3 and 20 characters long.")
    if not data.password.isalnum():
        raise HTTPException(status_code=400, detail="Password must be alphanumeric.")
    if not data.username[0].isalpha():
        raise HTTPException(status_code=400, detail="Username must start with a letter.")
    if len(data.password) > 100:
        raise HTTPException(status_code=400, detail="Password must not exceed 100 characters.")  
    log_event(f"Tentative d'enregistrement pour {data.username}")
    if db.query(User).filter(User.username == data.username).first():
        log_event(f"Échec d'enregistrement: nom d'utilisateur '{data.username}' déjà enregistré", level="warning")
        raise HTTPException(status_code=400, detail="Username already registered")
    otp_secret = generate_otp_secret()
    hashed_password = hash_password(data.password)
    new_user = User(username=data.username, hashed_password=hashed_password, secret_otp=otp_secret, type=data.type)
    new_tutor = Tutor(name=data.name, surname=data.surname, user=new_user)
    db.add(new_user)
    db.add(new_tutor)
    db.commit()
    db.refresh(new_user)
    db.refresh(new_tutor)
    os.makedirs(os.path.join(STORAGE_DIR, data.username), exist_ok=True)
    log_event(f"Dossier de stockage créé pour l'utilisateur '{data.username}' à '{os.path.join(STORAGE_DIR, data.username)}'", level="info")
    log_event(f"Nouvel utilisateur '{data.username}' enregistré avec succès")
    return {"message": "User registered successfully", "otp_secret": otp_secret}
@router.post("/register/student")
def register_student(data: RegisterDataStudent, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de s'enregistrer sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can register users.")
    if not data.username or not data.password or not data.type:
        raise HTTPException(status_code=400, detail="Username, password, and type are required.")
    if len(data.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")
    if not data.type in ["etudiant", "tuteur", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid user type. Must be 'student', 'tutor', or 'admin'.")
    if not data.username.isalnum():
        raise HTTPException(status_code=400, detail="Username must be alphanumeric.")
    if len(data.username) < 3 or len(data.username) > 20:
        raise HTTPException(status_code=400, detail="Username must be between 3 and 20 characters long.")
    if not data.password.isalnum():
        raise HTTPException(status_code=400, detail="Password must be alphanumeric.")
    if not data.username[0].isalpha():
        raise HTTPException(status_code=400, detail="Username must start with a letter.")
    if len(data.password) > 100:
        raise HTTPException(status_code=400, detail="Password must not exceed 100 characters.")  
    log_event(f"Tentative d'enregistrement pour {data.username}")
    if db.query(User).filter(User.username == data.username).first():
        log_event(f"Échec d'enregistrement: nom d'utilisateur '{data.username}' déjà enregistré", level="warning")
        raise HTTPException(status_code=400, detail="Username already registered")
    new_student_class = db.query(Class).filter(Class.name==data.class_name).first()
    if not new_student_class:
        log_event("Échec d'enregistrement: Classe inexistante", level="warning")
        raise HTTPException(status_code=400,detail="Classe inexistante")
    otp_secret = generate_otp_secret()
    hashed_password = hash_password(data.password)
    new_user = User(username=data.username, hashed_password=hashed_password, secret_otp=otp_secret, type=data.type)
    print(new_student_class.name)

    new_student = Student(name=data.name, surname=data.surname, user=new_user, student_class=new_student_class)
    db.add(new_user)
    db.add(new_student)
    db.commit()
    db.refresh(new_user)
    db.refresh(new_student)
    log_event(f"Nouvel utilisateur '{data.username}' enregistré avec succès")
    return {"message": "User registered successfully", "otp_secret": otp_secret}
@router.put("/password")
def change_password(data: PasswordChangeData,db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de changer le mot de passe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can change passwords.")
    if not data.username or not data.new_password:
        raise HTTPException(status_code=400, detail="Username and new password are required.")
    if len(data.new_password) < 8:
        raise HTTPException(status_code=400, detail="New password must be at least 8 characters long.")
    if not data.new_password.isalnum():
        raise HTTPException(status_code=400, detail="New password must be alphanumeric.")
    if len(data.new_password) > 100:
        raise HTTPException(status_code=400, detail="New password must not exceed 100 characters.")
    log_event(f"Tentative de changement de mot de passe pour {data.username}")
    user_to_update = db.query(User).filter(User.username == data.username).first()
    if not user_to_update:
        log_event(f"Échec du changement de mot de passe: nom d'utilisateur '{data.username}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Username not found")
    hashed_password = hash_password(data.new_password)
    user_to_update.hashed_password = hashed_password
    db.commit()
    db.refresh(user_to_update)
    log_event(f"Mot de passe pour l'utilisateur '{data.username}' changé avec succès")
    return {"message": "Password changed successfully"}
@router.put("/users/tutor")
def update_tutor_info(data: UpdateTutorData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour les informations sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update tutor information.")
    if not data.username:
        raise HTTPException(status_code=400, detail="Username is required.")
    log_event(f"Tentative de mise à jour des informations pour {data.username}")
    tutor_user = db.query(User).filter(User.username == data.username, User.type == "tuteur").first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Échec de la mise à jour: nom d'utilisateur '{data.username}' non trouvé ou n'est pas un tuteur", level="warning")
        raise HTTPException(status_code=404, detail="Tutor username not found")
    if data.name:
        tutor_user.tutor.name = data.name
    if data.surname:
        tutor_user.tutor.surname = data.surname
    db.commit()
    db.refresh(tutor_user)
    log_event(f"Informations pour le tuteur '{data.username}' mises à jour avec succès")
    return {"message": "Tutor information updated successfully"}
@router.put("/users/student")
def update_student_info(data: UpdateStudentData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour les informations sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update student information.")
    if not data.username:
        raise HTTPException(status_code=400, detail="Username is required.")
    log_event(f"Tentative de mise à jour des informations pour {data.username}")
    student_user = db.query(User).filter(User.username == data.username, User.type == "etudiant").first()
    if not student_user or not student_user.student:
        log_event(f"Échec de la mise à jour: nom d'utilisateur '{data.username}' non trouvé ou n'est pas un étudiant", level="warning")
        raise HTTPException(status_code=404, detail="Student username not found")
    if data.name:
        student_user.student.name = data.name
    if data.surname:
        student_user.student.surname = data.surname
    if data.class_name:
        new_class = db.query(Class).filter(Class.name == data.class_name).first()
        if not new_class:
            log_event(f"Échec de la mise à jour: Classe '{data.class_name}' inexistante", level="warning")
            raise HTTPException(status_code=400, detail="Classe inexistante")
        student_user.student.student_class = new_class
    db.commit()
    db.refresh(student_user)
    log_event(f"Informations pour l'étudiant '{data.username}' mises à jour avec succès")
    return {"message": "Student information updated successfully"}
@router.get("/users")
def list_users(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les utilisateurs sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list users.")
    users = db.query(User).all()
    user_list = []
    for u in users:
        user_info = {
            "username": u.username,
            "type": u.type,
        }
        if u.type == "tuteur" and u.tutor:
            user_info.update({
                "name": u.tutor.name,
                "surname": u.tutor.surname,
            })
        elif u.type == "etudiant" and u.student:
            user_info.update({
                "name": u.student.name,
                "surname": u.student.surname,
                "class": u.student.student_class.name if u.student.student_class else None
            })
        user_list.append(user_info)
    log_event(f"Liste des utilisateurs récupérée avec succès par '{user.get('username')}'")
    return {"users": user_list}
@router.get("/tutors")
def list_tutors(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les tuteurs sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list tutors.")
    tutors = db.query(User).filter(User.type == "tuteur").all()
    tutor_list = []
    for t in tutors:
        if t.tutor:
            tutor_info = {
                "username": t.username,
                "name": t.tutor.name,
                "surname": t.tutor.surname,
            }
            tutor_list.append(tutor_info)
    log_event(f"Liste des tuteurs récupérée avec succès par '{user.get('username')}'")
    return {"tutors": tutor_list}
@router.post("/class")
def add_class(data: ClassData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté d'ajouter une classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can add classes.")
    if not data.name:
        raise HTTPException(status_code=400, detail="Class name is required.")
    if db.query(Class).filter(Class.name == data.name).first():
        log_event(f"Échec de l'ajout de la classe: La classe '{data.name}' existe déjà", level="warning")
        raise HTTPException(status_code=400, detail="Class already exists")
    if data.year.isdigit():  
        num = int(data.year)
        if not (2020 <= num <= 2100):
            raise HTTPException(status_code=400, detail="l'année doit etre un entier entre 2020 et 2100")
    else:
        raise HTTPException(status_code=400, detail="l'année doit etre un entier entre 2020 et 2100")
    new_class = Class(name=data.name, year=data.year)
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    log_event(f"Nouvelle classe '{data.name}' ajoutée avec succès")
    return {"message": "Class added successfully"}
@router.put("/class")
def update_class(classname:str, data: ClassData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour une classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update classes.")
    if not classname or not data.name:
        raise HTTPException(status_code=400, detail="Current and new class names are required.")
    log_event(f"Tentative de mise à jour de la classe '{classname}'")
    class_to_update = db.query(Class).filter(Class.name == classname).first()
    if not class_to_update:
        log_event(f"Échec de la mise à jour: Classe '{classname}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    if data.name != classname and db.query(Class).filter(Class.name == data.name).first():
        log_event(f"Échec de la mise à jour: La nouvelle classe '{data.name}' existe déjà", level="warning")
        raise HTTPException(status_code=400, detail="New class name already exists")
    if data.year.isdigit():  
        num = int(data.year)
        if not (2020 <= num <= 2100):
            raise HTTPException(status_code=400, detail="l'année doit etre un entier entre 2020 et 2100")
    else:
        raise HTTPException(status_code=400, detail="l'année doit etre un entier entre 2020 et 2100")
    class_to_update.name = data.name
    class_to_update.year = data.year
    db.commit()
    db.refresh(class_to_update)
    log_event(f"Classe '{classname}' mise à jour avec succès en '{data.name}'")
    return {"message": "Class updated successfully"}
@router.get("/classes")
def list_classes(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les classes sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list classes.")
    classes = db.query(Class).all()
    class_list = [{"name": c.name} for c in classes]
    log_event(f"Liste des classes récupérée avec succès par '{user.get('username')}'")
    return {"classes": class_list}
@router.get("/class/subjects/{class_name}")
def get_subjects_for_class(class_name: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer les matières d'une classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can retrieve class subjects.")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de la récupération: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    subjects = class_obj.subjects
    subject_list = [{"name": s.subject_name, "code": s.code} for s in subjects]
    return {"subjects": subject_list}
@router.post("/class/subject")  
def add_subject_class_tutor(tutor_username: str, class_name: str, subject_code: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté d'associer une matière, une classe et un tuteur sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can associate subject, class, and tutor.")
    if not tutor_username or not class_name or not subject_code:
        raise HTTPException(status_code=400, detail="Tutor username, class name, and subject code are required.")
    log_event(f"Tentative d'association de la matière '{subject_code}' et de la classe '{class_name}' au tuteur '{tutor_username}'")
    tutor_user = db.query(User).filter(User.username == tutor_username, User.type == "tuteur").first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Échec de l'association: nom d'utilisateur du tuteur '{tutor_username}' non trouvé ou n'est pas un tuteur", level="warning")
        raise HTTPException(status_code=404, detail="Tutor username not found")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de l'association: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    subject = db.query(Subject).filter(Subject.code == subject_code).first()
    if not subject:
        log_event(f"Échec de l'association: Matière '{subject_code}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Subject not found")
    association_exists = db.query(tutor_class_subject).filter(
        tutor_class_subject.c.tutor_id == tutor_user.tutor.id,
        tutor_class_subject.c.class_id == class_obj.id,
        tutor_class_subject.c.subject_id == subject.id
    ).first()
    if association_exists:
        log_event(f"Échec de l'association: Le tuteur '{tutor_username}' est déjà associé à la matière '{subject_code}' et à la classe '{class_name}'", level="warning")
        raise HTTPException(status_code=400, detail="Association already exists")
    ins = tutor_class_subject.insert().values(
        tutor_id=tutor_user.tutor.id,class_id=class_obj.id,subject_id=subject.id)
    db.execute(ins)
    db.commit()
    dir=os.path.join(STORAGE_DIR, tutor_user.username, class_name, subject_code)
    os.makedirs(dir, exist_ok=True)
    log_event(f"Dossier de stockage créé pour le tuteur '{tutor_username}' à '{dir}'", level="info")
    log_event(f"Tuteur '{tutor_username}' associé avec succès à la matière '{subject_code}' et à la classe '{class_name}'")
    return {"message": "Subject, class, and tutor associated successfully"}
@router.put("/class/subject")
def update_subject_class_tutor(old_tutor_username:str,new_tutor_username:str,class_name:str,subject_code:str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour une association matière, classe et tuteur sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update subject, class, and tutor associations.")
    if not old_tutor_username or not new_tutor_username or not class_name or not subject_code:
        raise HTTPException(status_code=400, detail="Old tutor username, new tutor username, class name, and subject code are required.")
    log_event(f"Tentative de mise à jour de l'association de la matière '{subject_code}' et de la classe '{class_name}' du tuteur '{old_tutor_username}' au tuteur '{new_tutor_username}'")
    old_tutor_user = db.query(User).filter(User.username == old_tutor_username, User.type == "tuteur").first()
    if not old_tutor_user or not old_tutor_user.tutor:
        log_event(f"Échec de la mise à jour: nom d'utilisateur du tuteur '{old_tutor_username}' non trouvé ou n'est pas un tuteur", level="warning")
        raise HTTPException(status_code=404, detail="Old tutor username not found")
    new_tutor_user = db.query(User).filter(User.username == new_tutor_username, User.type == "tuteur").first()
    if not new_tutor_user or not new_tutor_user.tutor:
        log_event(f"Échec de la mise à jour: nom d'utilisateur du tuteur '{new_tutor_username}' non trouvé ou n'est pas un tuteur", level="warning")
        raise HTTPException(status_code=404, detail="New tutor username not found")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de la mise à jour: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    subject = db.query(Subject).filter(Subject.code == subject_code).first()
    if not subject:
        log_event(f"Échec de la mise à jour: Matière '{subject_code}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Subject not found")
    association = db.query(tutor_class_subject).filter(
        tutor_class_subject.c.tutor_id == old_tutor_user.tutor.id, tutor_class_subject.c.class_id == class_obj.id,tutor_class_subject.c.subject_id == subject.id).first()
    if not association:
        log_event(f"Échec de la mise à jour: Aucune association trouvée pour le tuteur '{old_tutor_username}', la matière '{subject_code}' et la classe '{class_name}'", level="warning")
        raise HTTPException(status_code=404, detail="Association not found")
    association_exists = db.query(tutor_class_subject).filter(
        tutor_class_subject.c.tutor_id == new_tutor_user.tutor.id,tutor_class_subject.c.class_id == class_obj.id,tutor_class_subject.c.subject_id == subject.id).first()
    if association_exists:
        log_event(f"Échec de la mise à jour: Le tuteur '{new_tutor_username}' est déjà associé à la matière '{subject_code}' et à la classe '{class_name}'", level="warning")
        raise HTTPException(status_code=400, detail="New association already exists")
    upd = tutor_class_subject.update().where(
        (tutor_class_subject.c.tutor_id == old_tutor_user.tutor.id) &
        (tutor_class_subject.c.class_id == class_obj.id) &
        (tutor_class_subject.c.subject_id == subject.id)).values(tutor_id=new_tutor_user.tutor.id)
    db.execute(upd)
    db.commit()
        # Update owner of related exams
    exams = db.query(Exam).filter(
        Exam.class_id == class_obj.id,
        Exam.subject_id == subject.id,
        Exam.created_by_id == old_tutor_user.tutor.id
    ).all()
    for exam in exams:
        exam.created_by_id = new_tutor_user.tutor.id
    db.commit()
    old_dir=os.path.join(STORAGE_DIR, old_tutor_user.username, class_name, subject_code)
    new_dir=os.path.join(STORAGE_DIR, new_tutor_user.username, class_name, subject_code)
    if os.path.exists(old_dir):
        os.makedirs(os.path.dirname(new_dir), exist_ok=True)
        for filename in os.listdir(old_dir):
            src_file = os.path.join(old_dir, filename)
            dst_file = os.path.join(new_dir, filename)
            if os.path.exists(dst_file):
        # Optionally handle overwriting or skipping
                os.remove(dst_file)
            shutil.move(src_file, dst_file)
        os.rmdir(old_dir)
        log_event(f"Dossier de stockage déplacé de '{old_dir}' à '{new_dir}'", level="info")
    else:
        os.makedirs(new_dir, exist_ok=True)
        log_event(f"Dossier de stockage créé pour le tuteur '{new_tutor_username}' à '{new_dir}'", level="info")
    log_event(f"Association mise à jour avec succès du tuteur '{old_tutor_username}' au tuteur '{new_tutor_username}' pour la matière '{subject_code}' et la classe '{class_name}'")
    return {"message": "Subject, class, and tutor association updated successfully"}
@router.get("/class/students/{class_name}")
def get_students_for_class(class_name: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer les étudiants d'une classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can retrieve students for a class.")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de la récupération: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    students = db.query(Student).filter(Student.class_id == class_obj.id).all()
    student_list = [{"username":s.user.username  , "name": s.name, "surname": s.surname} for s in students]
    return {"students": student_list}
@router.get("/class/subjects/tutors/{class_name}")
def get_tutors_subjects_for_class(class_name: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer les matières et tuteurs d'une classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can retrieve tutors and subjects for a class.")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de la récupération: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    associations = db.query(tutor_class_subject).filter(tutor_class_subject.c.class_id == class_obj.id).all()
    result = []
    for assoc in associations:
        tutor = db.query(Tutor).filter(Tutor.id == assoc.tutor_id).first()
        subject = db.query(Subject).filter(Subject.id == assoc.subject_id).first()
        if tutor and subject:
            result.append({
                "tutor_username": tutor.user.username,
                "tutor_name": tutor.name,
                "tutor_surname": tutor.surname,
                "subject_name": subject.subject_name,
                "subject_code": subject.code
            })
    return {"tutors_subjects": result}
@router.post("/subject")
def add_subject(data: SubjectData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté d'ajouter une matière sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can add subjects.")
    if not data.subject_name or not data.code:
        raise HTTPException(status_code=400, detail="Subject name is required.")
    if db.query(Subject).filter(Subject.code == data.code).first():
        log_event(f"Échec de l'ajout de la matière: La matière '{data.code}' existe déjà", level="warning")
        raise HTTPException(status_code=400, detail="Subject already exists")
    new_subject = Subject(subject_name=data.subject_name, code=data.code)
    db.add(new_subject)
    db.commit()
    db.refresh(new_subject)
    log_event(f"Nouvelle matière '{data.subject_name}' ajoutée avec succès")
    return {"message": "Subject added successfully"}
@router.put("/subject")
def update_subject(subjectcode:str, data: SubjectData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour une matière sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update subjects.")
    if not subjectcode or not data.subject_name or not data.code:
        raise HTTPException(status_code=400, detail="Current and new subject names are required.")
    log_event(f"Tentative de mise à jour de la matière '{subjectcode}'")
    subject_to_update = db.query(Subject).filter(Subject.code == subjectcode).first()
    if not subject_to_update:
        log_event(f"Échec de la mise à jour: Matière '{subjectcode}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Subject not found")
    if data.code != subjectcode and db.query(Subject).filter(Subject.code == data.code).first():
        log_event(f"Échec de la mise à jour: La nouvelle matière '{data.code}' existe déjà", level="warning")
        raise HTTPException(status_code=400, detail="New subject code already exists")
    subject_to_update.subject_name = data.subject_name
    subject_to_update.code = data.code
    db.commit()
    db.refresh(subject_to_update)
    log_event(f"Matière '{subjectcode}' mise à jour avec succès en '{data.subject_name}'")
    return {"message": "Subject updated successfully"}
@router.get("/subjects")
def list_subjects(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les matières sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list subjects.")
    subjects = db.query(Subject).all()
    subject_list = [{"name": s.subject_name, "code": s.code} for s in subjects]
    log_event(f"Liste des matières récupérée avec succès par '{user.get('username')}'")
    return {"subjects": subject_list}
@router.get("/exams/all")
def list_all_exams(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister tous les examens sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list all exams.")
    exams = db.query(Exam).all()
    exam_list = []
    tutors = {tutor.id: tutor.user.username for tutor in db.query(Tutor).all()}
    for exam in exams:
        tutor_username = tutors.get(exam.created_by_id, "Unknown")
        exam_info = {
            "id": exam.id,
            "title": exam.title,
            "type": exam.type,
            "subject_code": exam.subject.code if exam.subject else None,
            "class_name": exam.student_class.name if exam.student_class else None,
            "date_created": exam.date,
            "coefficient": exam.coefficient,
            "copies_number": exam.copies_number,
            "corrected": exam.corrected,
            "encrypted": exam.encrypted,
            "tutor_username": tutor_username
        }
        exam_list.append(exam_info)
    log_event(f"Liste de tous les examens récupérée avec succès par '{user.get('username')}'")
    return {"exams": exam_list}
@router.get("/exams/tutor/{tutor_username}")
def list_exams(tutor_username: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les examens sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list exams.")
    tutor_user = db.query(User).filter(User.username == tutor_username, User.type == "tuteur").first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Échec de la récupération des examens: nom d'utilisateur du tuteur '{tutor_username}' non trouvé ou n'est pas un tuteur", level="warning")
        raise HTTPException(status_code=404, detail="Tutor username not found")
    exams = db.query(Exam).filter(Exam.created_by_id == tutor_user.tutor.id).all()
    exam_list = []
    for exam in exams:
        exam_info = {
            "id": exam.id,
            "title": exam.title,
            "type": exam.type,
            "subject_code": exam.subject.code if exam.subject else None,
            "class_name": exam.student_class.name if exam.student_class else None,
            "date_created": exam.date,
            "coefficient": exam.coefficient,
            "copies_number": exam.copies_number,
            "corrected": exam.corrected,
            "encrypted": exam.encrypted}
        exam_list.append(exam_info)
    log_event(f"Liste des examens pour le tuteur '{tutor_username}' récupérée avec succès par '{user.get('username')}'")
    return {"exams": exam_list}
@router.get("/exams/class/{class_name}")
def list_exams_by_class(class_name: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les examens par classe sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list exams by class.")
    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Échec de la récupération des examens: Classe '{class_name}' inexistante", level="warning")
        raise HTTPException(status_code=404, detail="Class not found")
    exams = db.query(Exam).filter(Exam.class_id == class_obj.id).all()
    exam_list = []
    for exam in exams:
        exam_info = {
            "id": exam.id,
            "title": exam.title,
            "type": exam.type,
            "subject_code": exam.subject.code if exam.subject else None,
            "class_name": exam.student_class.name if exam.student_class else None,
            "date_created": exam.date,
            "coefficient": exam.coefficient,
            "copies_number": exam.copies_number,
            "corrected": exam.corrected,
            "encrypted": exam.encrypted}
        exam_list.append(exam_info)
    log_event(f"Liste des examens pour la classe '{class_name}' récupérée avec succès par '{user.get('username')}'")
    return {"exams": exam_list}

@router.get("/exam/download/{exam_id}")
def download_exam_file(exam_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de télécharger un examen sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can download exam files.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec du téléchargement: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    tutor=db.query(Tutor).filter(Tutor.id==exam.created_by_id).first()
    tutor_username=tutor.user.username
    file_path=os.path.join(STORAGE_DIR, tutor_username, exam.student_class.name, exam.subject.code,str(exam.id) ,f"exam_{str(exam.id)}.pdf")
    if not os.path.exists(file_path):
        log_event(f"Échec du téléchargement: Fichier d'examen introuvable à '{file_path}'", level="warning")
        raise HTTPException(status_code=404, detail="Exam file not found")
    log_event(f"Fichier d'examen avec l'ID '{exam_id}' téléchargé avec succès par '{user.get('username')}'")
    log_event(f"UPDATE exam {exam_id} -> saving file at {file_path}")

    return FileResponse(
    path=file_path,
    filename=os.path.basename(file_path),
    media_type="application/pdf",
    headers={
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0",
        "Content-Disposition": f"attachment; filename={os.path.basename(file_path)}"
    }
)
@router.put("/exam/{exam_id}")
async def update_exam(
    exam_id: int,
    file: UploadFile = File(None),
    title: str = None,
    type: str = None,
    coefficient: int = None,
    encrypted: int = None,
    db=Depends(get_db),
    user=Depends(get_current_user)
):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de mettre à jour un examen sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can update exams.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec de la mise à jour: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    if title:
        exam.title = title
    if type:
        exam.type = type
    if coefficient is not None:
        if coefficient < 1 or coefficient > 10:
            raise HTTPException(status_code=400, detail="Coefficient must be between 1 and 10.")
        exam.coefficient = coefficient
    if encrypted is not None:
        exam.encrypted = encrypted
    if file:
        if file.content_type != "application/pdf":
            log_event(f"Échec de la mise à jour: Type de fichier non valide '{file.content_type}' pour l'examen avec l'ID '{exam_id}'", level="warning")
            raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are allowed.")
        tutor = db.query(Tutor).filter(Tutor.id == exam.created_by_id).first()
        tutor_username = tutor.user.username
        dir_path = os.path.join(STORAGE_DIR, tutor_username, exam.student_class.name, exam.subject.code, str(exam.id))
        os.makedirs(dir_path, exist_ok=True)
        file_path = os.path.join(dir_path, f"exam_{str(exam.id)}.pdf")
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        log_event(f"Fichier d'examen avec l'ID '{exam_id}' mis à jour avec succès par '{user.get('username')}'")
        log_event(f"UPDATE exam {exam_id} -> saving file at {file_path}")
    db.commit()
    db.refresh(exam)
    log_event(f"Examen avec l'ID '{exam_id}' mis à jour avec succès par '{user.get('username')}'")
    return {"message": "Exam updated successfully"}
@router.post("/encrypt/exam/student")
def encrypt_student(data: EncyptedStudentData, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté d'ajouter un étudiant chiffré sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can add encrypted students.")
    if not data.exam_id or not data.student_username or not data.student_encrypted_username:
        raise HTTPException(status_code=400, detail="Exam ID, student username and student encrypted username are required.")
    log_event(f"Tentative d'ajout de l'étudiant chiffré '{data.student_encrypted_username}' pour l'examen avec l'ID '{data.exam_id}' et le nom d'utilisateur '{data.student_username}'")
    exam = db.query(Exam).filter(Exam.id == data.exam_id).first()
    if not exam:
        log_event(f"Échec de l'ajout: Examen avec l'ID '{data.exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    student_user = db.query(User).filter(User.username == data.student_username, User.type == "etudiant").first()
    if not student_user or not student_user.student:
        log_event(f"Échec de l'ajout: nom d'utilisateur de l'étudiant '{data.student_username}' non trouvé ou n'est pas un étudiant", level="warning")
        raise HTTPException(status_code=404, detail="Student username not found")
    existing_entry = db.query(EncryptedStudent).filter(
        EncryptedStudent.exam_id == data.exam_id,
        EncryptedStudent.student_id == student_user.student.id
    ).first()
    if existing_entry:
        log_event(f"Échec de l'ajout: L'étudiant '{data.student_username}' est déjà chiffré pour l'examen avec l'ID '{data.exam_id}'", level="warning")
        raise HTTPException(status_code=400, detail="Encrypted student entry already exists for this exam and student,encrypted_id = " + existing_entry.student_encrypted_id)
    
    new_encrypted_student = EncryptedStudent(
        exam_id=data.exam_id,
        student_id=student_user.student.id,
        student_encrypted_id=data.student_encrypted_username
    )
    db.add(new_encrypted_student)
    db.commit()
    db.refresh(new_encrypted_student)
    log_event(f"Étudiant chiffré '{data.student_encrypted_username}' ajouté avec succès pour l'examen avec l'ID '{data.exam_id}' et le nom d'utilisateur '{data.student_username}'")
    return {"message": "Encrypted student added successfully"}
@router.get("/decrypt/{exam_id}/{student_encrypted_username}")
def get_decrypted_student(exam_id: int, student_encrypted_username: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer un étudiant déchiffré sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can retrieve decrypted students.")
    log_event(f"Tentative de récupération de l'étudiant déchiffré pour l'examen avec l'ID '{exam_id}' et l'étudiant chiffré '{student_encrypted_username}'")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec de la récupération: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    encrypted_student = db.query(EncryptedStudent).filter(
        EncryptedStudent.exam_id == exam_id,
        EncryptedStudent.student_encrypted_id == student_encrypted_username
    ).first()
    if not encrypted_student:
        log_event(f"Échec de la récupération: Étudiant chiffré '{student_encrypted_username}' non trouvé pour l'examen avec l'ID '{exam_id}'", level="warning")
        raise HTTPException(status_code=404, detail="Encrypted student not found for this exam")
    student = db.query(Student).filter(Student.id == encrypted_student.student_id).first()
    if not student:
        log_event(f"Échec de la récupération: Étudiant avec l'ID '{encrypted_student.student_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Student not found")
    log_event(f"Étudiant déchiffré récupéré avec succès pour l'examen avec l'ID '{exam_id}' et l'étudiant chiffré '{student_encrypted_username}'")
    return {
        "student_name": student.name,
        "student_surname": student.surname,
        "student_username": student.user.username
    }
@router.get("/encrypted_students/{exam_id}")
def get_all_encrypted_students(exam_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer tous les étudiants chiffrés sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can retrieve all encrypted students.")
    log_event(f"Tentative de récupération de tous les étudiants chiffrés pour l'examen avec l'ID '{exam_id}'")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec de la récupération: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    encrypted_students = db.query(EncryptedStudent).filter(EncryptedStudent.exam_id == exam_id).all()
    result = []
    for enc_student in encrypted_students:
        student = db.query(Student).filter(Student.id == enc_student.student_id).first()
        if student:
            result.append({
                "student_name": student.name,
                "student_surname": student.surname,
                "student_username": student.user.username,
                "student_encrypted_id": enc_student.student_encrypted_id
            })
    log_event(f"Tous les étudiants chiffrés pour l'examen avec l'ID '{exam_id}' récupérés avec succès")
    return {"encrypted_students": result}
@router.post("/correction/{exam_id}/{student_encrypted_username}")
def add_correction(exam_id: int, student_encrypted_username:str,file:UploadFile = File(...), db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté d'ajouter une correction sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can add corrections.")
    log_event(f"Tentative d'ajout de la correction pour l'examen avec l'ID '{exam_id}' et l'étudiant chiffré '{student_encrypted_username}'")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec de l'ajout: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    encrypted_student = db.query(EncryptedStudent).filter(
        EncryptedStudent.exam_id == exam_id,
        EncryptedStudent.student_encrypted_id == student_encrypted_username
    ).first()
    if not encrypted_student:
        log_event(f"Échec de l'ajout: Étudiant chiffré '{student_encrypted_username}' non trouvé pour l'examen avec l'ID '{exam_id}'", level="warning")
        raise HTTPException(status_code=404, detail="Encrypted student not found for this exam")
    if file.content_type != "application/pdf":
        log_event(f"Échec de l'ajout: Type de fichier non valide '{file.content_type}' pour la correction de l'examen avec l'ID '{exam_id}'", level="warning")
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are allowed.")
    tutor=db.query(Tutor).filter(Tutor.id==exam.created_by_id).first()
    # Check if the correction already exists
    correction = db.query(Correction).filter(
        Correction.exam_id == exam.id,
        Correction.student_encrypted_id == student_encrypted_username
    ).first()

    if not correction:
        # Create a new correction record if it doesn't exist
        correction = Correction(exam_id=exam.id, student_encrypted_id=student_encrypted_username, filepath="No")
        db.add(correction)
        db.commit()
        db.refresh(correction)
        exam.copies_number += 1
    dir_path = os.path.join(STORAGE_DIR, tutor.user.username, exam.student_class.name, exam.subject.code, str(exam.id), "copies")
    os.makedirs(dir_path, exist_ok=True)
    file_path = os.path.join(dir_path, f"copie_{str(student_encrypted_username)}.pdf")

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    db.commit()
    return {"message": "Correction added or updated successfully", "file_path": file_path}
@router.get("/otp/{username}")
def get_secret_otp(username: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer le secret OTP sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can get OTP secrets.")
    user_obj = db.query(User).filter(User.username == username).first()
    if not user_obj:
        log_event(f"Échec de la récupération: nom d'utilisateur '{username}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Username not found")
    if not user_obj.secret_otp:
        log_event(f"Échec de la récupération: Aucun secret OTP trouvé pour l'utilisateur '{username}'", level="warning")
        raise HTTPException(status_code=404, detail="No OTP secret found for this user")
    log_event(f"Secret OTP pour l'utilisateur '{username}' récupéré avec succès par '{user.get('username')}'")
    return {"username": username, "otp_secret": user_obj.secret_otp}
@router.get("/notes/{exam_id}")
def get_exam_notes(exam_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer les notes sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can get notes.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec de la récupération: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    # Uncomment the following to enforce all copies must be corrected
    # if exam.copies_number != exam.corrected:
    #     raise HTTPException(status_code=400, detail="Not all copies are corrected yet.")
    corrections = db.query(Correction).filter(Correction.exam_id == exam_id).all()
    notes = []
    for corr in corrections:
        encrypted_student = db.query(EncryptedStudent).filter(EncryptedStudent.student_encrypted_id == corr.student_encrypted_id).first()
        if not encrypted_student:
            print("not studentencr")
            continue
        student = db.query(Student).filter(Student.id == encrypted_student.student_id).first()
        if not student:
            print("not student")
            continue
        notes.append({
            "student_name": student.name,
            "student_surname": student.surname,
            "student_username": student.user.username,
            "student_note": corr.note
        })
    return {"notes": notes}
@router.get("/logs")
def list_log_files(db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les fichiers logs sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list log files.")
    logs_dir = os.path.join(STORAGE_DIR, "logs")
    if not os.path.exists(logs_dir):
        return {"logs": []}
    log_files = [f for f in os.listdir(logs_dir) if os.path.isfile(os.path.join(logs_dir, f))]
    return {"logs": log_files}
@router.get("/log/{log_filename}")
def get_log_file(log_filename: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de télécharger un fichier log sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can download log files.")
    logs_dir = os.path.join(STORAGE_DIR, "logs")
    file_path = os.path.join(logs_dir, log_filename)
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Log file not found")
    return FileResponse(
        path=file_path,
        filename=log_filename,
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "Content-Disposition": f"attachment; filename={log_filename}"
        }
    )
@router.get("/correction/download/{exam_id}/{student_encrypted_username}")
def download_correction_file(exam_id: int, student_encrypted_username: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de télécharger une correction sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can download correction files.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Échec du téléchargement: Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    encrypted_student = db.query(EncryptedStudent).filter(
        EncryptedStudent.exam_id == exam_id,
        EncryptedStudent.student_encrypted_id == student_encrypted_username
    ).first()
    if not encrypted_student:
        log_event(f"Échec du téléchargement: Étudiant chiffré '{student_encrypted_username}' non trouvé pour l'examen avec l'ID '{exam_id}'", level="warning")
        raise HTTPException(status_code=404, detail="Encrypted student not found for this exam")
    tutor=db.query(Tutor).filter(Tutor.id==exam.created_by_id).first()
    tutor_username=tutor.user.username
    file_path=os.path.join(STORAGE_DIR, tutor_username, exam.student_class.name, exam.subject.code,str(exam.id) ,"corriges",f"correction_{str(student_encrypted_username)}.pdf")
    if not os.path.exists(file_path):
        log_event(f"Échec du téléchargement: Fichier de correction introuvable à '{file_path}'", level="warning")
        raise HTTPException(status_code=404, detail="Correction file not found")
    log_event(f"Fichier de correction pour l'examen avec l'ID '{exam_id}' et l'étudiant chiffré '{student_encrypted_username}' téléchargé avec succès par '{user.get('username')}'")
    return FileResponse(
    path=file_path,
    filename=os.path.basename(file_path),
    media_type="application/pdf",
    headers={
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0",
        "Content-Disposition": f"attachment; filename={os.path.basename(file_path)}"
    }
)
@router.get("/exam/{exam_id}/encrypted_students_count")
def get_encrypted_students_count(exam_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de récupérer le nombre d'étudiants chiffrés sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can access this information.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    count = db.query(EncryptedStudent).filter(EncryptedStudent.exam_id == exam_id).count()
    return {"exam_id": exam_id, "encrypted_students_count": count}



@router.get("/exam/{exam_id}/files")
def list_exam_files(exam_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de lister les fichiers d'un examen sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can list exam files.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    tutor = db.query(Tutor).filter(Tutor.id == exam.created_by_id).first()
    tutor_username = tutor.user.username
    exam_dir = os.path.join(STORAGE_DIR, tutor_username, exam.student_class.name, exam.subject.code, str(exam.id))
    if not os.path.exists(exam_dir):
        return {"files": []}
    files = []
    for root, _, filenames in os.walk(exam_dir):
        for filename in filenames:
            files.append(os.path.relpath(os.path.join(root, filename), exam_dir))
    return {"files": files}

@router.get("/exam/{exam_id}/file")
def download_exam_file_by_name(exam_id: int, filename: str, db=Depends(get_db), user=Depends(get_current_user)):
    if user.get("type") != "admin":
        log_event(f"Accès refusé: L'utilisateur '{user.get('username')}' a tenté de télécharger un fichier d'examen sans privilèges d'administrateur", level="warning")
        raise HTTPException(status_code=403, detail="Forbidden: Only administrators can download exam files.")
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé", level="warning")
        raise HTTPException(status_code=404, detail="Exam not found")
    tutor = db.query(Tutor).filter(Tutor.id == exam.created_by_id).first()
    tutor_username = tutor.user.username
    exam_dir = os.path.join(STORAGE_DIR, tutor_username, exam.student_class.name, exam.subject.code, str(exam.id))
    file_path = os.path.join(exam_dir, filename)
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )