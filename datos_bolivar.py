# ==============================================================================
# CATÁLOGO TERRITORIAL, CARGOS Y ACCESOS - ENCUENTRO CIUDADANO BOLÍVAR
# ==============================================================================

# 1. Diccionario Territorial: 11 Municipios -> 47 Parroquias

BOLIVAR_TERRITORIO = {
    "Angostura del Orinoco": [
        "Agua Salada", "Catedral", "Jose Antonio Paez", "La Sabanita", "Marhuana", "Vista Hermosa", "Orinoco", "Pana Pana", "Zea"
    ],

    "Caroni": [
        "Cachamay", "Chirica", "Dalla Costa", "Once de Abril", "Pozo Verde", "Simon Bolivar", "Unare", "Universidad", "vista al Sol", "Yocoima", "5 de Julio"
    ],

    "Piar": [
        "Seccion Capital Piar (Upata)", "Andres Eloy Blanco", "Pedro Cova"
    ],

    "Roscio": [
        "Seccion Capital Roscio (Guasipati)", "Salom"
    ],

    "Sifontes": [
        "Seccion Capital Sifontes (Tumeremo)", "Dalla Costa", "San Isidro"
    ],

    "El Callao": [
        "Seccion Capital el Callao"
    ],

    "Cedeño": [
        "Seccion Capital Cedeño (Caicara del Orinoco)", "Altagracia", "Ascencion Farreras", "Guaniamo", "La Urbana", "Pijiguaos"
    ],

    "Sucre": [
        "Seccion Caoital Sucre (Maripa)", "Aripao", "Guarataro", "Las Majadas", "Moitaco"
    ],

    "Bolivariano Angostura": [
        "Seccion Capital Bolivariano Angostura (Ciudad Piar)", "Barceloneta", "Santa Barbara", "San francisco"
    ],

    "Padre pedro Chien": [
        "Seccion Capital Padre Pedo Chien (El Palmar)",
    ],

    "Gran Sabana": [
        "Seccion Capital Gran Sabana (Santa Elena de Uairen)", "Ikabaru"
    ]

}

# NIVELES DE ESTRUCTUAS Y CARGOS OFICIALES

NIVELES_ESTRUCTURA = [ "Regional", "Municipal", "Parroquia", "Base (Militancia)"]

CARGOS_ESTRUCTURA = [
    "Presidente",
    "Secretario General",
    "Coordinador de Organizacion",
    "Coordinador de Politicas Publicas Sectoriales",
    "Coordinador de Asuntos Juridicos y DDHHH",
    "Coordinador de Formacion",
    "Coordinador de Accion Social Y Activismo",
    "Coordinador Juvenil",
    "Secretario Politico1",
    "Secretario Politico2",
    "Secretario Politico3",
    "Activista"
]

# 3. Usuarios Iniciales de Prueba (Luego los moveremos a Google Sheets)
# Niveles de permiso:
# - "OPERADOR_MUNICIPAL": Solo inscribe en su municipio (no ve listados)
# - "PRESIDENTE_MUNICIPAL": Inscribe y consulta/filtra su municipio y sus parroquias
# - "CONSULTA_REGIONAL": Inscribe y consulta/filtra todo el estado (sin aprobar)
# - "PRESIDENTE_REGIONAL": Acceso total + Único que aprueba o rechaza ingresos

USUARIOS_ACCESO = {
    "PRES_REG": {
        "clave": "Ageara",
        "nombre_operador": "Antonio Geara Perez (Presidente Regional Bolivar)",
        "rol": "PRESIDENTE_REGIONAL",
        "municipio_asignado": "TODOS"
    },
    "SECGEN_REG":  {
        "clave": "Cdommar",
        "nombre_operador": "Cesar Dommar (Secretario General Regional Bolivar)",
        "rol": "SECRETARIO_REGIONAL",
        "municipio_asignado": "TODOS"
    },
    "PRES_ANGOSTURA": {
        "clave": "Panorama20.",
        "nombre_operador": "Miguel Esteban Botelho (Presidente Municipal Angostura)",
        "rol": "PRESIDENTE_MUNICIPAL",
        "municipio_asignado": "Angostura del Orinoco"
    }

}
