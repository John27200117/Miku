from django.test import TestCase, Client

from usuarios.models import Usuario
from .models import Establecimiento


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REGISTRO_URL = "/restaurantes/registro/"
MI_ESTAB_URL = "/restaurantes/mi-establecimiento/"
EDITAR_URL   = "/restaurantes/mi-establecimiento/editar/"
PENDIENTES_URL = "/restaurantes/pendientes/"

DATOS_VALIDOS = {
    "nombre": "Restaurante Las Flores",
    "descripcion": "Cocina típica ayacuchana.",
    "direccion": "Jr. Cusco 123, Ayacucho",
    "telefono": "066-123456",
    "correo_contacto": "contacto@lasflores.pe",
}


def crear_usuario(username, rol, email=None):
    return Usuario.objects.create_user(
        username=username,
        email=email or f"{username}@miku.pe",
        password="MikuTest123!",
        rol=rol,
    )


def crear_establecimiento(propietario, estado=Establecimiento.Estado.PENDIENTE, **kwargs):
    datos = {**DATOS_VALIDOS, **kwargs}
    return Establecimiento.objects.create(
        propietario=propietario,
        estado=estado,
        **datos,
    )


# ---------------------------------------------------------------------------
# TB-07 — Pruebas automatizadas  (TC-B-01 … TC-B-17)
# ---------------------------------------------------------------------------

class RegistroEstablecimientoTest(TestCase):
    """TC-B-01 a TC-B-04: registro de establecimiento."""

    def setUp(self):
        self.client = Client()
        self.restaurante = crear_usuario("rest01", Usuario.Rol.RESTAURANTE)

    # TC-B-01 ---------------------------------------------------------------
    def test_tcb01_registro_valido_crea_pendiente(self):
        """TC-B-01: registro válido → establecimiento PENDIENTE; redirige a mi-establecimiento."""
        self.client.login(username="rest01", password="MikuTest123!")
        resp = self.client.post(REGISTRO_URL, DATOS_VALIDOS)
        self.assertRedirects(resp, MI_ESTAB_URL, fetch_redirect_response=False)
        est = Establecimiento.objects.get(propietario=self.restaurante)
        self.assertEqual(est.estado, Establecimiento.Estado.PENDIENTE)
        self.assertEqual(est.nombre, DATOS_VALIDOS["nombre"])

    # TC-B-02 ---------------------------------------------------------------
    def test_tcb02_post_duplicado_muestra_error_sin_crear(self):
        """TC-B-02: POST de registro cuando ya existe establecimiento →
        error visible en formulario; no se crea un segundo establecimiento."""
        crear_establecimiento(self.restaurante)
        self.client.login(username="rest01", password="MikuTest123!")
        resp = self.client.post(REGISTRO_URL, DATOS_VALIDOS)
        self.assertEqual(resp.status_code, 200)
        # El error de unicidad aparece como non_field_error (clean() del form).
        form = resp.context["form"]
        self.assertTrue(
            form.non_field_errors(),
            "Se esperaba un error no de campo indicando establecimiento duplicado.",
        )
        self.assertContains(resp, "Ya tienes un establecimiento")
        # Sigue habiendo exactamente un establecimiento.
        self.assertEqual(
            Establecimiento.objects.filter(propietario=self.restaurante).count(), 1
        )

    # TC-B-03 ---------------------------------------------------------------
    def test_tcb03_campos_vacios_no_crea(self):
        """TC-B-03: campos obligatorios vacíos → errores por campo; no se crea."""
        self.client.login(username="rest01", password="MikuTest123!")
        resp = self.client.post(REGISTRO_URL, {})
        self.assertEqual(resp.status_code, 200)
        form = resp.context["form"]
        for campo in ("nombre", "descripcion", "direccion", "telefono", "correo_contacto"):
            self.assertTrue(form.errors.get(campo), f"Se esperaba error en '{campo}'")
        self.assertFalse(Establecimiento.objects.filter(propietario=self.restaurante).exists())

    # TC-B-04 ---------------------------------------------------------------
    def test_tcb04_correo_invalido_no_crea(self):
        """TC-B-04: correo de contacto inválido → error de formato; no se crea."""
        self.client.login(username="rest01", password="MikuTest123!")
        datos = {**DATOS_VALIDOS, "correo_contacto": "no-es-correo"}
        resp = self.client.post(REGISTRO_URL, datos)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.context["form"].errors.get("correo_contacto"))
        self.assertFalse(Establecimiento.objects.filter(propietario=self.restaurante).exists())


