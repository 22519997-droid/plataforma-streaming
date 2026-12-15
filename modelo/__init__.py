from abc import ABC, abstractmethod
import json


# --- CONTENIDO (CLASE ABSTRACTA) ---

class Contenido(ABC):
    total_contenidos = 0

    def __init__(self, contenido_id, titulo, genero, anio):
        if not contenido_id or not genero:
            raise ValueError("El ID y el género del contenido son obligatorios.")
        if int(anio) < 1888 or int(anio) > 2026:
            raise ValueError("El año de estreno no es válido.")

        self.contenido_id = str(contenido_id)
        self._titulo = ""
        self.titulo = titulo
        self.genero = str(genero).strip()
        self.anio = int(anio)
        self._valoraciones = []
        Contenido.total_contenidos += 1

    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, nuevo_titulo):
        if not nuevo_titulo or not str(nuevo_titulo).strip():
            raise ValueError("El título no puede estar vacío.")
        self._titulo = str(nuevo_titulo).strip()

    def agregar_nota(self, nota):
        Valoracion.validar_nota(nota)
        self._valoraciones.append(nota)

    def nota_media(self):
        if len(self._valoraciones) == 0:
            return 0.0
        suma_notas = sum(self._valoraciones)
        return round(suma_notas / len(self._valoraciones), 2)

    def total_valoraciones(self):
        return len(self._valoraciones)

    @abstractmethod
    def duracion_total(self):
        pass

    @abstractmethod
    def tipo(self):
        pass

    def to_dict(self):
        return {
            "id": self.contenido_id,
            "titulo": self.titulo,
            "genero": self.genero,
            "anio": self.anio,
            "tipo": self.tipo(),
            "duracion_total": self.duracion_total(),
            "nota_media": self.nota_media(),
            "num_valoraciones": self.total_valoraciones(),
        }

    def __str__(self):
        return f"{self.titulo} ({self.anio}) - {self.genero} | Nota: {self.nota_media()}/5"


# --- PELÍCULA ---

class Pelicula(Contenido):
    def __init__(self, contenido_id, titulo, genero, anio, duracion_minutos, director="Desconocido"):
        super().__init__(contenido_id, titulo, genero, anio)
        if int(duracion_minutos) <= 0:
            raise ValueError("La duración debe ser mayor que 0.")
        self.duracion_minutos = int(duracion_minutos)
        self.director = str(director).strip()

    def duracion_total(self):
        return self.duracion_minutos

    def tipo(self):
        return "pelicula"

    def to_dict(self):
        datos = super().to_dict()
        datos["director"] = self.director
        return datos

    @classmethod
    def from_dict(cls, datos):
        return cls(
            datos["id"],
            datos["titulo"],
            datos["genero"],
            int(datos["anio"]),
            int(datos["duracion_minutos"]),
            datos.get("director", "Desconocido"),
        )


# --- SERIE, TEMPORADA Y EPISODIO ---

class Episodio:
    def __init__(self, numero, titulo, duracion_minutos):
        if int(numero) <= 0 or int(duracion_minutos) <= 0 or not str(titulo).strip():
            raise ValueError("Datos del episodio no válidos.")
        self.numero = int(numero)
        self.titulo = str(titulo).strip()
        self.duracion_minutos = int(duracion_minutos)

    def to_dict(self):
        return {
            "numero": self.numero,
            "titulo": self.titulo,
            "duracion_minutos": self.duracion_minutos,
        }

    @classmethod
    def from_dict(cls, datos):
        return cls(int(datos["numero"]), datos["titulo"], int(datos["duracion_minutos"]))

    def __str__(self):
        return f"Ep. {self.numero}: {self.titulo} ({self.duracion_minutos} min)"


class Temporada:
    def __init__(self, numero, episodios=None):
        if int(numero) <= 0:
            raise ValueError("El número de temporada debe ser positivo.")
        self.numero = int(numero)
        if episodios:
            self.episodios = list(episodios)
        else:
            self.episodios = []

    def agregar_episodio(self, episodio):
        if not isinstance(episodio, Episodio):
            raise TypeError("Debe ser un objeto Episodio.")
        self.episodios.append(episodio)

    def duracion_total(self):
        total_minutos = 0
        for episodio in self.episodios:
            total_minutos += episodio.duracion_minutos
        return total_minutos

    def num_episodios(self):
        return len(self.episodios)

    @classmethod
    def from_dict(cls, datos):
        lista_episodios = []
        for datos_episodio in datos.get("episodios", []):
            lista_episodios.append(Episodio.from_dict(datos_episodio))
        return cls(int(datos["numero"]), lista_episodios)

    def __str__(self):
        return f"Temporada {self.numero} ({self.num_episodios()} episodios)"


