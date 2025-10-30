from django import template

register = template.Library()


@register.filter(name='hasattr')
def hasattr_filter(obj, attr_name):
    """Safe hasattr filter for Django templates.

    Usage in template: {{ user|hasattr:'doctor' }}

    Returns True if the attribute exists on the object, False otherwise.
    """
    try:
        return hasattr(obj, attr_name)
    except Exception:
        return False
