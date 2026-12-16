# ==============================================================================
# MOTOR DE GESTIÓN DE LA ESTRUCTURA
# ==============================================================================
from datetime import datetime
from datos_bolivar import BOLIVAR_TERRITORIO, NIVELES_ESTRUCTURA, CARGOS_ESTRUCTURA

# Definimos la cúpula de control total como una constante de seguridad (RBAC)
ROLES_CUPULA = ["ADMINISTRADOR", "PRESIDENTE_REGIONAL", "COORD_ORG_REGIONAL"]

class Activista:
  # REPRESENTA A UN MILITANTE O CUADRO DIRECTIVO DE ENCUENTRO CIUDADANO
  def __init__(self, nombre: str, apellido: str, cedula: str, telefono: str, nivel: str, municipio: str, parroquia: str, cargo: str, registrado_por: str, estatus: str = "PENDIENTE"):
    self.nombre = nombre.strip().title()
    self.apellido = apellido.strip().title()
    self.cedula = str(cedula).strip().upper().replace("V", "").replace("-", "").replace(".", "").replace(" ", "")
    self.telefono = telefono.strip().upper()
    self.nivel = nivel
    self.municipio = municipio
    self.parroquia = parroquia
    self.cargo = cargo
    self.registrado_por = registrado_por
    self.estatus = estatus
    self.fecha_registro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # VALIDACIONES DE INTEGIDAD TERRITORIAL Y DATOS
    if not self.nombre or not self.apellido:
      raise ValueError("Nombre y Apelllido son campos obligatorios")
    if not self.cedula or not self.cedula.isdigit():
      raise ValueError("La cedula es obligatoria y debe contener solo numeros")
    if len(self.telefono) <  10:
      raise ValueError("Numero de teléfono inválido (Eje: 04249591699)")
    if self.municipio not in BOLIVAR_TERRITORIO:
      raise ValueError(f"Municipio inválido")
    if self.parroquia not in BOLIVAR_TERRITORIO[self.municipio]:
      raise ValueError(f"Parroquia inválida para municipio {self.municipio}")
    if self.cargo not in CARGOS_ESTRUCTURA:
      raise ValueError(f"Cargo inválido")

  def a_diccionario(self) -> dict:
    return {
        "fecha": self.fecha_registro,
        "nombre": self.nombre,
        "apellido": self.apellido,
        "cedula": self.cedula,
        "telefono": self.telefono,
        "nivel": self.nivel,
        "municipio": self.municipio,
        "parroquia": self.parroquia,
        "cargo": self.cargo,
        "estatus": self.estatus,
        "registrado_por": self.registrado_por
    }

