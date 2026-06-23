import pytest

@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(
        username = 'testuser',
        email = 'testuser@example.com',
        password = 'password123'
    )