class Serie(Contenido):
    def __init__(self, contenido_id, titulo, genero, anio, temporadas=None):
        super().__init__(contenido_id, titulo, genero, anio)
        if temporadas:
            self.temporadas = list(temporadas)
        else:
            self.temporadas = []

    def agregar_temporada(self, temporada):
        if not isinstance(temporada, Temporada):
            raise TypeError("Debe ser un objeto Temporada.")
        self.temporadas.append(temporada)

    def duracion_total(self):
        total_minutos = 0
        for temporada in self.temporadas:
            total_minutos += temporada.duracion_total()
        return total_minutos

    def total_episodios(self):
        cantidad_episodios = 0
        for temporada in self.temporadas:
            cantidad_episodios += temporada.num_episodios()
        return cantidad_episodios

    def tipo(self):
        return "serie"

    def to_dict(self):
        datos = super().to_dict()
        datos["num_temporadas"] = len(self.temporadas)
        datos["num_episodios"] = self.total_episodios()
        return datos

    @classmethod
    def from_dict(cls, datos):
        lista_temporadas = []
        for datos_temporada in datos.get("temporadas", []):
            lista_temporadas.append(Temporada.from_dict(datos_temporada))
        return cls(datos["id"], datos["titulo"], datos["genero"], int(datos["anio"]), lista_temporadas)


# --- USUARIO Y VISIONADO ---

class Visionado:
    def __init__(self, contenido_id, minutos_vistos, fecha="2026-11-01"):
        if not contenido_id or int(minutos_vistos) <= 0:
            raise ValueError("Datos del visionado no válidos.")
        self.contenido_id = str(contenido_id)
        self.minutos_vistos = int(minutos_vistos)
        self.fecha = str(fecha)

    @classmethod
    def from_dict(cls, datos):
        return cls(datos["contenido_id"], int(datos["minutos_vistos"]), datos.get("fecha", "2026-11-01"))

    def __str__(self):
        return f"Contenido {self.contenido_id}: {self.minutos_vistos} min ({self.fecha})"


class Usuario:
    def __init__(self, usuario_id, nombre, perfil="Estándar"):
        if not usuario_id or not nombre:
            raise ValueError("El ID y el nombre son obligatorios.")
        self.usuario_id = str(usuario_id)
        self.nombre = str(nombre).strip()
        self.perfil = str(perfil).strip()
        self.historial = []

    def registrar_visionado(self, visionado):
        if not isinstance(visionado, Visionado):
            raise TypeError("Debe ser un objeto Visionado.")
        self.historial.append(visionado)

    def total_minutos_vistos(self):
        total_minutos = 0
        for visionado in self.historial:
            total_minutos += visionado.minutos_vistos
        return total_minutos

    def to_dict(self):
        return {
            "id": self.usuario_id,
            "nombre": self.nombre,
            "perfil": self.perfil,
            "total_visionados": len(self.historial),
            "total_minutos_vistos": self.total_minutos_vistos(),
        }

    @classmethod
    def from_dict(cls, datos):
        usuario = cls(datos["id"], datos["nombre"], datos.get("perfil", "Estándar"))
        for datos_visionado in datos.get("historial", []):
            usuario.registrar_visionado(Visionado.from_dict(datos_visionado))
        return usuario

    def __str__(self):
        return f"{self.nombre} ({self.perfil}) - {self.total_minutos_vistos()} min vistos"


# --- VALORACIÓN ---

class Valoracion:
    NOTA_MIN = 1
    NOTA_MAX = 5

    def __init__(self, usuario_id, contenido_id, nota, comentario=""):
        if not usuario_id or not contenido_id:
            raise ValueError("Usuario y contenido son obligatorios.")
        self.usuario_id = str(usuario_id)
        self.contenido_id = str(contenido_id)
        self._nota = 1
        self.nota = nota
        self.comentario = str(comentario).strip()

    @staticmethod
    def validar_nota(nota):
        if isinstance(nota, bool) or not isinstance(nota, int):
            raise ValueError("La nota debe ser un número entero entre 1 y 5.")
        if nota < Valoracion.NOTA_MIN or nota > Valoracion.NOTA_MAX:
            raise ValueError("La nota debe ser un número entero entre 1 y 5.")

    @property
    def nota(self):
        return self._nota

    @nota.setter
    def nota(self, valor):
        self.validar_nota(valor)
        self._nota = int(valor)

    def to_dict(self):
        return {
            "usuario_id": self.usuario_id,
            "contenido_id": self.contenido_id,
            "nota": self.nota,
            "comentario": self.comentario,
        }

    def __str__(self):
        return f"Usuario {self.usuario_id} -> {self.contenido_id}: {self.nota}/5"


# --- PLATAFORMA STREAMING ---