class GestorEstructura:
  def __init__(self, hoja_sheets, hoja_usuarios):
    self.hoja = hoja_sheets
    self.hoja_usuarios = hoja_usuarios

  def autenticar(self, codigo_usuario: str, clave: str) -> dict:
    registros_usuarios = self.hoja_usuarios.get_all_records()
    codigo_buscado = codigo_usuario.strip().upper()

    for u in registros_usuarios:
      if str(u["usuario"]).strip().upper() == codigo_buscado:
        if str(u["clave"]).strip() == clave:
          return {
              "codigo": codigo_buscado,
              "nombre": u["nombre"],
              "rol": str(u["rol"]).strip().upper(),
              "municipio_asignado": str(u["municipio"]).strip(),
              "parroquia_asignada": str(u.get("parroquia", "TODAS")).strip()
          }
        else:
          raise PermissionError("Clave incorrecta")
    raise PermissionError("Usuario no encontrado en la base de datos")



  def crear_usuario(self, sesion: dict, nuevo_usuario: str, clave: str, nombre_completo: str, rol: str, municipio: str, parroquia: str = "TODAS") -> dict:
        # 1. CANDADO DE SEGURIDAD: Solo la cúpula puede crear credenciales
        if sesion["rol"] not in ROLES_CUPULA:
            raise PermissionError("No tienes permiso para crear usuarios")

        # 2. LIMPIEZA: Quitamos espacios y normalizamos
        nuevo_usuario = nuevo_usuario.strip().upper()
        rol = rol.strip().upper()
        if not nuevo_usuario or not clave or not nombre_completo:
            raise ValueError("Usuario, clave y nombre completo son obligatorios")

        # Si NO es presidente parroquial, su alcance parroquial siempre es "TODAS"
        parroquia_final = parroquia.strip() if rol == "PRESIDENTE_PARROQUIAL" else "TODAS"

        # 3. ANTI-DUPLICADOS: Revisamos en self.hoja_usuarios que no exista ya
        existentes = self.hoja_usuarios.get_all_records()
        for u in existentes:
            if str(u["usuario"]).strip().upper() == nuevo_usuario:
                raise ValueError(f"El usuario '{nuevo_usuario}' ya existe")

        # 4. GUARDADO: Armamos la fila de 6 columnas y la escribimos en la pestaña Usuarios
        fila = [nuevo_usuario, clave.strip(), nombre_completo.strip(), rol, municipio.strip(), parroquia_final]
        self.hoja_usuarios.append_row(fila)
        return {
            "usuario": nuevo_usuario,
            "nombre": nombre_completo.strip(),
            "rol": rol,
            "municipio": municipio.strip(),
            "parroquia": parroquia_final
        }

  def eliminar_usuario(self, sesion: dict, usuario_a_borrar: str) -> str:
        # 1. CANDADO DE SEGURIDAD: Solo los roles de cúpula pueden eliminar usuarios
        if sesion["rol"] not in ROLES_CUPULA:
            raise PermissionError("No tienes permiso para eliminar usuarios")

        usuario_a_borrar = usuario_a_borrar.strip().upper()
        if not usuario_a_borrar:
            raise ValueError("Debes escribir el código de usuario a eliminar")

        # 2. CANDADO DE AUTO-PROTECCIÓN: Nadie puede borrarse a sí mismo ni al admin principal
        if usuario_a_borrar == sesion["codigo"] or usuario_a_borrar == "MIGUEL_ADMIN":
            raise ValueError("No puedes eliminar tu propio usuario activo ni el administrador principal")

        # 3. BÚSQUEDA Y BORRADO: Recorremos la pestaña Usuarios con enumerate(..., start=2)
        registros = self.hoja_usuarios.get_all_records()
        for num_fila, u in enumerate(registros, start=2):
            if str(u["usuario"]).strip().upper() == usuario_a_borrar:
                self.hoja_usuarios.delete_rows(num_fila)
                return f"Usuario '{usuario_a_borrar}' ({u['nombre']}) eliminado definitivamente."

        raise ValueError(f"No se encontró el usuario '{usuario_a_borrar}' en la base de datos.")


  def listar_usuarios(self, sesion: dict) -> list:
        if sesion["rol"] not in ROLES_CUPULA:
            raise PermissionError("No tienes permiso para ver la lista de usuarios")
        return self.hoja_usuarios.get_all_records()
  

  def inscribir_activista(self, sesion: dict, nombre: str, apellido: str, cedula: str, telefono: str, nivel: str, municipio: str, parroquia: str, cargo: str) -> dict:
    # candado de seguridad
    # candado de seguridad territorial (Municipal y Parroquial)
    if sesion["rol"] not in ROLES_CUPULA:
        if municipio != sesion["municipio_asignado"]:
            raise PermissionError(f"No tienes permiso para inscribir en {municipio}. Tu jurisdicción es {sesion['municipio_asignado']}.")
        if sesion["rol"] == "PRESIDENTE_PARROQUIAL" and parroquia != sesion["parroquia_asignada"]:
                raise PermissionError(f"No tienes permiso para inscribir en la parroquia {parroquia}. Tu parroquia asignada es {sesion['parroquia_asignada']}.")

    estatus_inicial = "APROBADO" if sesion["rol"] in ROLES_CUPULA else "PENDIENTE"

    nuevo = Activista(
            nombre=nombre,
            apellido=apellido,
            cedula=cedula,
            telefono=telefono,
            nivel=nivel,
            municipio=municipio,
            parroquia=parroquia,
            cargo=cargo,
            registrado_por=sesion["nombre"],
            estatus=estatus_inicial
        )

    ficha = nuevo.a_diccionario()
    for registro in self.hoja.get_all_records():
          ced_guardada = str(registro.get("cedula") or registro.get("Cédula") or "").strip().replace(".", "")
          if ced_guardada == nuevo.cedula:
                raise ValueError(f"La cédula {nuevo.cedula} ya está registrada en el sistema.")

    self.hoja.append_row(list(ficha.values()))
    return ficha


  def consultar_data(self, sesion: dict, municipio_filtro: str = "TODOS", parroquia_filtro: str = "TODAS", estatus_filtro: str = "TODOS", ) -> list:
    todos = self.hoja.get_all_records()
    rol = sesion["rol"]

    if rol == "OPERADOR_MUNICIPAL":
      raise PermissionError("Tu perfil solo tiene permiso para inscibir Activistas")

    resultado = todos

    # Candado territorial: los municipales solo ven su municipio; la cúpula puede filtrar cualquiera

    if rol not in ROLES_CUPULA:
      resultado = [r for r in resultado if r["municipio"] == sesion["municipio_asignado"]]
      if rol == "PRESIDENTE_PARROQUIAL":
        resultado = [r for r in resultado if r["parroquia"] == sesion["parroquia_asignada"]]
    elif municipio_filtro != "TODOS":
      resultado = [r for r in resultado if r["municipio"] == municipio_filtro]

    if parroquia_filtro != "TODAS":
      resultado = [r for r in resultado if r["parroquia"] == parroquia_filtro]

    if estatus_filtro != "TODOS":
      resultado = [r for r in resultado if r["estatus"] == estatus_filtro]

    return resultado


  def aprobar_activista(self, sesion: dict, indice_registro: int):
    # Solo los 3 roles de la cúpula pueden aprobar
    if sesion["rol"] not in ROLES_CUPULA:
      raise PermissionError("ACCESO DENEGADO: Solo la cúpula regional puede aprobar fichas.")

    fila_real = indice_registro + 2
    self.hoja.update_cell(fila_real, 9, "APROBADO")

  def eliminar_activista(self, sesion: dict, indice_registro: int):
    # 1. CANDADO DE SEGURIDAD: Solo la cúpula puede eliminar registros
    if sesion["rol"] not in ROLES_CUPULA:
      raise PermissionError("ACCESO DENEGADO: Solo la cúpula regional puede eliminar fichas.")

    # 2. VALIDACIÓN DE RANGO: Verificamos que ese índice exista realmente en la hoja
    todos = self.hoja.get_all_records()
    if indice_registro < 0 or indice_registro >= len(todos):
      raise ValueError(f"El índice #{indice_registro} no existe en la base de datos.")

    # 3. BORRADO EN GOOGLE SHEETS: Sumamos +2 (Python empieza en 0 y fila 1 es encabezado)
    fila_real = indice_registro + 2
    self.hoja.delete_rows(fila_real)












