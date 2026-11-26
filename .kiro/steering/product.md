# Producto

## Propósito
MIKU es una plataforma web para descubrir restaurantes y consultar sus platos en
Ayacucho, Perú. Permite a los clientes buscar restaurantes y ver sus cartas, y a
los restaurantes gestionar su información y su menú.

## Contexto
Proyecto académico universitario de Ingeniería de Sistemas. Es un prototipo con
fines educativos, no una plataforma comercial en producción. Debe ejecutarse
localmente en Windows.

## Metodología
Desarrollo con Spec-Driven Development (SDD). Las especificaciones se gestionan en
`.kiro/specs/`; cada funcionalidad se implementa a partir de su spec aprobada.

## Alcance de la Versión 1 (Release 1)
1. Registro e inicio de sesión de usuarios.
2. Tres roles: administrador, restaurante y cliente.
3. Registro y administración de restaurantes.
4. Aprobación de restaurantes por parte del administrador.
5. Registro, edición y eliminación de platos.
6. Consulta y búsqueda de restaurantes y platos.

## Roles
- **Administrador**: aprueba restaurantes registrados.
- **Restaurante**: gestiona la información de su restaurante y sus platos.
- **Cliente**: descubre y busca restaurantes y platos.

## Notas para el asistente de IA
- No agregues funcionalidades que no estén explícitamente en el alcance de R1
  (p. ej., pagos, reservas, reseñas o geolocalización están fuera de R1).
- Implementa cada funcionalidad a partir de su spec correspondiente (SDD).
- Ante cualquier ambigüedad, consulta antes de asumir.
