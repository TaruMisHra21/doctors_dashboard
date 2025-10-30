from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

class EmailOrUsernameModelBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()

        # If username is provided in kwargs (from custom login field), use that instead
        login = kwargs.get('login', username)
        
        if login is None:
            return None

        try:
            # Try to fetch the user by username OR email
            user = UserModel.objects.get(
                Q(username__iexact=login) | Q(email__iexact=login)
            )
            
            if user.check_password(password):
                return user
                
        except UserModel.DoesNotExist:
            # Run the default password hasher once to reduce timing attacks
            UserModel().set_password(password)
            return None

    def get_user(self, user_id):
        UserModel = get_user_model()
        try:
            return UserModel.objects.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None