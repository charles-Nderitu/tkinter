from datetime import datetime
def validate_date(date_string):
    """
    Validate if the provided date string is in the correct format (YYYY-MM-DD).
    
    Args:
        date_string (str): The date string to validate.

    Returns:
        bool: True if the date string is valid, False otherwise.
    """
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False
def validate_time(time_string):
    """
    Validate if the provided time string is in the correct format (HH:MM).
    
    Args:
        time_string (str): The time string to validate.

    Returns:
        bool: True if the time string is valid, False otherwise.
    """
    try:
        datetime.strptime(time_string, '%H:%M')
        return True
    except ValueError:
        return False
    