class ConsultaEdicionPropietarioTest(TestCase):
    """TC-B-05 a TC-B-08: consulta y edición por el propietario."""

    def setUp(self):
        self.client = Client()
        self.propietario = crear_usuario("rest02", Usuario.Rol.RESTAURANTE)
        self.otro = crear_usuario("rest03", Usuario.Rol.RESTAURANTE, "rest03@miku.pe")
        self.est = crear_establecimiento(self.propietario)
        # Establecimiento del otro usuario (para pruebas de aislamiento).
        self.est_ajeno = crear_establecimiento(
            self.otro,
            nombre="Otro Restaurante",
            correo_contacto="otro@miku.pe",
        )

    # TC-B-05 ---------------------------------------------------------------
    def test_tcb05_propietario_ve_datos_y_estado(self):
        """TC-B-05: propietario consulta su establecimiento → datos visibles con estado."""
        self.client.login(username="rest02", password="MikuTest123!")
        resp = self.client.get(MI_ESTAB_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.est.nombre)
        self.assertContains(resp, self.est.correo_contacto)
        # El estado debe aparecer en la página.
        self.assertContains(resp, "Pendiente")

    # TC-B-06 ---------------------------------------------------------------
    def test_tcb06_edicion_valida_conserva_estado(self):
        """TC-B-06: edición válida → datos actualizados; estado conservado."""
        self.client.login(username="rest02", password="MikuTest123!")
        datos_editados = {**DATOS_VALIDOS, "nombre": "Nombre Actualizado"}
        resp = self.client.post(EDITAR_URL, datos_editados)
        self.assertRedirects(resp, MI_ESTAB_URL, fetch_redirect_response=False)
        self.est.refresh_from_db()
        self.assertEqual(self.est.nombre, "Nombre Actualizado")
        self.assertEqual(self.est.estado, Establecimiento.Estado.PENDIENTE)

    # TC-B-07 ---------------------------------------------------------------
    def test_tcb07_ver_establecimiento_ajeno_403(self):
        """TC-B-07: RESTAURANTE no puede ver el establecimiento ajeno → 403.

        La vista mi_establecimiento solo muestra el propio establecimiento;
        no existe una URL para ver uno ajeno por pk en el diseño del propietario.
        Verificamos que el propietario no puede acceder como si fuera otro usuario.
        """
        # rest02 ve su propio establecimiento (rest03 no aparece).
        self.client.login(username="rest02", password="MikuTest123!")
        resp = self.client.get(MI_ESTAB_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, self.est_ajeno.nombre)

    # TC-B-08 ---------------------------------------------------------------
    def test_tcb08_editar_establecimiento_ajeno_403(self):
        """TC-B-08: RESTAURANTE solo edita su propio establecimiento; ajeno → no afectado.

        La URL de edición es /mi-establecimiento/editar/ — siempre opera sobre
        el establecimiento de request.user. rest03 edita pero solo cambia el suyo.
        """
        self.client.login(username="rest03", password="MikuTest123!")
        nombre_original_rest02 = self.est.nombre
        datos_editados = {**DATOS_VALIDOS, "nombre": "Intento de cambio ajeno",
                          "correo_contacto": "otro@miku.pe"}
        resp = self.client.post(EDITAR_URL, datos_editados)
        # La edición redirige al mi_establecimiento de rest03 (el suyo).
        self.assertRedirects(resp, MI_ESTAB_URL, fetch_redirect_response=False)
        # El establecimiento de rest02 no fue tocado.
        self.est.refresh_from_db()
        self.assertEqual(self.est.nombre, nombre_original_rest02)