class PlataformaStreaming:
    def __init__(self, nombre="Stream Analytics"):
        self.nombre = nombre
        self._contenidos = {}
        self._usuarios = {}
        self.valoraciones = []

    @property
    def contenidos(self):
        return list(self._contenidos.values())

    @property
    def usuarios(self):
        return list(self._usuarios.values())

    def agregar_contenido(self, contenido):
        if not isinstance(contenido, Contenido):
            raise TypeError("Debe ser un objeto Contenido.")
        self._contenidos[contenido.contenido_id] = contenido

    def obtener_contenido(self, contenido_id):
        return self._contenidos.get(str(contenido_id))

    def agregar_usuario(self, usuario):
        if not isinstance(usuario, Usuario):
            raise TypeError("Debe ser un objeto Usuario.")
        self._usuarios[usuario.usuario_id] = usuario

    def obtener_usuario(self, usuario_id):
        return self._usuarios.get(str(usuario_id))

    def registrar_valoracion(self, usuario_id, contenido_id, nota, comentario=""):
        usuario = self.obtener_usuario(usuario_id)
        if not usuario:
            raise KeyError(f"El usuario '{usuario_id}' no existe.")

        contenido = self.obtener_contenido(contenido_id)
        if not contenido:
            raise KeyError(f"El contenido '{contenido_id}' no existe.")

        nueva_valoracion = Valoracion(usuario_id, contenido_id, nota, comentario)
        self.valoraciones.append(nueva_valoracion)
        contenido.agregar_nota(nueva_valoracion.nota)
        return nueva_valoracion

    def filtrar_contenidos(self, genero=None, min_nota=None):
        if min_nota is not None:
            if min_nota < 0 or min_nota > 5:
                raise ValueError("min_nota debe estar entre 0 y 5.")

        contenidos_filtrados = []
        for contenido in self.contenidos:
            if genero and str(genero).strip():
                if contenido.genero.lower() != str(genero).strip().lower():
                    continue
            if min_nota is not None:
                if contenido.nota_media() < float(min_nota):
                    continue
            contenidos_filtrados.append(contenido)

        return contenidos_filtrados

    def obtener_ranking(self, top=10):
        if top <= 0:
            raise ValueError("'top' debe ser mayor que 0.")
        ordenados = sorted(
            self.contenidos,
            key=lambda contenido: (contenido.nota_media(), contenido.total_valoraciones()),
            reverse=True,
        )
        return ordenados[:top]

    def obtener_historial_usuario(self, usuario_id):
        usuario = self.obtener_usuario(usuario_id)
        if not usuario:
            raise KeyError(f"El usuario '{usuario_id}' no existe.")

        historial_detallado = []
        for visionado in usuario.historial:
            contenido = self.obtener_contenido(visionado.contenido_id)
            if contenido:
                titulo = contenido.titulo
                genero = contenido.genero
                tipo = contenido.tipo()
            else:
                titulo = "Desconocido"
                genero = "Desconocido"
                tipo = "desconocido"

            historial_detallado.append({
                "contenido_id": visionado.contenido_id,
                "titulo": titulo,
                "genero": genero,
                "tipo": tipo,
                "minutos_vistos": visionado.minutos_vistos,
                "fecha": visionado.fecha,
            })

        return {"usuario": usuario.to_dict(), "historial": historial_detallado}

    def obtener_estadisticas(self):
        minutos_genero = {}
        for contenido in self.contenidos:
            if contenido.genero not in minutos_genero:
                minutos_genero[contenido.genero] = 0

        for usuario in self.usuarios:
            for visionado in usuario.historial:
                contenido = self.obtener_contenido(visionado.contenido_id)
                if contenido:
                    minutos_genero[contenido.genero] += visionado.minutos_vistos

        distribucion_notas = {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0}
        suma_total_notas = 0
        for valoracion in self.valoraciones:
            clave_nota = str(valoracion.nota)
            distribucion_notas[clave_nota] += 1
            suma_total_notas += valoracion.nota

        if len(self.valoraciones) > 0:
            media_global = round(suma_total_notas / len(self.valoraciones), 2)
        else:
            media_global = 0.0

        return {
            "minutos_por_genero": minutos_genero,
            "distribucion_notas": distribucion_notas,
            "nota_media_global": media_global,
            "total_valoraciones": len(self.valoraciones),
            "total_contenidos": len(self.contenidos),
            "total_usuarios": len(self.usuarios),
            "total_minutos_vistos": sum(minutos_genero.values()),
        }

    def cargar_desde_json(self, ruta_archivo):
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        self._contenidos.clear()
        self._usuarios.clear()
        self.valoraciones.clear()

        for datos_contenido in datos.get("contenidos", []):
            tipo_contenido = datos_contenido.get("tipo")
            if tipo_contenido == "pelicula":
                self.agregar_contenido(Pelicula.from_dict(datos_contenido))
            elif tipo_contenido == "serie":
                self.agregar_contenido(Serie.from_dict(datos_contenido))

        for datos_usuario in datos.get("usuarios", []):
            self.agregar_usuario(Usuario.from_dict(datos_usuario))

        for datos_valoracion in datos.get("valoraciones", []):
            self.registrar_valoracion(
                datos_valoracion["usuario_id"],
                datos_valoracion["contenido_id"],
                int(datos_valoracion["nota"]),
                datos_valoracion.get("comentario", ""),
            )

    def __str__(self):
        return f"Plataforma {self.nombre}: {len(self.contenidos)} contenidos y {len(self.usuarios)} usuarios"

