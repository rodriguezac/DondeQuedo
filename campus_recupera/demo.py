"""Demostración del dominio con datos ficticios en una base temporal."""
import tempfile
from pathlib import Path
from .service import Service


def main():
    with tempfile.TemporaryDirectory() as folder:
        service = Service(Path(folder) / 'demo.sqlite3')
        finder = {'id': 'finder-demo', 'role': 'member'}
        student = {'id': 'student-demo', 'role': 'member'}
        staff = {'id': 'staff-demo', 'role': 'custodian'}
        report = service.create_report(finder, {
            'kind': 'found', 'title': 'Botella azul', 'description': 'Botella metálica con tapa negra',
            'category': 'Botellas', 'location': 'Biblioteca', 'event_date': '2026-12-04'})
        print('1. Objeto encontrado registrado:', report['title'], '/', report['status'])
        claim = service.create_claim(student, report['id'], {'evidence': 'Marca ficticia bajo la base'})
        print('2. Reclamación registrada:', claim['status'])
        claim = service.review_claim(staff, claim['id'], 'approved')
        print('3. Personal responsable revisa evidencia:', claim['status'])
        claim = service.return_object(staff, claim['id'])
        print('4. Entrega registrada:', claim['status'])
        print('5. Estado final del reporte:', service.get_report(report['id'])['status'])
        print('Demo del backend; sin IA, interfaz ni entrega física real. Datos temporales eliminados al salir.')

if __name__ == '__main__':
    main()