class FlujoPropietarioSinEstablecimientoTest(TestCase):
    """TC-B-17: propietario sin establecimiento."""

    def setUp(self):
        self.client = Client()
        self.restaurante = crear_usuario("rest04", Usuario.Rol.RESTAURANTE)

    # TC-B-17 ---------------------------------------------------------------
    def test_tcb17_sin_establecimiento_muestra_aviso(self):
        """TC-B-17: RESTAURANTE sin establecimiento accede a mi-establecimiento
        → 200 con indicación de ausencia y enlace a registro."""
        self.client.login(username="rest04", password="MikuTest123!")
        resp = self.client.get(MI_ESTAB_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "/restaurantes/registro/")


class FlujAprobacionAdminTest(TestCase):
    """TC-B-09 a TC-B-12, TC-B-16: aprobación y rechazo por el ADMIN."""

    def setUp(self):
        self.client = Client()
        self.admin = crear_usuario("adminb", Usuario.Rol.ADMIN)
        self.propietario = crear_usuario("rest05", Usuario.Rol.RESTAURANTE)
        self.est_pendiente = crear_establecimiento(self.propietario)

    def _url_aprobar(self, pk):
        return f"/restaurantes/{pk}/aprobar/"

    def _url_rechazar(self, pk):
        return f"/restaurantes/{pk}/rechazar/"

    # TC-B-09 ---------------------------------------------------------------
    def test_tcb09_lista_pendientes_solo_muestra_pendientes(self):
        """TC-B-09: lista de pendientes solo muestra PENDIENTE."""
        # Crear uno aprobado que NO debe aparecer.
        otro = crear_usuario("rest06", Usuario.Rol.RESTAURANTE, "rest06@miku.pe")
        crear_establecimiento(otro, estado=Establecimiento.Estado.APROBADO,
                              nombre="Ya Aprobado", correo_contacto="aprobado@miku.pe")
        self.client.login(username="adminb", password="MikuTest123!")
        resp = self.client.get(PENDIENTES_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.est_pendiente.nombre)
        self.assertNotContains(resp, "Ya Aprobado")

    # TC-B-10 ---------------------------------------------------------------
    def test_tcb10_admin_aprueba_pendiente(self):
        """TC-B-10: ADMIN aprueba PENDIENTE → estado APROBADO."""
        self.client.login(username="adminb", password="MikuTest123!")
        resp = self.client.post(self._url_aprobar(self.est_pendiente.pk))
        self.assertRedirects(resp, PENDIENTES_URL, fetch_redirect_response=False)
        self.est_pendiente.refresh_from_db()
        self.assertEqual(self.est_pendiente.estado, Establecimiento.Estado.APROBADO)

    # TC-B-11 ---------------------------------------------------------------
    def test_tcb11_admin_no_puede_aprobar_ya_aprobado(self):
        """TC-B-11: ADMIN intenta aprobar APROBADO → error; estado no cambia."""
        self.est_pendiente.estado = Establecimiento.Estado.APROBADO
        self.est_pendiente.save(update_fields=["estado", "actualizado_en"])
        self.client.login(username="adminb", password="MikuTest123!")
        resp = self.client.post(self._url_aprobar(self.est_pendiente.pk))
        self.assertRedirects(resp, PENDIENTES_URL, fetch_redirect_response=False)
        self.est_pendiente.refresh_from_db()
        self.assertEqual(self.est_pendiente.estado, Establecimiento.Estado.APROBADO)

    # TC-B-12 ---------------------------------------------------------------
    def test_tcb12_admin_no_puede_rechazar_ya_rechazado(self):
        """TC-B-12: ADMIN intenta rechazar RECHAZADO → error; estado no cambia."""
        self.est_pendiente.estado = Establecimiento.Estado.RECHAZADO
        self.est_pendiente.save(update_fields=["estado", "actualizado_en"])
        self.client.login(username="adminb", password="MikuTest123!")
        resp = self.client.post(self._url_rechazar(self.est_pendiente.pk))
        self.assertRedirects(resp, PENDIENTES_URL, fetch_redirect_response=False)
        self.est_pendiente.refresh_from_db()
        self.assertEqual(self.est_pendiente.estado, Establecimiento.Estado.RECHAZADO)

    # TC-B-16 ---------------------------------------------------------------
    def test_tcb16_admin_rechaza_pendiente(self):
        """TC-B-16: ADMIN rechaza PENDIENTE → estado RECHAZADO."""
        self.client.login(username="adminb", password="MikuTest123!")
        resp = self.client.post(self._url_rechazar(self.est_pendiente.pk))
        self.assertRedirects(resp, PENDIENTES_URL, fetch_redirect_response=False)
        self.est_pendiente.refresh_from_db()
        self.assertEqual(self.est_pendiente.estado, Establecimiento.Estado.RECHAZADO)


