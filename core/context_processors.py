def role_flags(request):
    """Context processor that adds simple role flags for templates.

    Provides:
      - is_doctor: True if the authenticated user has a related Doctor profile
      - is_patient: True if the authenticated user has a related Patient profile
    """
    user = getattr(request, 'user', None)
    is_doctor = False
    is_patient = False
    try:
        if user and user.is_authenticated:
            is_doctor = hasattr(user, 'doctor')
            is_patient = hasattr(user, 'patient')
    except Exception:
        pass

    return {
        'is_doctor': is_doctor,
        'is_patient': is_patient,
    }
