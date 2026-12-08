def receptionist_role(request):
    is_receptionist = (
        request.user.is_authenticated
        and request.user.groups.filter(name='Recepção').exists()
    )
    return {'is_receptionist': is_receptionist}