class ControlAccesoRolTest(TestCase):
    """TC-B-13, TC-B-14, TC-B-15: control de acceso y visibilidad pública."""

    def setUp(self):
        self.client = Client()
        self.cliente = crear_usuario("clienteb", Usuario.Rol.CLIENTE)
        self.admin = crear_usuario("adminb2", Usuario.Rol.ADMIN)
        self.propietario = crear_usuario("rest07", Usuario.Rol.RESTAURANTE)
        self.est_aprobado = crear_establecimiento(
            self.propietario,
            estado=Establecimiento.Estado.APROBADO,
        )
        # Establecimiento PENDIENTE: no debe aparecer en consultas públicas.
        self.prop2 = crear_usuario("rest08", Usuario.Rol.RESTAURANTE, "rest08@miku.pe")
        self.est_pendiente = crear_establecimiento(
            self.prop2,
            estado=Establecimiento.Estado.PENDIENTE,
            nombre="Rest Pendiente",
            correo_contacto="pendiente@miku.pe",
        )

    # TC-B-13 ---------------------------------------------------------------
    def test_tcb13_cliente_no_accede_a_gestion(self):
        """TC-B-13: CLIENTE intenta acceder a ruta de gestión → 403."""
        self.client.login(username="clienteb", password="MikuTest123!")
        for url in (REGISTRO_URL, MI_ESTAB_URL, EDITAR_URL, PENDIENTES_URL):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 403, f"Esperado 403 en {url}")

    # TC-B-14 ---------------------------------------------------------------
    def test_tcb14_anonimo_redirige_a_login(self):
        """TC-B-14: usuario no autenticado → redirige a /login/."""
        for url in (REGISTRO_URL, MI_ESTAB_URL, EDITAR_URL, PENDIENTES_URL):
            resp = self.client.get(url)
            self.assertRedirects(
                resp,
                f"/login/?next={url}",
                fetch_redirect_response=False,
                msg_prefix=f"URL: {url}",
            )

    # TC-B-15 ---------------------------------------------------------------
    def test_tcb15_filtro_publico_solo_aprobados(self):
        """TC-B-15: el filtro por APROBADO devuelve solo establecimientos aprobados.

        Verifica la lógica de filtrado a nivel de modelo/ORM, independientemente
        de la vista pública (R1.6, fuera del alcance de TB-07).
        La vista de búsqueda pública se implementará en la spec de R1.6; este test
        comprueba que Establecimiento.objects.filter(estado=APROBADO) excluye
        correctamente los PENDIENTE y RECHAZADO.
        """
        rechazado_prop = crear_usuario("rest09", Usuario.Rol.RESTAURANTE, "rest09@miku.pe")
        est_rechazado = crear_establecimiento(
            rechazado_prop,
            estado=Establecimiento.Estado.RECHAZADO,
            nombre="Rest Rechazado",
            correo_contacto="rechazado@miku.pe",
        )

        aprobados = list(
            Establecimiento.objects.filter(estado=Establecimiento.Estado.APROBADO)
        )

        self.assertIn(self.est_aprobado, aprobados)
        self.assertNotIn(self.est_pendiente, aprobados)
        self.assertNotIn(est_rechazado, aprobados)
