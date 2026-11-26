# Estructura del Proyecto

## Estado
Proyecto Django por inicializar. La siguiente estructura es una propuesta y debe
confirmarse al crear el proyecto; mantenerla sincronizada con el directorio real.

## Estructura propuesta
```
d:\Miku\
├─ .kiro\
│  ├─ steering\        # Documentos steering (este directorio)
│  └─ specs\           # Especificaciones SDD por funcionalidad
├─ miku\               # Paquete del proyecto Django (settings.py, urls.py, wsgi/asgi)
├─ usuarios\           # Usuario con roles; registro e inicio de sesión
├─ restaurantes\       # Modelo y administración de restaurantes; aprobación
├─ platos\             # CRUD de platos asociados a un restaurante
├─ templates\          # Plantillas HTML con Bootstrap
├─ static\             # CSS, JS e imágenes
├─ manage.py
├─ db.sqlite3          # Base de datos SQLite (local)
├─ requirements.txt
├─ .gitignore
└─ README.md
```

## Organización por dominio
- **usuarios**: modelo de usuario con rol (administrador, restaurante, cliente);
  registro e inicio de sesión (R1.1, R1.2).
- **restaurantes**: registro y administración de restaurantes y su estado de
  aprobación por el administrador (R1.3, R1.4).
- **platos**: registro, edición y eliminación de platos asociados a un
  restaurante (R1.5).
- **consulta y búsqueda**: vistas de listado y búsqueda dentro de `restaurantes`
  y `platos` (R1.6).

## Convenciones
- Apps de Django en minúsculas y en plural, en español.
- Interfaz con plantillas Django + Bootstrap (sin SPA ni framework JS).
- Steering en `.kiro/steering/`; specs en `.kiro/specs/`.

## Notas para el asistente de IA
- Esta estructura es una propuesta; ajustarla al inicializar el proyecto.
- No crear apps ni módulos para funcionalidades fuera de R1.
