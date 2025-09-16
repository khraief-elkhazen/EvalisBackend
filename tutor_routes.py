from dependencies import get_db, get_current_user
from models import User, Tutor, Student, Class, Subject, tutor_class_subject, Exam,Correction,EncryptedStudent
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from logger_config import log_event
import os
from datetime import datetime
from config import STORAGE_DIR
from schemas import ExamData  # still used to rebuild the Pydantic model
from fastapi.responses import FileResponse as file_response
router = APIRouter()

@router.get("/classes/tutor")
def get_tutor_classes(db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à accéder aux classes", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    classes = tutor_user.tutor.classes
    result = [{"id": c.id, "name": c.name, "year": c.year} for c in classes]
    log_event(f"Classes récupérées pour le tuteur '{current_user['username']}'", level="info")
    return result
@router.get("/classes/subjects/tutor")
def get_tutor_classes_subjects(db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à accéder aux classes et matières", level="warning")
        raise HTTPException(403, "Non autorisé")
    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")
    associations = db.query(tutor_class_subject).filter(tutor_class_subject.c.tutor_id == tutor_user.tutor.id).all()
    result = []
    for assoc in associations:
        class_obj = db.query(Class).filter(Class.id == assoc.class_id).first()
        subject = db.query(Subject).filter(Subject.id == assoc.subject_id).first()
        if class_obj and subject:
            result.append({
                "class_id": class_obj.id,
                "class_name": class_obj.name,
                "subject_id": subject.id,
                "subject_name": subject.subject_name,
                "subject_code": subject.code
            })
    log_event(f"Associations classes-matières récupérées pour le tuteur '{current_user['username']}'", level="info")
    return result


@router.post("/exam")
async def create_exam(
    title: str = Form(...),
    date: str = Form(...),
    type: str = Form(...),
    coefficient: float = Form(...),
    class_name: str = Form(...),
    subject_code: str = Form(...),
    encrypted: int = Form(...),
    file: UploadFile = File(...),
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    # check if tutor
    print(current_user["type"])
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à créer un examen", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    class_obj = db.query(Class).filter(Class.name == class_name).first()
    if not class_obj:
        log_event(f"Classe '{class_name}' non trouvée", level="error")
        raise HTTPException(404, "Classe non trouvée")

    subject = db.query(Subject).filter(Subject.code == subject_code).first()
    if not subject:
        log_event(f"Matière avec le code '{subject_code}' non trouvée", level="error")
        raise HTTPException(404, "Matière non trouvée")

    # check association
    assoc = db.query(tutor_class_subject).filter(
        (tutor_class_subject.c.tutor_id == tutor_user.tutor.id) &
        (tutor_class_subject.c.class_id == class_obj.id) &
        (tutor_class_subject.c.subject_id == subject.id)
    ).first()

    if not assoc:
        log_event(f"Tuteur '{current_user['username']}' non associé à la matière '{subject_code}' et à la classe '{class_name}'", level="warning")
        raise HTTPException(403, "Non autorisé pour cette matière et cette classe")

    #check if exam with same title exists for this class and subject
    existing_exam = db.query(Exam).filter(
        (Exam.title == title) &
        (Exam.class_id == class_obj.id) &
        (Exam.subject_id == subject.id)&(Exam.type == type)
    ).first()
    if existing_exam:
        log_event(f"Examen avec le titre '{title}' existe déjà pour la matière '{subject_code}' et la classe '{class_name}'", level="warning")
        raise HTTPException(400, "Examen avec ce titre existe déjà pour cette matière et cette classe")
    # create exam
    exam = Exam(
        title=title,
        date=datetime.strptime(date, "%Y-%m-%d").date(),
        type=type,
        coefficient=coefficient,
        created_by_id =tutor_user.tutor.id,
        subject_id=subject.id,
        class_id=class_obj.id,
        encrypted=encrypted,
        copies_number=0
    )
    db.add(exam)
    db.commit()
    db.refresh(exam)
    try:
        # create directories
        base_dir = os.path.join(STORAGE_DIR, current_user["username"], class_name, subject_code, str(exam.id))
        os.makedirs(base_dir, exist_ok=True)
        filename = "exam_" + str(exam.id) + ".pdf"
        file_path = os.path.join(base_dir, filename)
         # create copies and corriges directories

        copies_dir = os.path.join(base_dir, "copies")
        corriges_dir = os.path.join(base_dir, "corriges")
        os.makedirs(copies_dir, exist_ok=True)
        os.makedirs(corriges_dir, exist_ok=True)

        # save file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        log_event(f"Fichier '{file.filename}' enregistré avec succès pour l'examen '{title}' à '{file_path}'", level="info")
    except Exception as e:
        log_event(f"Erreur lors de l'enregistrement du fichier '{file.filename}': {str(e)}", level="error")
        raise HTTPException(500, "Erreur lors de l'enregistrement du fichier")

    log_event(f"Examen '{title}' créé avec succès par le tuteur '{current_user['username']}' pour la matière '{subject_code}' et la classe '{class_name}'", level="info")
    return {"message": "Examen créé avec succès", "file_path": file_path}
@router.get("/exams")
def list_exams(db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à lister les examens", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exams = db.query(Exam).filter(Exam.created_by_id == tutor_user.tutor.id).all()
    result = []
    for exam in exams:
        class_obj = db.query(Class).filter(Class.id == exam.class_id).first()
        subject = db.query(Subject).filter(Subject.id == exam.subject_id).first()
        result.append({
            "id": exam.id,
            "title": exam.title,
            "date": exam.date,
            "type": exam.type,
            "coefficient": exam.coefficient,
            "class_name": class_obj.name if class_obj else "N/A",
            "subject_code": subject.code if subject else "N/A",
            "subject_name": subject.subject_name if subject else "N/A",
            "copies_number": exam.copies_number,
            "corrected": exam.corrected,
            "encrypted": exam.encrypted
        })
    log_event(f"Liste des examens récupérée pour le tuteur '{current_user['username']}'", level="info")
    return result
@router.delete("/exam/{exam_id}")
def delete_exam(exam_id: int, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à supprimer des examens", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")
    if exam.copies_number > 0:
        log_event(f"Impossible de supprimer l'examen avec l'ID '{exam_id}' car des copies ont été soumises", level="warning")
        raise HTTPException(400, "Impossible de supprimer un examen avec des copies soumises")
    # Delete associated files
    class_obj = db.query(Class).filter(Class.id == exam.class_id).first()
    subject = db.query(Subject).filter(Subject.id == exam.subject_id).first()
    if class_obj and subject:
        base_dir = os.path.join(STORAGE_DIR, current_user["username"], class_obj.name, subject.code, str(exam.id))
        if os.path.exists(base_dir):
            try:
                import shutil
                shutil.rmtree(base_dir)
                log_event(f"Répertoire '{base_dir}' supprimé avec succès", level="info")
            except Exception as e:
                log_event(f"Erreur lors de la suppression du répertoire '{base_dir}': {str(e)}", level="error")
                raise HTTPException(500, "Erreur lors de la suppression des fichiers associés")

    db.delete(exam)
    db.commit()
    log_event(f"Examen avec l'ID '{exam_id}' supprimé avec succès par le tuteur '{current_user['username']}'", level="info")
    return {"message": "Examen supprimé avec succès"}
@router.get("/exam/files/{exam_id}")
def get_exam_files(exam_id: int, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à accéder aux fichiers des examens", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")

    class_obj = db.query(Class).filter(Class.id == exam.class_id).first()
    subject = db.query(Subject).filter(Subject.id == exam.subject_id).first()
    if not class_obj or not subject:
        log_event(f"Classe ou matière associée à l'examen avec l'ID '{exam_id}' non trouvée", level="error")
        raise HTTPException(404, "Classe ou matière non trouvée")

    base_dir = os.path.join(STORAGE_DIR, current_user["username"], class_obj.name, subject.code, str(exam.id),"copies")
    if not os.path.exists(base_dir):
        log_event(f"Répertoire des fichiers pour l'examen avec l'ID '{exam_id}' non trouvé à '{base_dir}'", level="error")
        raise HTTPException(404, "Fichiers de l'examen non trouvés")
    files = os.listdir(base_dir)
    file_urls = [f"/exam/file/{exam_id}/{file_name}" for file_name in files]
    log_event(f"Fichiers de l'examen avec l'ID '{exam_id}' récupérés avec succès", level="info")
    return {"files": file_urls}
@router.get("/exam/file/{exam_id}/{file_name}")
def download_exam_file(exam_id: int, file_name: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à télécharger des fichiers d'examen", level="warning")
        raise HTTPException(403, "Non autorisé")

@router.get("/exam/filepath/{exam_id}/{student_encrypted_username}")
def download_exam_file_by_encrypted(exam_id: int, student_encrypted_username: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à télécharger le fichier d'examen", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")

    class_obj = db.query(Class).filter(Class.id == exam.class_id).first()
    subject = db.query(Subject).filter(Subject.id == exam.subject_id).first()
    if not class_obj or not subject:
        log_event(f"Classe ou matière associée à l'examen avec l'ID '{exam_id}' non trouvée", level="error")
        raise HTTPException(404, "Classe ou matière non trouvée")

    # Find the encrypted student for this exam
    encrypted_student = db.query(EncryptedStudent).filter(
        (EncryptedStudent.exam_id == exam_id) &
        (EncryptedStudent.student_encrypted_id == student_encrypted_username)
    ).first()
    if not encrypted_student:
        log_event(f"Étudiant chiffré non trouvé pour l'examen avec l'ID '{exam_id}' et l'identifiant chiffré '{student_encrypted_username}'", level="error")
        raise HTTPException(404, "Étudiant chiffré non trouvé pour cet examen")

    # Build the file path
    file_name = f"copie_{student_encrypted_username}.pdf"
    file_path = os.path.join(STORAGE_DIR, current_user["username"], class_obj.name, subject.code, str(exam.id), "copies", file_name)
    if not os.path.exists(file_path):
        log_event(f"Fichier de copie pour l'étudiant chiffré '{student_encrypted_username}' et l'examen '{exam_id}' non trouvé à '{file_path}'", level="error")
        raise HTTPException(404, "Fichier de copie non trouvé")

    log_event(f"Fichier de copie pour l'étudiant chiffré '{student_encrypted_username}' et l'examen '{exam_id}' téléchargé avec succès", level="info")
    return file_response(file_path, filename=file_name)
    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")

    class_obj = db.query(Class).filter(Class.id == exam.class_id).first()
    subject = db.query(Subject).filter(Subject.id == exam.subject_id).first()
    if not class_obj or not subject:
        log_event(f"Classe ou matière associée à l'examen avec l'ID '{exam_id}' non trouvée", level="error")
        raise HTTPException(404, "Classe ou matière non trouvée")

    file_path = os.path.join(STORAGE_DIR, current_user["username"], class_obj.name, subject.code, str(exam.id),"copies", file_name)
    if not os.path.exists(file_path):
        log_event(f"Fichier '{file_name}' pour l'examen avec l'ID '{exam_id}' non trouvé à '{file_path}'", level="error")
        raise HTTPException(404, "Fichier de l'examen non trouvé")

    log_event(f"Fichier '{file_name}' pour l'examen avec l'ID '{exam_id}' téléchargé avec succès", level="info")
    return file_response(file_path, filename=file_name)
@router.get("/corrections/tutor/{exam_id}")
def list_corrections(exam_id: int, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à lister les corrections", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")

    corrections = db.query(Correction).filter(Correction.exam_id == exam_id).all()
    result = []
    for correction in corrections:
        result.append({
            "correction_id": correction.id,
            "student_username": correction.student_encrypted_id,
            "note": correction.note,
            "remarks": correction.remarks,
            "date": correction.date,
            "file_path": correction.filepath
        })
    log_event(f"Liste des corrections récupérée pour l'examen avec l'ID '{exam_id}' par le tuteur '{current_user['username']}'", level="info")
    return result
@router.post("/correct/{exam_id}/{student_encrypted_username}")
async def add_or_update_correction(
    exam_id: int,
    student_encrypted_username: str,
    note: float = Form(...),
    remarks: str = Form(None),
    file: UploadFile = File(...),
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à ajouter ou mettre à jour des corrections", level="warning")
        raise HTTPException(403, "Non autorisé")

    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")

    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")

    encrypted_student = db.query(EncryptedStudent).filter(
        (EncryptedStudent.exam_id == exam_id) &
        (EncryptedStudent.student_encrypted_id == student_encrypted_username)
    ).first()
    if not encrypted_student:
        log_event(f"Étudiant chiffré avec le nom d'utilisateur '{student_encrypted_username}' non trouvé pour l'examen avec l'ID '{exam_id}'", level="warning")
        raise HTTPException(404, "Étudiant chiffré non trouvé pour cet examen")

    correction = db.query(Correction).filter(
        (Correction.exam_id == exam_id) &
        (Correction.student_encrypted_id == encrypted_student.student_encrypted_id)
    ).first()

    if not correction:
        log_event(f"Aucune correction trouvée pour l'étudiant chiffré '{student_encrypted_username}' et l'examen '{exam_id}'", level="warning")
        raise HTTPException(404, "Correction inexistante. Seule la mise à jour est autorisée.")
    # Update correction fields
    correction.note = note
    correction.remarks = remarks
    correction.date = datetime.utcnow()
    if not correction.tutor_id:
        exam.corrected += 1
    correction.tutor_id = tutor_user.tutor.id
    # Handle file update if provided
    if file:
        dir_path = os.path.join(STORAGE_DIR, tutor_user.username, exam.student_class.name, exam.subject.code, str(exam.id), "corriges")
        os.makedirs(dir_path, exist_ok=True)
        file_path = os.path.join(dir_path, f"correction_{str(student_encrypted_username)}.pdf")
        with open(file_path, "wb") as f:
            f.write(await file.read())
        correction.filepath = file_path

    db.commit()
    log_event(f"Correction mise à jour pour l'étudiant chiffré '{student_encrypted_username}' pour l'examen avec l'ID '{exam_id}'", level="info")
    return {"message": "Correction mise à jour avec succès."}
@router.get("/notes/tutor/{exam_id}")
def get_tutor_exam_notes(exam_id: int, db=Depends(get_db), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        log_event(f"Utilisateur '{current_user['username']}' non autorisé à accéder aux notes", level="warning")
        raise HTTPException(403, "Non autorisé")
    tutor_user = db.query(User).filter(User.username == current_user["username"]).first()
    if not tutor_user or not tutor_user.tutor:
        log_event(f"Tuteur pour l'utilisateur '{current_user['username']}' non trouvé", level="error")
        raise HTTPException(404, "Tuteur non trouvé")
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.created_by_id == tutor_user.tutor.id).first()
    if not exam:
        log_event(f"Examen avec l'ID '{exam_id}' non trouvé ou non créé par le tuteur '{current_user['username']}'", level="warning")
        raise HTTPException(404, "Examen non trouvé")
    if exam.type=="exam":
        log_event(f"Non Autorisé, examen principal", level="warning")
        raise HTTPException(404, "Non Autorisé")

    corrections = db.query(Correction).filter(Correction.exam_id == exam_id).all()
    notes = []
    for corr in corrections:
        encrypted_student = db.query(EncryptedStudent).filter(EncryptedStudent.student_encrypted_id == corr.student_encrypted_id).first()
        if not encrypted_student:
            continue
        student = db.query(Student).filter(Student.id == encrypted_student.student_id).first()
        if not student:
            continue
        notes.append({
            "student_name": student.name,
            "student_surname": student.surname,
            "student_username": student.user.username,
            "student_note": corr.note
        })
    return {"notes": notes}
@router.post("/log")
def log_message(message: str = Form(...), level: str = Form("info"), current_user=Depends(get_current_user)):
    if current_user["type"] != "tuteur":
        raise HTTPException(403, "Non autorisé")
    log_event(f"[Tuteur: {current_user['username']}] {message}", level=level)
    return {"message": "Log enregistré"}
