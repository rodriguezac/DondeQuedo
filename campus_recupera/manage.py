"""Operaciones administrativas locales; nunca genera contraseñas por defecto."""
import argparse
import os
from getpass import getpass
from pathlib import Path

from .auth import AuthStore
from .service import DomainError, Service


def main():
    parser = argparse.ArgumentParser(description='Administración local de DóndeQuedó')
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('create-custodian', help='Crear una cuenta de personal responsable')
    create.add_argument('--email', required=True)
    create.add_argument('--name', required=True)
    create.add_argument('--database', default=os.environ.get('DQ_DATABASE_URL','var/app.sqlite3'))
    args = parser.parse_args()
    password = getpass('Contraseña (mínimo 12 caracteres): ')
    confirmation = getpass('Repite la contraseña: ')
    if password != confirmation:
        parser.exit(1, 'Las contraseñas no coinciden. No se creó la cuenta.\n')
    from .database import is_postgres
    database = args.database
    if not is_postgres(database):
        Path(database).parent.mkdir(parents=True, exist_ok=True)
    try:
        account = AuthStore(Service(database)).create_custodian(args.name, args.email, password)
    except DomainError as error:
        parser.exit(1, str(error)+'\n')
    print('Cuenta de personal responsable creada. ID: '+account['id'])


if __name__ == '__main__':
    main()
