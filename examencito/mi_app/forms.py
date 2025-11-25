from django import forms
from django.core.validators import RegexValidator
from .models import DatosFormulario

# Teléfono: exactamente 10 dígitos
phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message='Teléfono inválido. Debe tener exactamente 10 dígitos.'
)

class FormularioDatos(forms.ModelForm):
    # Obtener choices desde el modelo si existen, sino usar fallback
    GENERO_CHOICES = getattr(DatosFormulario, 'OPCIONES_GENERO', (
        ('M', 'M'),
        ('F', 'F'),
        ('O', 'O'),
    ))
    INTERES_CHOICES = getattr(DatosFormulario, 'OPCIONES_INTERES', (
        ('dev', 'Dev'),
        ('design', 'Design'),
        ('data', 'Data'),
    ))

    nombre = forms.CharField(
        label='',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre'
        }),
        error_messages={'required': 'Ingresa tu nombre.'}
    )

    email = forms.EmailField(
        label='',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Correo'
        }),
        error_messages={'invalid': 'Correo inválido.', 'required': 'Ingresa tu correo.'}
    )

    telefono = forms.CharField(
        label='',
        required=False,
        validators=[phone_validator],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Teléfono (10 dígitos)',
            'inputmode': 'tel'
        }),
        error_messages={'invalid': 'Teléfono inválido. Debe tener 10 dígitos.'}
    )

    contraseña = forms.CharField(
        label='',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contraseña'
        }),
        min_length=6,
        error_messages={'min_length': 'La contraseña debe tener más de 5 caracteres.', 'required': 'Ingresa una contraseña.'}
    )

    genero = forms.ChoiceField(
        label='',
        choices=GENERO_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )

    intereses = forms.ChoiceField(
        label='',
        choices=INTERES_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    edad = forms.IntegerField(
        label='',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Edad',
            'min': '18',
            'max': '100',
            'inputmode': 'numeric'
        }),
        error_messages={'required': 'Ingresa tu edad.'}
    )

    acepta_terminos = forms.BooleanField(
        label='',
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        error_messages={'required': 'Debes aceptar los términos.'}
    )

    class Meta:
        model = DatosFormulario
        fields = ['nombre', 'email', 'telefono', 'contraseña', 'genero', 'intereses', 'edad', 'acepta_terminos']

    def clean_edad(self):
        edad = self.cleaned_data.get('edad')
        if edad is None:
            return edad
        if edad < 18:
            raise forms.ValidationError('Debes ser mayor de 18.')
        return edad

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if telefono in (None, ''):
            return telefono
        if not phone_validator.regex.match(telefono):
            raise forms.ValidationError(phone_validator.message)
        return telefono

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email
        # Requiere al menos un punto en la parte del dominio (después del @)
        parts = email.split('@')
        if len(parts) != 2 or '.' not in parts[1]:
            raise forms.ValidationError('El correo debe contener un punto en el dominio.')
        return email

    def clean_contraseña(self):
        pwd = self.cleaned_data.get('contraseña')
        if not pwd:
            return pwd
        if len(pwd) < 6:
            raise forms.ValidationError('La contraseña debe tener más de 5 caracteres.')
        if not any(c.isupper() for c in pwd):
            raise forms.ValidationError('La contraseña debe contener al menos una mayúscula.')
        if not any(c.isdigit() for c in pwd):
            raise forms.ValidationError('La contraseña debe contener al menos un número.')
        return pwd

    def clean_acepta_terminos(self):
        acepta = self.cleaned_data.get('acepta_terminos')
        if not acepta:
            raise forms.ValidationError('Debes aceptar los términos.')
        return acepta