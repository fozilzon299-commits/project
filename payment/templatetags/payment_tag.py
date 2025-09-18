from django import template

register = template.Library()

@register.simple_tag()
def convert_in_str(obj):
    return str(obj)