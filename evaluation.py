from datetime import date

Green_Days=3
Yellow_Days=7

def evaluate_cleaning(last_cleaned, today=None):
    if last_cleaned == None :
        return "Pending", None
    if today == None:
        today=date.today()
    cleaning_date = date.fromisoformat(last_cleaned)
    days = (today - cleaning_date).days

    if days<0:
        return "Pending", None
    elif days<=Green_Days:
        return "Green", days
    elif days<=Yellow_Days:
        return "Yellow", days
    else:
        return "Red", days

def evaluate_overall(cleaning_status, inspection_status):
    if cleaning_status =='Red' or inspection_status=="Red":
        return 'Red'
    elif cleaning_status =='Pending' or inspection_status=='Pending':
        return 'Pending'
    elif cleaning_status=='Yellow' or inspection_status=='Yellow':
        return 'Yellow'
    else:
        return 'Green'
