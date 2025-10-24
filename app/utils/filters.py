def status_color(status):
    """Convert parking spot status to Bootstrap color class."""
    status_colors = {
        'available': 'success',
        'occupied': 'danger',
        'reserved': 'warning',
        'maintenance': 'secondary'
    }
    return status_colors.get(status.lower(), 'secondary') 