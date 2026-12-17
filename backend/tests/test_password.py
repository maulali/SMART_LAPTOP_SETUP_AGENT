from app.security.password import hash_password, verify_password


def test_password_hashing():
    password = "SecurePass123"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2")


def test_correct_password_verification():
    password = "SecurePass123"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_incorrect_password_verification():
    password = "SecurePass123"
    hashed = hash_password(password)

    assert verify_password("WrongPassword123", hashed) is False