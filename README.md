# Cleaner Pro Suite v2.0 🚀

**Cleaner Pro Suite** es una herramienta de mantenimiento integral para Windows desarrollada en Python. Permite realizar limpiezas profundas del sistema, optimizar la red, gestionar la memoria RAM y detectar directorios huérfanos de forma segura y visual.

![Screenshot de la App](images/cleaner-pro.png)

## ✨ Características principales
- **Limpieza por Fases:** Desde archivos volátiles hasta registros de eventos del sistema.
- **Escaneo de Carpetas Vacías:** Algoritmo optimizado para detectar directorios sin contenido.
- **Herramientas de Sistema:** Acceso rápido a Flush DNS, SFC (System File Checker) y optimización de RAM.
- **Interfaz Moderna:** Construida con `CustomTkinter` para un aspecto oscuro y profesional.

## 🔍 Detalle de las Fases de Limpieza

El proceso se divide en 5 módulos especializados para maximizar el rendimiento sin comprometer la estabilidad:

🔹 Fase 1: Volátiles y Caché
Se enfoca en archivos que el sistema genera para uso inmediato y luego "olvida".
* **Temporales (%TEMP%):** Borradores de instaladores y aplicaciones en ejecución.
* **Prefetch:** Datos de carga rápida que se vuelven obsoletos tras actualizaciones.
* **Acción Extra:** Incluye **Flush DNS** para resetear la tabla de resolución de nombres de red y mejorar la conectividad.

🔹 Fase 2: Mantenimiento del Sistema
Limpia registros técnicos que solo son útiles para diagnósticos de errores pasados.
* **Minidumps:** Reportes de "Pantallazos Azules" (BSOD) antiguos.
* **Logs de Windows:** Registros de instalaciones y actualizaciones pasadas.
* **Acción Extra:** Acceso directo a **SFC /scannow** para reparar archivos corruptos del sistema operativo.

🔹 Fase 3: Residuos de Terceros y Perfiles
Limpieza de aplicaciones populares y organización de directorios.
* **Caché de Apps:** Limpia carpetas de almacenamiento temporal de Discord y Spotify (donde se acumulan GBs de imágenes y miniaturas).
* **Carpetas Vacías:** Escaneo profundo del perfil de usuario para eliminar directorios huérfanos.
* **Nota:** Esta fase es la que aplica los filtros de exclusión (`ignorar`) para proteger AppData y entornos de desarrollo.

🔹 Fase 4: Estructura y AppData
Elimina rastros de configuraciones de programas que ya no están en uso.
* **AppData Temp:** Limpia únicamente las zonas seguras de la configuración de aplicaciones.
* **Tareas Programadas:** Remueve disparadores automáticos de aplicaciones desinstaladas que consumen CPU en segundo plano.

🔹 Fase 5: Rendimiento (Optimización Real)
Enfocada en la eficiencia del hardware.
* **Logs de Eventos (.evtx):** Vacía el historial del Visor de Eventos para liberar espacio en disco.
* **Optimización de RAM:** Utiliza la API de Windows `EmptyWorkingSet` para obligar a los procesos a liberar memoria RAM que tienen reservada pero no están utilizando activamente.

## 🛡️ Filtros de Seguridad (Exclusiones)
Para garantizar la estabilidad del sistema y evitar falsos positivos en el borrado, el motor de búsqueda de carpetas vacías utiliza una lista de **exclusión inteligente**.
- Carpetas Omitidas:
En el archivo `main.py`, definimos la variable `ignorar` para saltar directorios críticos:
`ignorar = ["AppData", "node_modules", ".git", "transformed", "Intermediate", "bin", "obj"].`

¿Por qué omitimos estas carpetas?
- AppData: Contiene configuraciones vitales del usuario y aplicaciones. Tocar esta carpeta sin precisión puede borrar perfiles de navegadores o sesiones.
- node_modules / .git: Estructuras de desarrollo que suelen contener miles de subcarpetas técnicas que no deben ser tratadas como 'basura'.
- bin / obj / Intermediate: Carpetas temporales de compilación necesarias para programadores.
- transformed: Utilizada por sistemas de caché de datos que se reconstruyen automáticamente.

## 🛠️ Instalación para Desarrolladores
Si deseas ejecutar el código fuente, asegúrate de tener Python 3.13+ y las dependencias:
- `pip install customtkinter`
Luego ejecuta:
- `python main.py`

## 📦 Distribución (.exe)
Para generar el ejecutable de este proyecto, se utilizó PyInstaller con el siguiente comando:
- `pyinstaller --noconsole --onefile --collect-all customtkinter main.py`
El ejecutable resultante se encuentra en la carpeta '/dist'.

## 📄 Licencia
Este proyecto es de uso libre bajo la licencia MIT.



