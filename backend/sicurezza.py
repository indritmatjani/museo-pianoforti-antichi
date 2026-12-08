#creando password

import hashlib
import secrets

def hash_password(password, sale=None):
    if sale is None:
        sale = secrets.token_hex(16)
    impronta = hashlib.pbkdf2_hmac('sha256', password.encode(), sale.encode(), 200000).hex()
    return f"{sale}${impronta}"

def password_corretta(password, salvato):
    sale = salvato.split('$')[0]
    impronta = hash_password(password, sale)
    return impronta == salvato
