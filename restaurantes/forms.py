from django import forms
from django.core.exceptions import ValidationError

from .models import Establecimiento


class RegistroEstablecimientoForm(forms.ModelForm):
    """Formulario de registro de establecimiento.

    Expone solo los cinco campos de información; `estado` y `propietario`
    nunca aparecen aquí: los asigna la vista.
    La validación de unicidad comprueba que el usuario aún no tenga un
    establecimiento registrado.
    """

    class Meta:
        model = Establecimiento
        fields = ["nombre", "descripcion", "direccion", "telefono", "correo_contacto"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "direccion": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
            "correo_contacto": forms.EmailInput(attrs={"class": "form-control"}),
        }
        error_messages = {
            "nombre": {"required": "El nombre comercial es obligatorio."},
            "descripcion": {"required": "La descripción es obligatoria."},
            "direccion": {"required": "La dirección es obligatoria."},
            "telefono": {"required": "El teléfono de contacto es obligatorio."},
            "correo_contacto": {
                "required": "El correo de contacto es obligatorio.",
                "invalid": "Ingrese un correo de contacto válido.",
            },
        }

    def __init__(self, *args, usuario=None, **kwargs):
        """Recibe el usuario actual para validar la unicidad de propietario."""
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        if self.usuario and Establecimiento.objects.filter(
            propietario=self.usuario
        ).exists():
            raise ValidationError(
                "Ya tienes un establecimiento registrado en tu cuenta."
            )
        return cleaned


class EdicionEstablecimientoForm(forms.ModelForm):
    """Formulario de edición del establecimiento.

    Idénticos cinco campos que el formulario de registro.
    No valida unicidad (el propietario ya tiene el suyo).
    No expone ni modifica el campo `estado`.
    """

    class Meta:
        model = Establecimiento
        fields = ["nombre", "descripcion", "direccion", "telefono", "correo_contacto"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "direccion": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
            "correo_contacto": forms.EmailInput(attrs={"class": "form-control"}),
        }
        error_messages = {
            "nombre": {"required": "El nombre comercial es obligatorio."},
            "descripcion": {"required": "La descripción es obligatoria."},
            "direccion": {"required": "La dirección es obligatoria."},
            "telefono": {"required": "El teléfono de contacto es obligatorio."},
            "correo_contacto": {
                "required": "El correo de contacto es obligatorio.",
                "invalid": "Ingrese un correo de contacto válido.",
            },
        }
