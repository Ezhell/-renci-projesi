"""Veri modelleri, doğrulama kuralları ve ortak veri deposu (Repository)."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Callable, Optional


DEPARTMENTS: dict[str, list[str]] = {
    "Bilgisayar Mühendisliği": [
        "Görsel Programlama",
        "Veri Yapıları",
        "Algoritma Analizi",
        "Veritabanı Sistemleri",
        "Yapay Zeka",
    ],
    "Yazılım Mühendisliği": [
        "Görsel Programlama",
        "Nesne Yönelimli Programlama",
        "Yazılım Mimarisi",
        "Web Programlama",
        "Yazılım Doğrulama ve Test",
    ],
    "Elektrik-Elektronik Müh.": [
        "Devre Analizi",
        "Sayısal Tasarım",
        "Mikroişlemciler",
        "Sinyaller ve Sistemler",
        "Kontrol Sistemleri",
    ],
    "Yönetim Bilişim Sistemleri": [
        "Görsel Programlama",
        "İşletme Bilişim Sistemleri",
        "Veri Madenciliği",
        "Bilişim Proje Yönetimi",
        "Kurumsal Kaynak Planlama",
    ],
}

EDUCATION_TYPES: tuple[str, ...] = ("Örgün Öğretim", "İkinci Öğretim")


def parse_grade(raw_value: str, field_name: str) -> float:
    """Metin olarak girilen notu doğrular ve 0-100 aralığında float döndürür."""
    cleaned = raw_value.strip().replace(",", ".")
    if not cleaned:
        raise ValueError(f"{field_name} alanı boş bırakılamaz.")
    try:
        value = float(cleaned)
    except ValueError as exc:
        raise ValueError(f"{field_name} sayısal bir değer olmalıdır (örn: 75 veya 75.5).") from exc

    if value < 0 or value > 100:
        raise ValueError(f"{field_name} 0 ile 100 arasında olmalıdır (girilen: {value}).")
    return round(value, 2)


def validate_student_fields(
    student_no: str,
    full_name: str,
    department: str,
    course: str,
    education_type: str,
    attendance_ok: bool,
    midterm_raw: str,
    final_raw: str,
) -> "Student":
    """Form alanlarını doğrular; geçerliyse Student nesnesi döndürür, değilse ValueError fırlatır."""
    no_clean = student_no.strip()
    name_clean = " ".join(full_name.strip().split())
    dept_clean = department.strip()
    course_clean = course.strip()
    edu_clean = education_type.strip()

    if not no_clean:
        raise ValueError("Öğrenci numarası boş bırakılamaz.")
    if not no_clean.isdigit() or not (5 <= len(no_clean) <= 15):
        raise ValueError("Öğrenci numarası 5 ile 15 basamak arasında yalnızca rakamlardan oluşmalıdır.")

    if not name_clean:
        raise ValueError("Ad Soyad alanı boş bırakılamaz.")
    if len(name_clean) < 3:
        raise ValueError("Ad Soyad en az 3 karakter olmalıdır.")
    if any(ch.isdigit() for ch in name_clean):
        raise ValueError("Ad Soyad alanında rakam bulunamaz.")

    if not dept_clean or dept_clean not in DEPARTMENTS:
        raise ValueError("Lütfen geçerli bir bölüm seçiniz.")

    if not course_clean:
        raise ValueError("Lütfen bir ders seçiniz.")

    if edu_clean not in EDUCATION_TYPES:
        raise ValueError("Lütfen geçerli bir öğrenim türü seçiniz.")

    midterm = parse_grade(midterm_raw, "Vize notu")
    final = parse_grade(final_raw, "Final notu")

    return Student(
        student_no=no_clean,
        full_name=name_clean,
        department=dept_clean,
        course=course_clean,
        education_type=edu_clean,
        attendance_ok=bool(attendance_ok),
        midterm=midterm,
        final=final,
    )


@dataclass
class Student:
    """Bir öğrencinin ders ve not kaydını temsil eder."""

    student_no: str
    full_name: str
    department: str
    course: str
    education_type: str
    attendance_ok: bool
    midterm: float
    final: float

    @property
    def average(self) -> float:
        """Vize %40 + Final %60 ağırlıklı ortalamayı döndürür."""
        return round(self.midterm * 0.4 + self.final * 0.6, 2)

    @property
    def letter_grade(self) -> str:
        """Ortalamaya ve devam durumuna göre harf notunu hesaplar."""
        if not self.attendance_ok:
            return "DZ"
        avg = self.average
        if avg >= 90:
            return "AA"
        if avg >= 85:
            return "BA"
        if avg >= 80:
            return "BB"
        if avg >= 70:
            return "CB"
        if avg >= 60:
            return "CC"
        if avg >= 50:
            return "DC"
        return "FF"

    @property
    def status(self) -> str:
        """Öğrencinin dersten geçme/kalma durumunu döndürür."""
        if not self.attendance_ok:
            return "Kaldı (Devamsız)"
        return "Geçti" if self.average >= 50 else "Kaldı"

    @property
    def is_passed(self) -> bool:
        """Öğrencinin dersi başarıyla geçip geçmediğini döndürür."""
        return self.attendance_ok and self.average >= 50

    def to_dict(self) -> dict:
        """JSON serileştirmesi için sözlük döndürür."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        """Sözlükten doğrulayarak Student nesnesi oluşturur."""
        required_keys = {
            "student_no",
            "full_name",
            "department",
            "course",
            "education_type",
            "attendance_ok",
            "midterm",
            "final",
        }
        missing = required_keys - set(data.keys())
        if missing:
            raise ValueError(f"Eksik öğrenci alanları: {', '.join(sorted(missing))}")

        return validate_student_fields(
            student_no=str(data["student_no"]),
            full_name=str(data["full_name"]),
            department=str(data["department"]),
            course=str(data["course"]),
            education_type=str(data["education_type"]),
            attendance_ok=bool(data["attendance_ok"]),
            midterm_raw=str(data["midterm"]),
            final_raw=str(data["final"]),
        )


class StudentRepository:
    """Tüm ekranlar arasında paylaşılan merkezi öğrenci veri deposu."""

    def __init__(self, initial_students: Optional[list[Student]] = None) -> None:
        self._students: list[Student] = list(initial_students) if initial_students else []
        self._listeners: list[Callable[[], None]] = []
        self.activity_log: list[str] = []
        self.dirty: bool = False
        if self._students:
            self._log(f"Başlangıçta {len(self._students)} öğrenci kaydı yüklendi.")

    def subscribe(self, callback: Callable[[], None]) -> None:
        """Veri değiştiğinde bilgilendirilecek ekran geri çağrısını ekler."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback: Callable[[], None]) -> None:
        """Kapatılan ekranın geri çağrısını kaldırır."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def notify(self) -> None:
        """Kayıtlı tüm açık ekranları yeniler."""
        for callback in list(self._listeners):
            callback()

    def _log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_log.insert(0, f"[{timestamp}] {message}")
        if len(self.activity_log) > 50:
            self.activity_log = self.activity_log[:50]

    def get_all(self) -> list[Student]:
        """Tüm öğrencilerin kopyasını döndürür."""
        return list(self._students)

    def get_by_no(self, student_no: str) -> Optional[Student]:
        """Öğrenci numarasına göre kaydı bulur."""
        target = student_no.strip()
        for student in self._students:
            if student.student_no == target:
                return student
        return None

    def add_student(self, student: Student) -> None:
        """Yeni öğrenci ekler; numara zaten varsa ValueError fırlatır."""
        if self.get_by_no(student.student_no) is not None:
            raise ValueError(f"{student.student_no} numaralı öğrenci zaten kayıtlı.")
        self._students.append(student)
        self.dirty = True
        self._log(f"Eklendi: {student.student_no} - {student.full_name} ({student.average:.2f}, {student.status})")
        self.notify()

    def update_student(self, original_no: str, updated: Student) -> None:
        """Var olan öğrenci kaydını günceller."""
        index = next((i for i, s in enumerate(self._students) if s.student_no == original_no), -1)
        if index == -1:
            raise ValueError(f"{original_no} numaralı öğrenci bulunamadı.")

        if updated.student_no != original_no and self.get_by_no(updated.student_no) is not None:
            raise ValueError(f"{updated.student_no} numarası başka bir öğrenciye ait.")

        self._students[index] = updated
        self.dirty = True
        self._log(f"Güncellendi: {updated.student_no} - {updated.full_name} ({updated.average:.2f}, {updated.status})")
        self.notify()

    def delete_student(self, student_no: str) -> Student:
        """Öğrenciyi numarasına göre siler ve silinen kaydı döndürür."""
        index = next((i for i, s in enumerate(self._students) if s.student_no == student_no), -1)
        if index == -1:
            raise ValueError(f"{student_no} numaralı öğrenci bulunamadı.")
        removed = self._students.pop(index)
        self.dirty = True
        self._log(f"Silindi: {removed.student_no} - {removed.full_name}")
        self.notify()
        return removed

    def replace_all(self, students: list[Student], source_label: str = "dosya") -> None:
        """Tüm listeyi yeni yüklenen kayıtlarla değiştirir."""
        seen: set[str] = set()
        for student in students:
            if student.student_no in seen:
                raise ValueError(f"Dosyada mükerrer öğrenci numarası var: {student.student_no}")
            seen.add(student.student_no)

        self._students = list(students)
        self.dirty = False
        self._log(f"{source_label} üzerinden {len(self._students)} kayıt yüklendi.")
        self.notify()

    def filter_students(
        self,
        department: str = "Tümü",
        status_filter: str = "Tümü",
        search_text: str = "",
    ) -> list[Student]:
        """Bölüm, durum ve arama metnine göre filtrelenmiş öğrenci listesini döndürür."""
        query = search_text.strip().lower()
        results: list[Student] = []
        for student in self._students:
            if department and department != "Tümü" and student.department != department:
                continue
            if status_filter == "Geçti" and not student.is_passed:
                continue
            if status_filter == "Kaldı" and student.is_passed:
                continue
            if query:
                haystack = f"{student.student_no} {student.full_name} {student.course}".lower()
                if query not in haystack:
                    continue
            results.append(student)
        return results

    def get_summary(self) -> dict[str, float | int]:
        """Ana ekran ve detay ekranı için özet istatistikleri hesaplar."""
        total = len(self._students)
        if total == 0:
            return {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "overall_avg": 0.0,
                "highest_avg": 0.0,
                "pass_rate": 0.0,
            }

        passed = sum(1 for s in self._students if s.is_passed)
        failed = total - passed
        averages = [s.average for s in self._students]
        overall_avg = round(sum(averages) / total, 2)
        highest_avg = round(max(averages), 2)
        pass_rate = round((passed / total) * 100, 1)
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "overall_avg": overall_avg,
            "highest_avg": highest_avg,
            "pass_rate": pass_rate,
        }

    def get_department_average(self, department: str) -> float:
        """Belirli bir bölümün ortalama notunu döndürür."""
        dept_students = [s.average for s in self._students if s.department == department]
        if not dept_students:
            return 0.0
        return round(sum(dept_students) / len(dept_students), 2)
