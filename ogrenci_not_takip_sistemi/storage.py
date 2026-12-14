"""JSON ve CSV dosyaları için okuma/yazma işlemleri."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from models import Student, validate_student_fields


DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "data" / "students.json"
DEFAULT_CSV_PATH = Path(__file__).resolve().parent / "data" / "ornek_ogrenciler.csv"


def get_sample_students() -> list[Student]:
    """İlk çalıştırmada kullanılabilecek örnek öğrenci kayıtlarını döndürür."""
    return [
        Student("241501001", "Ayşe Yılmaz", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, 85.0, 92.0),
        Student("241501002", "Mehmet Demir", "Bilgisayar Mühendisliği", "Veri Yapıları", "Örgün Öğretim", True, 64.0, 72.0),
        Student("241501003", "Zeynep Kaya", "Yazılım Mühendisliği", "Görsel Programlama", "İkinci Öğretim", True, 90.0, 88.0),
        Student("241501004", "Can Öztürk", "Yazılım Mühendisliği", "Yazılım Mimarisi", "Örgün Öğretim", True, 42.0, 48.0),
        Student("241501005", "Elif Arslan", "Elektrik-Elektronik Müh.", "Mikroişlemciler", "Örgün Öğretim", False, 78.0, 81.0),
        Student("241501006", "Burak Şahin", "Yönetim Bilişim Sistemleri", "Veri Madenciliği", "İkinci Öğretim", True, 55.0, 62.0),
        Student("241501007", "Selin Aydın", "Bilgisayar Mühendisliği", "Yapay Zeka", "Örgün Öğretim", True, 94.0, 96.0),
        Student("241501008", "Emre Çelik", "Yönetim Bilişim Sistemleri", "Görsel Programlama", "Örgün Öğretim", True, 35.0, 50.0),
    ]


def save_students_json(file_path: Path | str, students: Iterable[Student]) -> Path:
    """Öğrenci listesini JSON dosyasına UTF-8 formatında kaydeder."""
    target = Path(file_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "count": 0,
            "students": [s.to_dict() for s in students],
        }
        payload["count"] = len(payload["students"])
        with target.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        raise ValueError(f"JSON dosyasına yazılamadı: {exc}") from exc
    return target


def load_students_json(file_path: Path | str) -> list[Student]:
    """JSON dosyasından öğrenci kayıtlarını okur ve doğrular."""
    target = Path(file_path)
    if not target.exists():
        raise ValueError(f"Dosya bulunamadı: {target}")

    try:
        with target.open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON dosya biçimi geçersiz: {exc}") from exc
    except OSError as exc:
        raise ValueError(f"JSON dosyası okunamadı: {exc}") from exc

    if isinstance(raw, dict):
        items = raw.get("students")
    elif isinstance(raw, list):
        items = raw
    else:
        raise ValueError("JSON içeriği beklenen formatta değil.")

    if not isinstance(items, list):
        raise ValueError("JSON içindeki 'students' alanı bir liste olmalıdır.")

    students: list[Student] = []
    for idx, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"{idx}. kayıt geçerli bir nesne değil.")
        students.append(Student.from_dict(item))
    return students


def export_students_csv(file_path: Path | str, students: Iterable[Student]) -> Path:
    """Öğrenci listesini Excel uyumlu UTF-8 BOM CSV dosyasına aktarır."""
    target = Path(file_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(
                [
                    "Öğrenci No",
                    "Ad Soyad",
                    "Bölüm",
                    "Ders",
                    "Öğrenim Türü",
                    "Devam Durumu",
                    "Vize",
                    "Final",
                    "Ortalama",
                    "Harf Notu",
                    "Durum",
                ]
            )
            for s in students:
                writer.writerow(
                    [
                        s.student_no,
                        s.full_name,
                        s.department,
                        s.course,
                        s.education_type,
                        "Var" if s.attendance_ok else "Yok",
                        f"{s.midterm:.2f}",
                        f"{s.final:.2f}",
                        f"{s.average:.2f}",
                        s.letter_grade,
                        s.status,
                    ]
                )
    except OSError as exc:
        raise ValueError(f"CSV dosyasına yazılamadı: {exc}") from exc
    return target


def import_students_csv(file_path: Path | str) -> list[Student]:
    """CSV dosyasından öğrenci kayıtlarını içe aktarır."""
    target = Path(file_path)
    if not target.exists():
        raise ValueError(f"CSV dosyası bulunamadı: {target}")

    try:
        with target.open("r", encoding="utf-8-sig", newline="") as f:
            sample = f.read(1024)
            f.seek(0)
            delimiter = ";" if ";" in sample else ","
            reader = csv.DictReader(f, delimiter=delimiter)
            if not reader.fieldnames:
                raise ValueError("CSV dosyası boş veya başlık satırı eksik.")

            students: list[Student] = []
            for idx, row in enumerate(reader, start=2):
                try:
                    attendance_text = (row.get("Devam Durumu") or "Var").strip().lower()
                    attendance_ok = attendance_text in {"var", "true", "1", "evet"}
                    student = validate_student_fields(
                        student_no=row.get("Öğrenci No", ""),
                        full_name=row.get("Ad Soyad", ""),
                        department=row.get("Bölüm", ""),
                        course=row.get("Ders", ""),
                        education_type=row.get("Öğrenim Türü", "Örgün Öğretim"),
                        attendance_ok=attendance_ok,
                        midterm_raw=row.get("Vize", ""),
                        final_raw=row.get("Final", ""),
                    )
                    students.append(student)
                except ValueError as exc:
                    raise ValueError(f"CSV {idx}. satır hatası: {exc}") from exc
    except OSError as exc:
        raise ValueError(f"CSV dosyası okunamadı: {exc}") from exc

    return students
