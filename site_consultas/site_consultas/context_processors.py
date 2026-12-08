def receptionist_role(request):
    is_authenticated = request.user.is_authenticated
    is_receptionist = (
        is_authenticated
        and request.user.groups.filter(name='Recepção').exists()
    )
    is_doctor = (
        is_authenticated
        and request.user.groups.filter(name='Médicos').exists()
    )
    return {
        'is_receptionist': is_receptionist,
        'is_doctor': is_doctor,
    }
