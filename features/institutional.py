def institutional_signal(info):
    ownership = info.get("heldPercentInstitutions", None)
    if ownership is None:
        return 0.5
    if ownership > 0.7:
        return 0.7
    elif ownership > 0.5:
        return 0.6
    else:
        return 0.4
